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
    pass


def limpiar_partidos(partidos):
    pass


def tabla_posiciones(partidos):
    pass


def ranking(tabla):
    pass


def resumen_por_ciudad(tabla, equipos):
    pass
