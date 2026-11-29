import json
import os

from main_student import (
    cargar_prestamos,
    cargar_socios,
    limpiar_prestamos,
    ranking_atrasos,
    resumen_por_categoria,
    resumen_por_socio,
)

DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_PRESTAMOS = os.path.join(DIR, "prestamos.csv")
RUTA_SOCIOS = os.path.join(DIR, "socios.json")
FECHA_CORTE = "31/03/2024"

CAMPOS_SOCIO = {"nombre", "tipo", "prestamos", "pendientes", "dias_totales"}
CAMPOS_CATEGORIA = {"prestamos", "pct_atraso", "titulo_top"}


def fila_cruda(prestamo, devolucion, rut="1111111-1", categoria="Novela"):
    return {"id": "90", "rut_socio": rut, "titulo": "X", "categoria": categoria,
            "fecha_prestamo": prestamo, "fecha_devolucion": devolucion}


def prestamo_limpio(rut_key, dias, estado, atraso, titulo="X", categoria_key="novela"):
    return {"id": "90", "rut_socio": rut_key, "titulo": titulo, "categoria": categoria_key,
            "fecha_prestamo": "01/03/2024", "fecha_devolucion": "",
            "estado": estado, "rut_key": rut_key, "categoria_key": categoria_key,
            "dias": dias, "atraso": atraso}


def socio_resumen(nombre):
    return {"nombre": nombre, "tipo": "ALUMNO", "prestamos": 1, "pendientes": 0, "dias_totales": 1}


def prestamos_archivo():
    return limpiar_prestamos(cargar_prestamos(RUTA_PRESTAMOS), FECHA_CORTE)


def test_01_cargar_prestamos__filas_y_tipos():
    prestamos = cargar_prestamos(RUTA_PRESTAMOS)
    assert isinstance(prestamos, list)
    assert len(prestamos) == 18
    assert all(isinstance(v, str) for fila in prestamos for v in fila.values())


def test_02_cargar_prestamos__fila_sin_modificar():
    prestamos = cargar_prestamos(RUTA_PRESTAMOS)
    assert prestamos[6] == {
        "id": "7", "rut_socio": "20111222-4", "titulo": "Cosmos", "categoria": "ciencia",
        "fecha_prestamo": "01/03/2024", "fecha_devolucion": "",
    }


def test_03_cargar_socios__archivo_completo():
    assert cargar_socios(RUTA_SOCIOS) == {
        "12345678-9": {"nombre": "Ana Rojas", "tipo": "ALUMNO"},
        "9876543-K": {"nombre": "Bruno Díaz", "tipo": "DOCENTE"},
        "15111222-3": {"nombre": "Carla Muñoz", "tipo": "ALUMNO"},
        "7654321-0": {"nombre": "Diego Soto", "tipo": "DOCENTE"},
        "18222333-K": {"nombre": "Elena Vera", "tipo": "ALUMNO"},
        "11000111-5": {"nombre": "Felipe Lagos", "tipo": "ALUMNO"},
    }


def test_04_cargar_socios__normaliza_rut_y_descarta_campos(tmp_path):
    ruta = tmp_path / "otros_socios.json"
    datos = {"socios": [{"rut": "5.555.555-k", "nombre": "Zoe Pinto", "tipo": "DOCENTE", "fono": "123"}]}
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    assert cargar_socios(str(ruta)) == {"5555555-K": {"nombre": "Zoe Pinto", "tipo": "DOCENTE"}}


def test_05_limpiar_prestamos__devuelto_anio_bisiesto():
    fila = {"id": "50", "rut_socio": "9876543-k", "titulo": "Ficciones", "categoria": "  Cuento ",
            "fecha_prestamo": "28/02/2024", "fecha_devolucion": "13/03/2024"}
    assert limpiar_prestamos([fila], "31/12/2024") == [{
        "id": "50", "rut_socio": "9876543-k", "titulo": "Ficciones", "categoria": "  Cuento ",
        "fecha_prestamo": "28/02/2024", "fecha_devolucion": "13/03/2024",
        "rut_key": "9876543-K", "categoria_key": "cuento", "estado": "DEVUELTO",
        "dias": 14, "atraso": "A_TIEMPO",
    }]


def test_06_limpiar_prestamos__pendiente_usa_fecha_corte():
    filas = [
        fila_cruda("20/12/2023", "", rut=" 12.345.678-k"),
        fila_cruda("01/12/2023", "03/12/2023"),
    ]
    pendiente, devuelto = limpiar_prestamos(filas, "05/01/2024")
    assert (pendiente["estado"], pendiente["dias"], pendiente["atraso"]) == ("PENDIENTE", 16, "LEVE")
    assert pendiente["rut_key"] == "12345678-K"
    assert (devuelto["estado"], devuelto["dias"], devuelto["atraso"]) == ("DEVUELTO", 2, "A_TIEMPO")


def test_07_limpiar_prestamos__bordes_de_atraso():
    filas = [fila_cruda("01/03/2024", dev) for dev in ["15/03/2024", "16/03/2024", "22/03/2024", "23/03/2024"]]
    limpios = limpiar_prestamos(filas, FECHA_CORTE)
    assert [p["dias"] for p in limpios] == [14, 15, 21, 22]
    assert [p["atraso"] for p in limpios] == ["A_TIEMPO", "LEVE", "LEVE", "GRAVE"]


def test_08_limpiar_prestamos__archivo_completo():
    prestamos = prestamos_archivo()
    assert len(prestamos) == 18
    assert sum(p["dias"] for p in prestamos) == 281
    assert [p["atraso"] for p in prestamos].count("GRAVE") == 5
    assert [p["atraso"] for p in prestamos].count("LEVE") == 4
    assert sum(1 for p in prestamos if p["estado"] == "PENDIENTE") == 6
    assert prestamos[14]["rut_socio"] == " 7654321-0" and prestamos[14]["rut_key"] == "7654321-0"


def test_09_resumen_por_socio__fixture_con_desconocido():
    socios = {
        "1111111-1": {"nombre": "Ana Rojas", "tipo": "ALUMNO"},
        "2222222-K": {"nombre": "Luis Paz", "tipo": "DOCENTE"},
    }
    prestamos = [
        prestamo_limpio("1111111-1", 10, "DEVUELTO", "A_TIEMPO"),
        prestamo_limpio("3333333-3", 30, "PENDIENTE", "GRAVE"),
        prestamo_limpio("1111111-1", 5, "PENDIENTE", "A_TIEMPO"),
    ]
    assert resumen_por_socio(prestamos, socios) == {
        "1111111-1": {"nombre": "Ana Rojas", "tipo": "ALUMNO", "prestamos": 2, "pendientes": 1, "dias_totales": 15},
        "3333333-3": {"nombre": "DESCONOCIDO", "tipo": "DESCONOCIDO", "prestamos": 1, "pendientes": 1, "dias_totales": 30},
    }


def test_10_resumen_por_socio__archivo():
    resumen = resumen_por_socio(prestamos_archivo(), cargar_socios(RUTA_SOCIOS))
    assert resumen == {
        "12345678-9": {"nombre": "Ana Rojas", "tipo": "ALUMNO", "prestamos": 4, "pendientes": 0, "dias_totales": 57},
        "9876543-K": {"nombre": "Bruno Díaz", "tipo": "DOCENTE", "prestamos": 4, "pendientes": 1, "dias_totales": 74},
        "18222333-K": {"nombre": "Elena Vera", "tipo": "ALUMNO", "prestamos": 3, "pendientes": 1, "dias_totales": 40},
        "15111222-3": {"nombre": "Carla Muñoz", "tipo": "ALUMNO", "prestamos": 3, "pendientes": 1, "dias_totales": 29},
        "7654321-0": {"nombre": "Diego Soto", "tipo": "DOCENTE", "prestamos": 3, "pendientes": 2, "dias_totales": 51},
        "20111222-4": {"nombre": "DESCONOCIDO", "tipo": "DESCONOCIDO", "prestamos": 1, "pendientes": 1, "dias_totales": 30},
    }
    assert all(set(s) == CAMPOS_SOCIO for s in resumen.values())


def test_11_resumen_por_categoria__fixture_pendientes_y_empate():
    prestamos = [
        prestamo_limpio("1", 10, "DEVUELTO", "A_TIEMPO", "Veinte poemas", "poesía"),
        prestamo_limpio("1", 18, "DEVUELTO", "LEVE", "Canto general", "poesía"),
        prestamo_limpio("2", 25, "PENDIENTE", "GRAVE", "Canto general", "poesía"),
        prestamo_limpio("2", 3, "DEVUELTO", "A_TIEMPO", "La Celestina", "teatro"),
        prestamo_limpio("1", 4, "PENDIENTE", "A_TIEMPO", "Hamlet", "teatro"),
    ]
    resumen = resumen_por_categoria(prestamos)
    assert resumen == {
        "poesía": {"prestamos": 3, "pct_atraso": 66.67, "titulo_top": "Canto general"},
        "teatro": {"prestamos": 2, "pct_atraso": 0.0, "titulo_top": "Hamlet"},
    }
    assert all(set(c) == CAMPOS_CATEGORIA and type(c["pct_atraso"]) is float for c in resumen.values())


def test_12_resumen_por_categoria__archivo():
    assert resumen_por_categoria(prestamos_archivo()) == {
        "novela": {"prestamos": 7, "pct_atraso": 57.14, "titulo_top": "Rayuela"},
        "ciencia": {"prestamos": 7, "pct_atraso": 42.86, "titulo_top": "Cosmos"},
        "historia": {"prestamos": 4, "pct_atraso": 50.0, "titulo_top": "Historia de Chile"},
    }


def test_13_ranking_atrasos__fixture_con_empate():
    resumen = {"A": socio_resumen("Marta Ruiz"), "B": socio_resumen("Luis Paz"),
               "C": socio_resumen("Pedro Lara"), "D": socio_resumen("Sofía Ortiz")}
    prestamos = [
        prestamo_limpio("A", 30, "DEVUELTO", "GRAVE"),
        prestamo_limpio("C", 18, "DEVUELTO", "LEVE"),
        prestamo_limpio("B", 22, "PENDIENTE", "GRAVE"),
        prestamo_limpio("D", 40, "DEVUELTO", "GRAVE"),
        prestamo_limpio("A", 3, "DEVUELTO", "A_TIEMPO"),
        prestamo_limpio("D", 25, "PENDIENTE", "GRAVE"),
    ]
    assert ranking_atrasos(prestamos, resumen) == [
        {"nombre": "Sofía Ortiz", "graves": 2},
        {"nombre": "Luis Paz", "graves": 1},
        {"nombre": "Marta Ruiz", "graves": 1},
    ]


def test_14_ranking_atrasos__archivo():
    prestamos = prestamos_archivo()
    resumen = resumen_por_socio(prestamos, cargar_socios(RUTA_SOCIOS))
    assert ranking_atrasos(prestamos, resumen) == [
        {"nombre": "Bruno Díaz", "graves": 2},
        {"nombre": "Ana Rojas", "graves": 1},
        {"nombre": "DESCONOCIDO", "graves": 1},
        {"nombre": "Elena Vera", "graves": 1},
    ]


def test_15_ranking_atrasos__sin_graves_lista_vacia():
    resumen = {"A": socio_resumen("Marta Ruiz")}
    prestamos = [prestamo_limpio("A", 21, "DEVUELTO", "LEVE"), prestamo_limpio("A", 2, "PENDIENTE", "A_TIEMPO")]
    assert ranking_atrasos(prestamos, resumen) == []
