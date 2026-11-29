import json
import os

from main_student import (
    cargar_partidos,
    limpiar_partidos,
    ranking,
    resumen_por_ciudad,
    tabla_posiciones,
)

DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_PARTIDOS = os.path.join(DIR, "partidos.csv")
RUTA_EQUIPOS = os.path.join(DIR, "equipos.json")

CAMPOS_TABLA = {"equipo", "pj", "pg", "pe", "pp", "gf", "gc", "dg", "puntos"}
CAMPOS_RANKING = {"posicion", "equipo", "puntos", "dg"}
CAMPOS_CIUDAD = {"equipos", "puntos", "promedio_puntos", "lider"}


def partido_crudo(local, visita, goles_local, goles_visita):
    return {"fecha": "2024-05-01", "local": local, "visita": visita,
            "goles_local": goles_local, "goles_visita": goles_visita}


def partido_limpio(local, visita, goles_local, goles_visita, resultado):
    return {
        "fecha": "2024-05-01", "local": local, "visita": visita,
        "goles_local": goles_local, "goles_visita": goles_visita,
        "local_key": local.strip().lower(), "visita_key": visita.strip().lower(), "resultado": resultado,
    }


def fila_tabla(equipo, puntos, dg=0, gf=0):
    return {"equipo": equipo, "pj": 5, "pg": 0, "pe": 0, "pp": 0, "gf": gf, "gc": gf - dg, "dg": dg, "puntos": puntos}


def tabla_fixture(*filas):
    return {f["equipo"].lower(): f for f in filas}


def equipos_archivo():
    with open(RUTA_EQUIPOS, encoding="utf-8") as f:
        return json.load(f)["equipos"]


def tabla_archivo():
    return tabla_posiciones(limpiar_partidos(cargar_partidos(RUTA_PARTIDOS)))


def test_01_cargar_partidos__filas_y_tipos():
    partidos = cargar_partidos(RUTA_PARTIDOS)
    assert isinstance(partidos, list)
    assert len(partidos) == 16
    assert all(isinstance(v, str) for fila in partidos for v in fila.values())


def test_02_cargar_partidos__fila_sin_modificar():
    partidos = cargar_partidos(RUTA_PARTIDOS)
    assert partidos[2] == {
        "fecha": "2024-03-03", "local": "Everton", "visita": " Huachipato ",
        "goles_local": "1", "goles_visita": "2",
    }


def test_03_limpiar_partidos__tipos_y_claves():
    fila = partido_crudo(" COLO COLO", "Universidad de Chile ", "3", "1")
    assert limpiar_partidos([fila]) == [{
        "fecha": "2024-05-01", "local": " COLO COLO", "visita": "Universidad de Chile ",
        "goles_local": 3, "goles_visita": 1,
        "local_key": "colo colo", "visita_key": "universidad de chile", "resultado": "LOCAL",
    }]


def test_04_limpiar_partidos__tres_resultados():
    filas = [
        partido_crudo("Rangers", "Audax", "0", "2"),
        partido_crudo("Rangers", "Audax", "2", "2"),
        partido_crudo("Rangers", "Audax", "10", "9"),
    ]
    assert [p["resultado"] for p in limpiar_partidos(filas)] == ["VISITA", "EMPATE", "LOCAL"]


def test_05_limpiar_partidos__archivo():
    partidos = limpiar_partidos(cargar_partidos(RUTA_PARTIDOS))
    resultados = [p["resultado"] for p in partidos]
    assert (resultados.count("LOCAL"), resultados.count("VISITA"), resultados.count("EMPATE")) == (6, 3, 7)
    assert sum(p["goles_local"] + p["goles_visita"] for p in partidos) == 31
    assert len({p["local_key"] for p in partidos} | {p["visita_key"] for p in partidos}) == 6


def test_06_tabla_posiciones__fixture():
    partidos = [
        partido_limpio("Rangers", "Ñublense", 2, 1, "LOCAL"),
        partido_limpio(" ñublense", "Iquique", 0, 0, "EMPATE"),
        partido_limpio("Iquique", "RANGERS", 3, 3, "EMPATE"),
    ]
    assert tabla_posiciones(partidos) == {
        "rangers": {"equipo": "Rangers", "pj": 2, "pg": 1, "pe": 1, "pp": 0, "gf": 5, "gc": 4, "dg": 1, "puntos": 4},
        "ñublense": {"equipo": "Ñublense", "pj": 2, "pg": 0, "pe": 1, "pp": 1, "gf": 1, "gc": 2, "dg": -1, "puntos": 1},
        "iquique": {"equipo": "Iquique", "pj": 2, "pg": 0, "pe": 2, "pp": 0, "gf": 3, "gc": 3, "dg": 0, "puntos": 2},
    }


def test_07_tabla_posiciones__nombre_primera_aparicion_y_campos():
    partidos = [
        partido_limpio("Audax", " COLO COLO ", 1, 0, "LOCAL"),
        partido_limpio("Colo Colo", "Audax", 2, 0, "LOCAL"),
    ]
    tabla = tabla_posiciones(partidos)
    assert set(tabla) == {"audax", "colo colo"}
    assert tabla["colo colo"] == {"equipo": "COLO COLO", "pj": 2, "pg": 1, "pe": 0, "pp": 1, "gf": 2, "gc": 1, "dg": 1, "puntos": 3}
    assert all(set(f) == CAMPOS_TABLA for f in tabla.values())


def test_08_tabla_posiciones__archivo():
    assert tabla_archivo() == {
        "colo colo": {"equipo": "Colo Colo", "pj": 5, "pg": 2, "pe": 3, "pp": 0, "gf": 5, "gc": 3, "dg": 2, "puntos": 9},
        "universidad de chile": {"equipo": "Universidad de Chile", "pj": 6, "pg": 2, "pe": 3, "pp": 1, "gf": 7, "gc": 4, "dg": 3, "puntos": 9},
        "universidad católica": {"equipo": "Universidad Católica", "pj": 5, "pg": 3, "pe": 1, "pp": 1, "gf": 5, "gc": 3, "dg": 2, "puntos": 10},
        "cobreloa": {"equipo": "Cobreloa", "pj": 5, "pg": 1, "pe": 2, "pp": 2, "gf": 5, "gc": 7, "dg": -2, "puntos": 5},
        "everton": {"equipo": "Everton", "pj": 6, "pg": 0, "pe": 3, "pp": 3, "gf": 4, "gc": 7, "dg": -3, "puntos": 3},
        "huachipato": {"equipo": "Huachipato", "pj": 5, "pg": 1, "pe": 2, "pp": 2, "gf": 5, "gc": 7, "dg": -2, "puntos": 5},
    }


def test_09_ranking__fixture_todos_los_desempates():
    tabla = tabla_fixture(
        fila_tabla("Audax", 10, dg=2, gf=12),
        fila_tabla("Rangers", 7, dg=1, gf=8),
        fila_tabla("Ñublense", 3, dg=-4, gf=2),
        fila_tabla("Coquimbo", 7, dg=1, gf=6),
        fila_tabla("Palestino", 10, dg=5, gf=9),
        fila_tabla("Cobresal", 7, dg=1, gf=8),
    )
    assert [f["equipo"] for f in ranking(tabla)] == ["Palestino", "Audax", "Cobresal", "Rangers", "Coquimbo", "Ñublense"]


def test_10_ranking__posiciones_y_campos():
    tabla = tabla_fixture(fila_tabla("Audax", 4, dg=1, gf=3), fila_tabla("Rangers", 6, dg=-1, gf=2))
    resultado = ranking(tabla)
    assert resultado == [
        {"posicion": 1, "equipo": "Rangers", "puntos": 6, "dg": -1},
        {"posicion": 2, "equipo": "Audax", "puntos": 4, "dg": 1},
    ]
    assert all(set(f) == CAMPOS_RANKING for f in resultado)


def test_11_ranking__archivo():
    assert ranking(tabla_archivo()) == [
        {"posicion": 1, "equipo": "Universidad Católica", "puntos": 10, "dg": 2},
        {"posicion": 2, "equipo": "Universidad de Chile", "puntos": 9, "dg": 3},
        {"posicion": 3, "equipo": "Colo Colo", "puntos": 9, "dg": 2},
        {"posicion": 4, "equipo": "Cobreloa", "puntos": 5, "dg": -2},
        {"posicion": 5, "equipo": "Huachipato", "puntos": 5, "dg": -2},
        {"posicion": 6, "equipo": "Everton", "puntos": 3, "dg": -3},
    ]


def test_12_resumen_por_ciudad__fixture_y_desconocida():
    tabla = tabla_fixture(
        fila_tabla("Palestino", 9),
        fila_tabla("Audax", 4),
        fila_tabla("Magallanes", 4),
        fila_tabla("Rangers", 6),
        fila_tabla("Deportes Limache", 7),
    )
    equipos = [
        {"nombre": "PALESTINO ", "ciudad": "Santiago", "fundacion": 1920},
        {"nombre": "audax", "ciudad": "Santiago", "fundacion": 1910},
        {"nombre": " Magallanes", "ciudad": "Santiago", "fundacion": 1897},
        {"nombre": "Rangers", "ciudad": "Talca", "fundacion": 1902},
        {"nombre": "Cobresal", "ciudad": "El Salvador", "fundacion": 1979},
    ]
    assert resumen_por_ciudad(tabla, equipos) == {
        "Santiago": {"equipos": 3, "puntos": 17, "promedio_puntos": 5.67, "lider": "Palestino"},
        "Talca": {"equipos": 1, "puntos": 6, "promedio_puntos": 6.0, "lider": "Rangers"},
        "Desconocida": {"equipos": 1, "puntos": 7, "promedio_puntos": 7.0, "lider": "Deportes Limache"},
    }


def test_13_resumen_por_ciudad__lider_empate_y_campos():
    tabla = tabla_fixture(
        fila_tabla("Magallanes", 6, dg=8),
        fila_tabla("Audax", 6, dg=-3),
        fila_tabla("Palestino", 2),
    )
    equipos = [
        {"nombre": "MAGALLANES", "ciudad": "Santiago", "fundacion": 1897},
        {"nombre": "Audax ", "ciudad": "Santiago", "fundacion": 1910},
        {"nombre": "palestino", "ciudad": "Santiago", "fundacion": 1920},
    ]
    resumen = resumen_por_ciudad(tabla, equipos)
    assert resumen == {"Santiago": {"equipos": 3, "puntos": 14, "promedio_puntos": 4.67, "lider": "Audax"}}
    assert set(resumen["Santiago"]) == CAMPOS_CIUDAD
    assert type(resumen["Santiago"]["promedio_puntos"]) is float


def test_14_resumen_por_ciudad__archivo():
    assert resumen_por_ciudad(tabla_archivo(), equipos_archivo()) == {
        "Santiago": {"equipos": 2, "puntos": 18, "promedio_puntos": 9.0, "lider": "Colo Colo"},
        "Calama": {"equipos": 1, "puntos": 5, "promedio_puntos": 5.0, "lider": "Cobreloa"},
        "Viña del Mar": {"equipos": 1, "puntos": 3, "promedio_puntos": 3.0, "lider": "Everton"},
        "Talcahuano": {"equipos": 1, "puntos": 5, "promedio_puntos": 5.0, "lider": "Huachipato"},
        "Desconocida": {"equipos": 1, "puntos": 10, "promedio_puntos": 10.0, "lider": "Universidad Católica"},
    }
