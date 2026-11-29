import csv
import json
import os
from datetime import datetime

FORMATO_FECHA = "%d/%m/%Y"
DESCONOCIDO = "DESCONOCIDO"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def leer_json(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def normalizar_rut(rut):
    return rut.strip().replace(".", "").upper()


def cargar_prestamos(ruta):
    return leer_csv(ruta)


def cargar_socios(ruta):
    socios = {}
    for socio in leer_json(ruta)["socios"]:
        socios[normalizar_rut(socio["rut"])] = {"nombre": socio["nombre"], "tipo": socio["tipo"]}
    return socios


def clasificar_atraso(dias):
    if dias <= 14:
        return "A_TIEMPO"
    elif dias <= 21:
        return "LEVE"
    else:
        return "GRAVE"


def limpiar_prestamos(prestamos, fecha_corte):
    corte = datetime.strptime(fecha_corte, FORMATO_FECHA)
    for prestamo in prestamos:
        inicio = datetime.strptime(prestamo["fecha_prestamo"], FORMATO_FECHA)
        if prestamo["fecha_devolucion"]:
            prestamo["estado"] = "DEVUELTO"
            fin = datetime.strptime(prestamo["fecha_devolucion"], FORMATO_FECHA)
        else:
            prestamo["estado"] = "PENDIENTE"
            fin = corte
        prestamo["rut_key"] = normalizar_rut(prestamo["rut_socio"])
        prestamo["categoria_key"] = prestamo["categoria"].strip().lower()
        prestamo["dias"] = (fin - inicio).days
        prestamo["atraso"] = clasificar_atraso(prestamo["dias"])
    return prestamos


def resumen_por_socio(prestamos, socios):
    resumen = {}
    for prestamo in prestamos:
        clave = prestamo["rut_key"]
        if clave not in resumen:
            socio = socios.get(clave, {"nombre": DESCONOCIDO, "tipo": DESCONOCIDO})
            resumen[clave] = {
                "nombre": socio["nombre"],
                "tipo": socio["tipo"],
                "prestamos": 0,
                "pendientes": 0,
                "dias_totales": 0,
            }
        resumen[clave]["prestamos"] += 1
        resumen[clave]["dias_totales"] += prestamo["dias"]
        if prestamo["estado"] == "PENDIENTE":
            resumen[clave]["pendientes"] += 1
    return resumen


def resumen_por_categoria(prestamos):
    conteos = {}
    titulos = {}
    for prestamo in prestamos:
        clave = prestamo["categoria_key"]
        if clave not in conteos:
            conteos[clave] = {"prestamos": 0, "atrasados": 0}
            titulos[clave] = {}
        conteos[clave]["prestamos"] += 1
        if prestamo["atraso"] != "A_TIEMPO":
            conteos[clave]["atrasados"] += 1
        titulo = prestamo["titulo"]
        titulos[clave][titulo] = titulos[clave].get(titulo, 0) + 1
    resumen = {}
    for clave, conteo in conteos.items():
        resumen[clave] = {
            "prestamos": conteo["prestamos"],
            "pct_atraso": round(conteo["atrasados"] / conteo["prestamos"] * 100, 2),
            "titulo_top": min(titulos[clave].items(), key=lambda par: (-par[1], par[0]))[0],
        }
    return resumen


def ranking_atrasos(prestamos, resumen_socios):
    graves = {}
    for prestamo in prestamos:
        if prestamo["atraso"] == "GRAVE":
            clave = prestamo["rut_key"]
            graves[clave] = graves.get(clave, 0) + 1
    ranking = [{"nombre": resumen_socios[clave]["nombre"], "graves": total} for clave, total in graves.items()]
    return sorted(ranking, key=lambda fila: (-fila["graves"], fila["nombre"]))
