import csv
import json

SIN_LINEA = "SIN LINEA"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_viajes(ruta):
    return leer_csv(ruta)


def cargar_estaciones(ruta):
    with open(ruta, encoding="utf-8") as f:
        red = json.load(f)
    estaciones = {}
    for linea in red["lineas"]:
        for estacion in linea["estaciones"]:
            clave = estacion["nombre"].strip().lower()
            estaciones[clave] = {"linea": linea["linea"], "comuna": estacion["comuna"]}
    return estaciones


def periodo(hora):
    if 7 <= hora <= 8 or 18 <= hora <= 19:
        return "PUNTA"
    if 9 <= hora <= 17:
        return "VALLE"
    return "BAJO"


def limpiar_viajes(viajes):
    for viaje in viajes:
        viaje["tarifa"] = int(viaje["tarifa"])
        viaje["hora"] = int(viaje["fecha_hora"][11:13])
        viaje["origen_key"] = viaje["estacion_origen"].strip().lower()
        viaje["periodo"] = periodo(viaje["hora"])
    return viajes


def viajes_por_estacion(viajes, estaciones):
    datos = {}
    for viaje in viajes:
        clave = viaje["origen_key"]
        if clave not in datos:
            info = estaciones.get(clave)
            datos[clave] = {
                "estacion": viaje["estacion_origen"].strip(),
                "linea": info["linea"] if info else SIN_LINEA,
                "total_viajes": 0,
                "recaudacion": 0,
                "viajes_punta": 0,
            }
        datos[clave]["total_viajes"] += 1
        datos[clave]["recaudacion"] += viaje["tarifa"]
        if viaje["periodo"] == "PUNTA":
            datos[clave]["viajes_punta"] += 1
    return datos


def resumen_por_linea(datos):
    resumen = {}
    viajes_por_linea = {}
    for estacion in datos.values():
        linea = estacion["linea"]
        if linea not in resumen:
            resumen[linea] = {"total_viajes": 0, "recaudacion": 0, "viajes_punta": 0}
            viajes_por_linea[linea] = {}
        resumen[linea]["total_viajes"] += estacion["total_viajes"]
        resumen[linea]["recaudacion"] += estacion["recaudacion"]
        resumen[linea]["viajes_punta"] += estacion["viajes_punta"]
        viajes_por_linea[linea][estacion["estacion"]] = estacion["total_viajes"]
    for linea, r in resumen.items():
        punta = r.pop("viajes_punta")
        r["pct_punta"] = round(punta / r["total_viajes"] * 100, 2)
        r["estacion_top"] = min(viajes_por_linea[linea].items(), key=lambda par: (-par[1], par[0]))[0]
    return resumen


def tarjetas_frecuentes(viajes, minimo):
    conteo = {}
    for viaje in viajes:
        tarjeta = viaje["tarjeta"]
        if tarjeta not in conteo:
            conteo[tarjeta] = {"tarjeta": tarjeta, "viajes": 0, "gasto": 0}
        conteo[tarjeta]["viajes"] += 1
        conteo[tarjeta]["gasto"] += viaje["tarifa"]
    frecuentes = [t for t in conteo.values() if t["viajes"] >= minimo]
    return sorted(frecuentes, key=lambda t: (-t["viajes"], t["tarjeta"]))
