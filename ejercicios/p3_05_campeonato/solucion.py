import csv
import json
import os

PUNTOS_VICTORIA = 3
PUNTOS_EMPATE = 1
CIUDAD_DESCONOCIDA = "Desconocida"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def leer_json(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def cargar_partidos(ruta):
    return leer_csv(ruta)


def limpiar_partidos(partidos):
    for partido in partidos:
        partido["goles_local"] = int(partido["goles_local"])
        partido["goles_visita"] = int(partido["goles_visita"])
        partido["local_key"] = partido["local"].strip().lower()
        partido["visita_key"] = partido["visita"].strip().lower()
        if partido["goles_local"] > partido["goles_visita"]:
            partido["resultado"] = "LOCAL"
        elif partido["goles_local"] < partido["goles_visita"]:
            partido["resultado"] = "VISITA"
        else:
            partido["resultado"] = "EMPATE"
    return partidos


def fila_vacia(nombre):
    return {"equipo": nombre.strip(), "pj": 0, "pg": 0, "pe": 0, "pp": 0, "gf": 0, "gc": 0, "dg": 0, "puntos": 0}


def registrar(tabla, clave, nombre, goles_favor, goles_contra):
    if clave not in tabla:
        tabla[clave] = fila_vacia(nombre)
    fila = tabla[clave]
    fila["pj"] += 1
    fila["gf"] += goles_favor
    fila["gc"] += goles_contra
    fila["dg"] = fila["gf"] - fila["gc"]
    if goles_favor > goles_contra:
        fila["pg"] += 1
        fila["puntos"] += PUNTOS_VICTORIA
    elif goles_favor == goles_contra:
        fila["pe"] += 1
        fila["puntos"] += PUNTOS_EMPATE
    else:
        fila["pp"] += 1


def tabla_posiciones(partidos):
    tabla = {}
    for p in partidos:
        registrar(tabla, p["local_key"], p["local"], p["goles_local"], p["goles_visita"])
        registrar(tabla, p["visita_key"], p["visita"], p["goles_visita"], p["goles_local"])
    return tabla


def ranking(tabla):
    ordenados = sorted(tabla.values(), key=lambda f: (-f["puntos"], -f["dg"], -f["gf"], f["equipo"]))
    return [
        {"posicion": i, "equipo": f["equipo"], "puntos": f["puntos"], "dg": f["dg"]}
        for i, f in enumerate(ordenados, start=1)
    ]


def resumen_por_ciudad(tabla, equipos):
    ciudad_por_equipo = {e["nombre"].strip().lower(): e["ciudad"] for e in equipos}
    resumen = {}
    puntos_por_ciudad = {}
    for clave, fila in tabla.items():
        ciudad = ciudad_por_equipo.get(clave, CIUDAD_DESCONOCIDA)
        if ciudad not in resumen:
            resumen[ciudad] = {"equipos": 0, "puntos": 0}
            puntos_por_ciudad[ciudad] = {}
        resumen[ciudad]["equipos"] += 1
        resumen[ciudad]["puntos"] += fila["puntos"]
        puntos_por_ciudad[ciudad][fila["equipo"]] = fila["puntos"]
    for ciudad, r in resumen.items():
        r["promedio_puntos"] = round(r["puntos"] / r["equipos"], 2)
        r["lider"] = min(puntos_por_ciudad[ciudad].items(), key=lambda par: (-par[1], par[0]))[0]
    return resumen
