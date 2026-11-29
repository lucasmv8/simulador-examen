import csv
import json
import os
from datetime import datetime

FORMATO_FECHA = "%Y-%m-%d"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_reservas(ruta):
    pass


def cargar_habitaciones(ruta):
    pass


def reservas_confirmadas(reservas):
    pass


def detalle_reservas(reservas, habitaciones):
    pass


def ocupacion_por_tipo(detalle):
    pass


def huespedes_por_pais(reservas):
    pass


def ranking_deudores(detalle):
    pass
