import csv
import json
import os
from datetime import datetime

FORMATO_FECHA = "%Y-%m-%d"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cargar_reservas(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)["reservas"]


def cargar_habitaciones(ruta):
    habitaciones = {}
    for fila in leer_csv(ruta):
        habitaciones[fila["numero"]] = {"tipo": fila["tipo"], "precio_noche": int(fila["precio_noche"])}
    return habitaciones


def reservas_confirmadas(reservas):
    return [r for r in reservas if r["estado"].strip().lower() == "confirmada"]


def contar_noches(check_in, check_out):
    entrada = datetime.strptime(check_in, FORMATO_FECHA)
    salida = datetime.strptime(check_out, FORMATO_FECHA)
    return (salida - entrada).days


def detalle_reservas(reservas, habitaciones):
    detalle = []
    for reserva in reservas:
        numero = str(reserva["habitacion"])
        habitacion = habitaciones[numero]
        noches = contar_noches(reserva["check_in"], reserva["check_out"])
        total = noches * habitacion["precio_noche"]
        pagado = sum(pago["monto"] for pago in reserva["pagos"])
        detalle.append({
            "codigo": reserva["codigo"],
            "huesped": reserva["huesped"]["nombre"].strip(),
            "habitacion": numero,
            "tipo": habitacion["tipo"],
            "noches": noches,
            "total": total,
            "pagado": pagado,
            "saldo": total - pagado,
        })
    return detalle


def ocupacion_por_tipo(detalle):
    resumen = {}
    for fila in detalle:
        tipo = fila["tipo"]
        if tipo not in resumen:
            resumen[tipo] = {"reservas": 0, "noches": 0, "ingresos": 0}
        resumen[tipo]["reservas"] += 1
        resumen[tipo]["noches"] += fila["noches"]
        resumen[tipo]["ingresos"] += fila["total"]
    noches_totales = sum(r["noches"] for r in resumen.values())
    for r in resumen.values():
        r["pct_noches"] = round(r["noches"] / noches_totales * 100, 2)
    return resumen


def huespedes_por_pais(reservas):
    conteo = {}
    for reserva in reservas:
        pais = reserva["huesped"]["pais"].strip().lower()
        conteo[pais] = conteo.get(pais, 0) + 1
    return conteo


def ranking_deudores(detalle):
    deudores = [
        {"huesped": fila["huesped"], "codigo": fila["codigo"], "saldo": fila["saldo"]}
        for fila in detalle
        if fila["saldo"] > 0
    ]
    return sorted(deudores, key=lambda d: (-d["saldo"], d["huesped"]))
