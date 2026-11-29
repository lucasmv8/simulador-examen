import os

from main_student import (
    cargar_habitaciones,
    cargar_reservas,
    detalle_reservas,
    huespedes_por_pais,
    ocupacion_por_tipo,
    ranking_deudores,
    reservas_confirmadas,
)

DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_RESERVAS = os.path.join(DIR, "reservas.json")
RUTA_HABITACIONES = os.path.join(DIR, "habitaciones.csv")

CAMPOS_DETALLE = {"codigo", "huesped", "habitacion", "tipo", "noches", "total", "pagado", "saldo"}
CAMPOS_TIPO = {"reservas", "noches", "ingresos", "pct_noches"}
CAMPOS_DEUDOR = {"huesped", "codigo", "saldo"}


def reserva(codigo, estado, pais="Chile", nombre="Huésped", habitacion=101, check_in="2024-07-01", check_out="2024-07-02", pagos=None):
    return {
        "codigo": codigo, "huesped": {"nombre": nombre, "pais": pais}, "habitacion": habitacion,
        "check_in": check_in, "check_out": check_out, "estado": estado, "pagos": pagos or [],
    }


def fila_detalle(codigo, huesped, tipo, noches, total, pagado):
    return {
        "codigo": codigo, "huesped": huesped, "habitacion": "101", "tipo": tipo,
        "noches": noches, "total": total, "pagado": pagado, "saldo": total - pagado,
    }


def detalle_archivo():
    confirmadas = reservas_confirmadas(cargar_reservas(RUTA_RESERVAS))
    return detalle_reservas(confirmadas, cargar_habitaciones(RUTA_HABITACIONES))


def test_01_cargar_reservas__lista_y_tipos():
    reservas = cargar_reservas(RUTA_RESERVAS)
    assert isinstance(reservas, list)
    assert len(reservas) == 14
    assert reservas[0]["codigo"] == "R-001"
    assert type(reservas[0]["habitacion"]) is int


def test_02_cargar_reservas__reserva_sin_modificar():
    reservas = cargar_reservas(RUTA_RESERVAS)
    assert reservas[1] == {
        "codigo": "R-002", "huesped": {"nombre": " John Smith ", "pais": "USA"}, "habitacion": 201,
        "check_in": "2024-07-11", "check_out": "2024-07-15", "estado": " Confirmada",
        "pagos": [{"monto": 100000, "medio": "tarjeta"}, {"monto": 50000, "medio": "efectivo"}],
    }


def test_03_cargar_habitaciones__valores_exactos():
    assert cargar_habitaciones(RUTA_HABITACIONES) == {
        "101": {"tipo": "SIMPLE", "precio_noche": 40000},
        "102": {"tipo": "SIMPLE", "precio_noche": 40000},
        "201": {"tipo": "DOBLE", "precio_noche": 60000},
        "202": {"tipo": "DOBLE", "precio_noche": 65000},
        "301": {"tipo": "SUITE", "precio_noche": 120000},
    }


def test_04_cargar_habitaciones__claves_str_y_precio_int():
    habitaciones = cargar_habitaciones(RUTA_HABITACIONES)
    assert all(type(numero) is str for numero in habitaciones)
    assert all(type(h["precio_noche"]) is int for h in habitaciones.values())
    assert 101 not in habitaciones and "101" in habitaciones


def test_05_reservas_confirmadas__fixture_estados():
    reservas = [
        reserva("A", "confirmada"),
        reserva("B", " Confirmada"),
        reserva("C", "cancelada"),
        reserva("D", "CONFIRMADA "),
        reserva("E", "pendiente"),
        reserva("F", "Cancelada "),
    ]
    assert [r["codigo"] for r in reservas_confirmadas(reservas)] == ["A", "B", "D"]


def test_06_reservas_confirmadas__archivo():
    confirmadas = reservas_confirmadas(cargar_reservas(RUTA_RESERVAS))
    assert [r["codigo"] for r in confirmadas] == [
        "R-001", "R-002", "R-004", "R-005", "R-006", "R-008", "R-009", "R-010", "R-011", "R-013", "R-014",
    ]
    assert confirmadas[1]["estado"] == " Confirmada"


def test_07_detalle_reservas__fixture_cruza_anio():
    habitaciones = {"202": {"tipo": "DOBLE", "precio_noche": 65000}}
    reservas = [reserva("R-900", "confirmada", nombre="  Rosa Ortiz ", habitacion=202,
                        check_in="2024-12-30", check_out="2025-01-02",
                        pagos=[{"monto": 100000, "medio": "tarjeta"}, {"monto": 30000, "medio": "efectivo"}])]
    assert detalle_reservas(reservas, habitaciones) == [{
        "codigo": "R-900", "huesped": "Rosa Ortiz", "habitacion": "202", "tipo": "DOBLE",
        "noches": 3, "total": 195000, "pagado": 130000, "saldo": 65000,
    }]


def test_08_detalle_reservas__sin_pagos_bisiesto_y_campos():
    habitaciones = {"101": {"tipo": "SIMPLE", "precio_noche": 40000}}
    reservas = [reserva("R-901", "cancelada", nombre="Luis Mora", habitacion=101,
                        check_in="2024-02-28", check_out="2024-03-01")]
    fila = detalle_reservas(reservas, habitaciones)[0]
    assert set(fila) == CAMPOS_DETALLE
    assert fila["habitacion"] == "101"
    assert (fila["noches"], fila["total"], fila["pagado"], fila["saldo"]) == (2, 80000, 0, 80000)


def test_09_detalle_reservas__archivo():
    detalle = detalle_archivo()
    assert len(detalle) == 11
    assert sum(d["total"] for d in detalle) == 1825000
    assert sum(d["pagado"] for d in detalle) == 1125000
    assert detalle[2] == {
        "codigo": "R-004", "huesped": "Pedro Soto", "habitacion": "102", "tipo": "SIMPLE",
        "noches": 3, "total": 120000, "pagado": 0, "saldo": 120000,
    }
    assert detalle[1]["huesped"] == "John Smith"


def test_10_ocupacion_por_tipo__fixture():
    detalle = [
        fila_detalle("A", "Ana", "SIMPLE", 2, 80000, 0),
        fila_detalle("B", "Beto", "DOBLE", 3, 180000, 0),
        fila_detalle("C", "Cata", "SIMPLE", 2, 80000, 80000),
    ]
    resumen = ocupacion_por_tipo(detalle)
    assert resumen == {
        "SIMPLE": {"reservas": 2, "noches": 4, "ingresos": 160000, "pct_noches": 57.14},
        "DOBLE": {"reservas": 1, "noches": 3, "ingresos": 180000, "pct_noches": 42.86},
    }
    assert all(set(r) == CAMPOS_TIPO for r in resumen.values())


def test_11_ocupacion_por_tipo__archivo():
    resumen = ocupacion_por_tipo(detalle_archivo())
    assert resumen == {
        "SIMPLE": {"reservas": 5, "noches": 13, "ingresos": 520000, "pct_noches": 43.33},
        "DOBLE": {"reservas": 4, "noches": 13, "ingresos": 825000, "pct_noches": 43.33},
        "SUITE": {"reservas": 2, "noches": 4, "ingresos": 480000, "pct_noches": 13.33},
    }
    assert all(type(r["pct_noches"]) is float for r in resumen.values())


def test_12_huespedes_por_pais__fixture():
    reservas = [
        reserva("A", "confirmada", pais="Chile"),
        reserva("B", "cancelada", pais=" chile"),
        reserva("C", "confirmada", pais="Perú"),
        reserva("D", "pendiente", pais="CHILE "),
        reserva("E", "confirmada", pais="perú"),
    ]
    assert huespedes_por_pais(reservas) == {"chile": 3, "perú": 2}


def test_13_huespedes_por_pais__archivo():
    reservas = cargar_reservas(RUTA_RESERVAS)
    assert huespedes_por_pais(reservas) == {
        "chile": 7, "usa": 2, "argentina": 2, "italia": 1, "perú": 1, "brasil": 1,
    }
    assert huespedes_por_pais(reservas_confirmadas(reservas))["chile"] == 4


def test_14_ranking_deudores__fixture_con_empate():
    detalle = [
        fila_detalle("R-1", "Zoe", "SIMPLE", 1, 50000, 0),
        fila_detalle("R-2", "Ana", "SIMPLE", 1, 40000, 40000),
        fila_detalle("R-3", "Bea", "DOBLE", 1, 60000, 10000),
        fila_detalle("R-4", "Carlos", "SUITE", 1, 120000, 50000),
        fila_detalle("R-5", "Dante", "SIMPLE", 1, 40000, 50000),
    ]
    assert ranking_deudores(detalle) == [
        {"huesped": "Carlos", "codigo": "R-4", "saldo": 70000},
        {"huesped": "Bea", "codigo": "R-3", "saldo": 50000},
        {"huesped": "Zoe", "codigo": "R-1", "saldo": 50000},
    ]


def test_15_ranking_deudores__archivo():
    assert ranking_deudores(detalle_archivo()) == [
        {"huesped": "Marco Rossi", "codigo": "R-006", "saldo": 160000},
        {"huesped": "Emma Brown", "codigo": "R-009", "saldo": 130000},
        {"huesped": "Pedro Soto", "codigo": "R-004", "saldo": 120000},
        {"huesped": "Bruno Silva", "codigo": "R-013", "saldo": 90000},
        {"huesped": "John Smith", "codigo": "R-002", "saldo": 90000},
        {"huesped": "Camila Vega", "codigo": "R-011", "saldo": 60000},
        {"huesped": "Isabel Castro", "codigo": "R-014", "saldo": 30000},
        {"huesped": "Diego Torres", "codigo": "R-008", "saldo": 20000},
    ]


def test_16_ranking_deudores__omite_saldo_cero_y_campos():
    ranking = ranking_deudores(detalle_archivo())
    assert isinstance(ranking, list) and len(ranking) == 8
    assert all(set(d) == CAMPOS_DEUDOR for d in ranking)
    assert "Ana Rojas" not in [d["huesped"] for d in ranking]
