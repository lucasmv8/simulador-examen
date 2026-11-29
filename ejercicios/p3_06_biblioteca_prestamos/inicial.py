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


def cargar_prestamos(ruta):
    pass


def cargar_socios(ruta):
    pass


def limpiar_prestamos(prestamos, fecha_corte):
    pass


def resumen_por_socio(prestamos, socios):
    pass


def resumen_por_categoria(prestamos):
    pass


def ranking_atrasos(prestamos, resumen_socios):
    pass
