import csv
import os

ZONAS = {"N": "Norte", "C": "Centro", "S": "Sur"}


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_ventas(ruta):
    return leer_csv(ruta)


def cargar_tiendas(ruta):
    metros = {}
    for fila in leer_csv(ruta):
        metros[fila["Nombre Tienda"]] = int(fila["Metros2"])
    return metros


def franja(hora):
    if hora <= 12:
        return "MAÑANA"
    elif hora <= 17:
        return "TARDE"
    else:
        return "NOCHE"


def limpiar_ventas(ventas):
    for venta in ventas:
        for campo in ["Hora", "Cantidad", "Precio_unitario"]:
            venta[campo] = int(venta[campo])
        venta["tienda_key"] = venta["Tienda"].strip().lower()
        venta["Monto"] = venta["Cantidad"] * venta["Precio_unitario"]
        venta["Franja"] = franja(venta["Hora"])
    return ventas


def consolidar_por_tienda(ventas, metros_por_tienda):
    metros_norm = {nombre.strip().lower(): m for nombre, m in metros_por_tienda.items()}
    datos = {}
    for venta in ventas:
        clave = venta["tienda_key"]
        if clave not in datos:
            datos[clave] = {
                "nombre": venta["Tienda"].strip(),
                "zona": ZONAS[venta["Zona"]],
                "metros2": metros_norm.get(clave, 0),
                "total_ventas": 0,
                "monto_total": 0,
                "ventas_online": 0,
            }
        datos[clave]["total_ventas"] += 1
        datos[clave]["monto_total"] += venta["Monto"]
        if venta["Canal"] == "ONLINE":
            datos[clave]["ventas_online"] += 1
    return datos


def resumen_por_zona(datos_tiendas):
    resumen = {}
    montos_por_zona = {}
    for tienda in datos_tiendas.values():
        zona = tienda["zona"]
        if zona not in resumen:
            resumen[zona] = {"total_ventas": 0, "monto_total": 0, "ventas_online": 0}
            montos_por_zona[zona] = {}
        resumen[zona]["total_ventas"] += tienda["total_ventas"]
        resumen[zona]["monto_total"] += tienda["monto_total"]
        resumen[zona]["ventas_online"] += tienda["ventas_online"]
        montos_por_zona[zona][tienda["nombre"]] = tienda["monto_total"]
    for zona, r in resumen.items():
        r["pct_online"] = round(r["ventas_online"] / r["total_ventas"] * 100, 2)
        r["tienda_lider"] = min(montos_por_zona[zona].items(), key=lambda par: (-par[1], par[0]))[0]
    return resumen


def ranking_venta_por_m2(datos_tiendas):
    ranking = []
    for tienda in datos_tiendas.values():
        if tienda["metros2"] == 0:
            continue
        ranking.append({
            "tienda": tienda["nombre"],
            "zona": tienda["zona"],
            "monto_total": tienda["monto_total"],
            "metros2": tienda["metros2"],
            "venta_m2": round(tienda["monto_total"] / tienda["metros2"], 2),
        })
    return sorted(ranking, key=lambda t: (-t["venta_m2"], t["tienda"]))
