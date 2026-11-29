import csv
import json

SIN_LINEA = "SIN LINEA"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_viajes(ruta):
    pass


def cargar_estaciones(ruta):
    pass


def limpiar_viajes(viajes):
    pass


def viajes_por_estacion(viajes, estaciones):
    pass


def resumen_por_linea(datos):
    pass


def tarjetas_frecuentes(viajes, minimo):
    pass
