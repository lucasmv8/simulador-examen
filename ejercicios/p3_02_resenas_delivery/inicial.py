import csv
import json
import os


def cargar_palabras(ruta_csv):
    lexico = {}
    with open(ruta_csv, mode="r", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            termino = fila["termino"].strip()
            lexico[termino] = {"tipo": fila["tipo"].strip(), "peso": int(fila["peso"])}
    return lexico


def clientes_frecuentes(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)  # ocupa este path
    pass


def entregas_rapidas(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)  # ocupa este path
    pass


def detalle_entregas(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)  # ocupa este path
    pass


def distribucion_por_hora(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)  # ocupa este path
    pass


def clasificar_resenas(json_name, csv_name):
    base = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base, json_name)  # ocupa este path
    csv_path = os.path.join(base, csv_name)  # ocupa este path
    pass


def palabras_frecuentes(json_name, csv_name):
    base = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base, json_name)  # ocupa este path
    csv_path = os.path.join(base, csv_name)  # ocupa este path
    pass
