import csv
import os

ZONAS = {"N": "Norte", "C": "Centro", "S": "Sur"}


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_ventas(ruta):
    pass


def cargar_tiendas(ruta):
    pass


def limpiar_ventas(ventas):
    pass


def consolidar_por_tienda(ventas, metros_por_tienda):
    pass


def resumen_por_zona(datos_tiendas):
    pass


def ranking_venta_por_m2(datos_tiendas):
    pass
