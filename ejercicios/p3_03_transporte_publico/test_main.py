import json
import os

from main_student import (
    cargar_estaciones,
    cargar_viajes,
    limpiar_viajes,
    resumen_por_linea,
    tarjetas_frecuentes,
    viajes_por_estacion,
)

DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_VIAJES = os.path.join(DIR, "viajes.csv")
RUTA_ESTACIONES = os.path.join(DIR, "estaciones.json")

CAMPOS_ESTACION = {"estacion", "linea", "total_viajes", "recaudacion", "viajes_punta"}
CAMPOS_LINEA = {"total_viajes", "recaudacion", "pct_punta", "estacion_top"}
CAMPOS_TARJETA = {"tarjeta", "viajes", "gasto"}


def viaje_crudo(fecha_hora, origen="Franklin", tarifa="710"):
    return {
        "id_viaje": "99", "tarjeta": "T1", "fecha_hora": fecha_hora, "estacion_origen": origen,
        "estacion_destino": "Baquedano", "tarifa": tarifa, "tipo_tarjeta": "ADULTO",
    }


def viaje_limpio(origen, tarifa, periodo, tarjeta="T1"):
    return {
        "id_viaje": "1", "tarjeta": tarjeta, "fecha_hora": "2024-09-02 08:00", "estacion_origen": origen,
        "estacion_destino": "X", "tarifa": tarifa, "tipo_tarjeta": "ADULTO",
        "hora": 8, "origen_key": origen.strip().lower(), "periodo": periodo,
    }


def datos_fixture():
    return {
        "santa ana": {"estacion": "Santa Ana", "linea": "L5", "total_viajes": 3, "recaudacion": 2100, "viajes_punta": 1},
        "alameda": {"estacion": "Alameda", "linea": "L1", "total_viajes": 3, "recaudacion": 2490, "viajes_punta": 2},
        "cal y canto": {"estacion": "Cal y Canto", "linea": "L5", "total_viajes": 3, "recaudacion": 1800, "viajes_punta": 1},
        "estación nueva": {"estacion": "Estación Nueva", "linea": "SIN LINEA", "total_viajes": 1, "recaudacion": 640, "viajes_punta": 0},
    }


def viajes_archivo():
    return limpiar_viajes(cargar_viajes(RUTA_VIAJES))


def datos_archivo():
    return viajes_por_estacion(viajes_archivo(), cargar_estaciones(RUTA_ESTACIONES))


def test_01_cargar_viajes__filas_y_tipos():
    viajes = cargar_viajes(RUTA_VIAJES)
    assert len(viajes) == 20
    assert all(isinstance(v, str) for fila in viajes for v in fila.values())


def test_02_cargar_viajes__fila_sin_modificar():
    assert cargar_viajes(RUTA_VIAJES)[6] == {
        "id_viaje": "7", "tarjeta": "T500", "fecha_hora": "2024-09-03 19:15", "estacion_origen": "  LOS HÉROES  ",
        "estacion_destino": "Franklin", "tarifa": "830", "tipo_tarjeta": "ADULTO",
    }


def test_03_cargar_estaciones__archivo():
    assert cargar_estaciones(RUTA_ESTACIONES) == {
        "los héroes": {"linea": "L1", "comuna": "Santiago"},
        "baquedano": {"linea": "L1", "comuna": "Providencia"},
        "tobalaba": {"linea": "L1", "comuna": "Providencia"},
        "la cisterna": {"linea": "L2", "comuna": "La Cisterna"},
        "franklin": {"linea": "L2", "comuna": "Santiago"},
        "plaza de maipú": {"linea": "L5", "comuna": "Maipú"},
        "ñuble": {"linea": "L5", "comuna": "Ñuñoa"},
    }


def test_04_cargar_estaciones__fixture_anidado(tmp_path):
    ruta = tmp_path / "red.json"
    red = {"lineas": [
        {"linea": "L4", "estaciones": [{"nombre": " GRECIA ", "comuna": "Peñalolén"}]},
        {"linea": "L6", "estaciones": [{"nombre": "Ñuñoa", "comuna": "Ñuñoa"}, {"nombre": "Estadio Nacional", "comuna": "Ñuñoa"}]},
    ]}
    ruta.write_text(json.dumps(red, ensure_ascii=False), encoding="utf-8")
    assert cargar_estaciones(str(ruta)) == {
        "grecia": {"linea": "L4", "comuna": "Peñalolén"},
        "ñuñoa": {"linea": "L6", "comuna": "Ñuñoa"},
        "estadio nacional": {"linea": "L6", "comuna": "Ñuñoa"},
    }


def test_05_limpiar_viajes__ejemplo():
    fila = viaje_crudo("2024-09-03 19:15", origen="  LOS HÉROES  ", tarifa="830")
    assert limpiar_viajes([fila]) == [{
        "id_viaje": "99", "tarjeta": "T1", "fecha_hora": "2024-09-03 19:15", "estacion_origen": "  LOS HÉROES  ",
        "estacion_destino": "Baquedano", "tarifa": 830, "tipo_tarjeta": "ADULTO",
        "hora": 19, "origen_key": "los héroes", "periodo": "PUNTA",
    }]


def test_06_limpiar_viajes__bordes_de_periodo():
    horas = ["06", "07", "08", "09", "17", "18", "19", "20", "00", "23"]
    viajes = limpiar_viajes([viaje_crudo(f"2024-09-02 {h}:30") for h in horas])
    assert [v["hora"] for v in viajes] == [6, 7, 8, 9, 17, 18, 19, 20, 0, 23]
    assert [v["periodo"] for v in viajes] == ["BAJO", "PUNTA", "PUNTA", "VALLE", "VALLE", "PUNTA", "PUNTA", "BAJO", "BAJO", "BAJO"]


def test_07_limpiar_viajes__archivo():
    viajes = viajes_archivo()
    assert sum(v["tarifa"] for v in viajes) == 12320
    assert [sum(1 for v in viajes if v["periodo"] == p) for p in ["PUNTA", "VALLE", "BAJO"]] == [9, 6, 5]
    assert viajes[18]["origen_key"] == "baquedano"


def test_08_viajes_por_estacion__fixture():
    estaciones = {"los héroes": {"linea": "L1", "comuna": "Santiago"}, "franklin": {"linea": "L2", "comuna": "Santiago"}}
    viajes = [
        viaje_limpio(" los HÉROES ", 830, "PUNTA"),
        viaje_limpio("Los Héroes", 710, "VALLE"),
        viaje_limpio("Franklin", 640, "BAJO"),
        viaje_limpio("Pajaritos", 830, "PUNTA"),
    ]
    assert viajes_por_estacion(viajes, estaciones) == {
        "los héroes": {"estacion": "los HÉROES", "linea": "L1", "total_viajes": 2, "recaudacion": 1540, "viajes_punta": 1},
        "franklin": {"estacion": "Franklin", "linea": "L2", "total_viajes": 1, "recaudacion": 640, "viajes_punta": 0},
        "pajaritos": {"estacion": "Pajaritos", "linea": "SIN LINEA", "total_viajes": 1, "recaudacion": 830, "viajes_punta": 1},
    }


def test_09_viajes_por_estacion__archivo():
    datos = datos_archivo()
    assert len(datos) == 8
    assert all(set(d) == CAMPOS_ESTACION for d in datos.values())
    assert datos["baquedano"] == {"estacion": "baquedano", "linea": "L1", "total_viajes": 4, "recaudacion": 2040, "viajes_punta": 2}
    assert datos["los héroes"] == {"estacion": "Los Héroes", "linea": "L1", "total_viajes": 3, "recaudacion": 2300, "viajes_punta": 2}
    assert datos["quinta normal"] == {"estacion": "Quinta Normal", "linea": "SIN LINEA", "total_viajes": 2, "recaudacion": 820, "viajes_punta": 0}


def test_10_resumen_por_linea__fixture_con_empate():
    assert resumen_por_linea(datos_fixture()) == {
        "L5": {"total_viajes": 6, "recaudacion": 3900, "pct_punta": 33.33, "estacion_top": "Cal y Canto"},
        "L1": {"total_viajes": 3, "recaudacion": 2490, "pct_punta": 66.67, "estacion_top": "Alameda"},
        "SIN LINEA": {"total_viajes": 1, "recaudacion": 640, "pct_punta": 0.0, "estacion_top": "Estación Nueva"},
    }


def test_11_resumen_por_linea__campos_exactos():
    resumen = resumen_por_linea(datos_fixture())
    assert len(resumen) == 3
    for linea in resumen.values():
        assert set(linea) == CAMPOS_LINEA
        assert isinstance(linea["pct_punta"], float)


def test_12_resumen_por_linea__archivo():
    assert resumen_por_linea(datos_archivo()) == {
        "L1": {"total_viajes": 10, "recaudacion": 5670, "pct_punta": 60.0, "estacion_top": "baquedano"},
        "L2": {"total_viajes": 4, "recaudacion": 2940, "pct_punta": 50.0, "estacion_top": "Franklin"},
        "SIN LINEA": {"total_viajes": 2, "recaudacion": 820, "pct_punta": 0.0, "estacion_top": "Quinta Normal"},
        "L5": {"total_viajes": 4, "recaudacion": 2890, "pct_punta": 25.0, "estacion_top": "Plaza de Maipú"},
    }


def test_13_tarjetas_frecuentes__archivo():
    assert tarjetas_frecuentes(viajes_archivo(), 3) == [
        {"tarjeta": "T100", "viajes": 4, "gasto": 3010},
        {"tarjeta": "T200", "viajes": 4, "gasto": 1000},
        {"tarjeta": "T300", "viajes": 3, "gasto": 2110},
        {"tarjeta": "T500", "viajes": 3, "gasto": 2490},
    ]


def test_14_tarjetas_frecuentes__fixture_empate():
    viajes = [
        viaje_limpio("A", 500, "VALLE", "T9"),
        viaje_limpio("A", 300, "VALLE", "T1"),
        viaje_limpio("A", 800, "VALLE", "T5"),
        viaje_limpio("A", 100, "VALLE", "T3"),
        viaje_limpio("A", 500, "VALLE", "T9"),
        viaje_limpio("A", 400, "VALLE", "T1"),
        viaje_limpio("A", 100, "VALLE", "T3"),
    ]
    assert tarjetas_frecuentes(viajes, 2) == [
        {"tarjeta": "T1", "viajes": 2, "gasto": 700},
        {"tarjeta": "T3", "viajes": 2, "gasto": 200},
        {"tarjeta": "T9", "viajes": 2, "gasto": 1000},
    ]
    assert tarjetas_frecuentes(viajes, 3) == []


def test_15_tarjetas_frecuentes__minimo_uno_y_campos():
    tarjetas = tarjetas_frecuentes(viajes_archivo(), 1)
    assert len(tarjetas) == 8
    assert all(set(t) == CAMPOS_TARJETA for t in tarjetas)
    assert [t["tarjeta"] for t in tarjetas[-4:]] == ["T400", "T600", "T700", "T800"]
