import os

from main_student import (
    cargar_tiendas,
    cargar_ventas,
    consolidar_por_tienda,
    limpiar_ventas,
    ranking_venta_por_m2,
    resumen_por_zona,
)

DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_VENTAS = os.path.join(DIR, "ventas.csv")
RUTA_TIENDAS = os.path.join(DIR, "tiendas.csv")

CAMPOS_TIENDA = {"nombre", "zona", "metros2", "total_ventas", "monto_total", "ventas_online"}
CAMPOS_ZONA = {"total_ventas", "monto_total", "ventas_online", "pct_online", "tienda_lider"}
CAMPOS_RANKING = {"tienda", "zona", "monto_total", "metros2", "venta_m2"}


def venta_limpia(tienda, zona, monto, canal, hora=10):
    return {
        "Fecha": "2024-04-01", "Hora": hora, "Zona": zona, "Tienda": tienda, "Producto": "X",
        "Cantidad": 1, "Precio_unitario": monto, "Canal": canal,
        "tienda_key": tienda.strip().lower(), "Monto": monto, "Franja": "MAÑANA",
    }


def datos_fixture():
    return {
        "maipú": {"nombre": "Maipú", "zona": "Centro", "metros2": 100, "total_ventas": 30, "monto_total": 5000, "ventas_online": 10},
        "la reina": {"nombre": "La Reina", "zona": "Centro", "metros2": 75, "total_ventas": 10, "monto_total": 5000, "ventas_online": 5},
        "iquique": {"nombre": "Iquique", "zona": "Norte", "metros2": 0, "total_ventas": 3, "monto_total": 900, "ventas_online": 1},
        "osorno": {"nombre": "Osorno", "zona": "Sur", "metros2": 60, "total_ventas": 8, "monto_total": 4000, "ventas_online": 0},
        "valdivia": {"nombre": "Valdivia", "zona": "Sur", "metros2": 50, "total_ventas": 4, "monto_total": 7000, "ventas_online": 4},
    }


def datos_archivo():
    ventas = limpiar_ventas(cargar_ventas(RUTA_VENTAS))
    return consolidar_por_tienda(ventas, cargar_tiendas(RUTA_TIENDAS))


def test_01_cargar_ventas__filas_y_tipos():
    ventas = cargar_ventas(RUTA_VENTAS)
    assert isinstance(ventas, list)
    assert len(ventas) == 16
    assert all(isinstance(v, str) for fila in ventas for v in fila.values())


def test_02_cargar_ventas__fila_sin_modificar():
    ventas = cargar_ventas(RUTA_VENTAS)
    assert ventas[1] == {
        "Fecha": "2024-03-01", "Hora": "13", "Zona": "C", "Tienda": " Providencia ", "Producto": "Mochila",
        "Cantidad": "1", "Precio_unitario": "25000", "Canal": "ONLINE",
    }


def test_03_cargar_tiendas__valores_exactos():
    assert cargar_tiendas(RUTA_TIENDAS) == {
        "PROVIDENCIA": 200, "ñuñoa": 148, "Antofagasta Centro ": 236,
        "concepción": 250, "Mall Plaza Norte": 85, "Puerto Montt": 180,
    }


def test_04_cargar_tiendas__metros_enteros():
    metros = cargar_tiendas(RUTA_TIENDAS)
    assert all(type(m) is int for m in metros.values())
    assert "Puerto Montt" in metros


def test_05_limpiar_ventas__tipos_y_monto():
    fila = {"Fecha": "2024-03-08", "Hora": "14", "Zona": "C", "Tienda": "  La Florida ", "Producto": "Mochila",
            "Cantidad": "3", "Precio_unitario": "2500", "Canal": "TIENDA"}
    assert limpiar_ventas([fila]) == [{
        "Fecha": "2024-03-08", "Hora": 14, "Zona": "C", "Tienda": "  La Florida ", "Producto": "Mochila",
        "Cantidad": 3, "Precio_unitario": 2500, "Canal": "TIENDA",
        "tienda_key": "la florida", "Monto": 7500, "Franja": "TARDE",
    }]


def test_06_limpiar_ventas__bordes_de_franja():
    filas = []
    for hora in ["9", "12", "13", "17", "18", "22"]:
        filas.append({"Fecha": "2024-03-08", "Hora": hora, "Zona": "N", "Tienda": "Arica", "Producto": "X",
                      "Cantidad": "1", "Precio_unitario": "100", "Canal": "TIENDA"})
    franjas = [v["Franja"] for v in limpiar_ventas(filas)]
    assert franjas == ["MAÑANA", "MAÑANA", "TARDE", "TARDE", "NOCHE", "NOCHE"]


def test_07_limpiar_ventas__clave_conserva_tildes():
    fila = {"Fecha": "2024-03-08", "Hora": "20", "Zona": "S", "Tienda": " ÑUÑOA Centro  ", "Producto": "X",
            "Cantidad": "2", "Precio_unitario": "300", "Canal": "ONLINE"}
    limpia = limpiar_ventas([fila])[0]
    assert limpia["tienda_key"] == "ñuñoa centro"
    assert limpia["Fecha"] == "2024-03-08" and limpia["Zona"] == "S"


def test_08_limpiar_ventas__archivo_completo():
    ventas = limpiar_ventas(cargar_ventas(RUTA_VENTAS))
    assert len(ventas) == 16
    assert sum(v["Monto"] for v in ventas) == 234000
    assert sum(1 for v in ventas if v["Franja"] == "NOCHE") == 5


def test_09_consolidar_por_tienda__fixture():
    metros = {"Las Condes": 120, "VIÑA DEL MAR ": 90, "Rancagua": 70}
    ventas = [
        venta_limpia("Las Condes", "C", 1000, "ONLINE"),
        venta_limpia("Viña del Mar", "C", 5000, "TIENDA"),
        venta_limpia(" las condes ", "C", 2000, "TIENDA"),
        venta_limpia("Chillán", "S", 800, "ONLINE"),
    ]
    assert consolidar_por_tienda(ventas, metros) == {
        "las condes": {"nombre": "Las Condes", "zona": "Centro", "metros2": 120, "total_ventas": 2, "monto_total": 3000, "ventas_online": 1},
        "viña del mar": {"nombre": "Viña del Mar", "zona": "Centro", "metros2": 90, "total_ventas": 1, "monto_total": 5000, "ventas_online": 0},
        "chillán": {"nombre": "Chillán", "zona": "Sur", "metros2": 0, "total_ventas": 1, "monto_total": 800, "ventas_online": 1},
    }


def test_10_consolidar_por_tienda__campos_y_tiendas_sin_ventas():
    metros = {"Las Condes": 120, "Rancagua": 70}
    datos = consolidar_por_tienda([venta_limpia("Las Condes", "C", 1000, "ONLINE")], metros)
    assert set(datos) == {"las condes"}
    assert set(datos["las condes"]) == CAMPOS_TIENDA


def test_11_consolidar_por_tienda__archivo():
    datos = datos_archivo()
    assert len(datos) == 6
    assert datos["providencia"] == {"nombre": "Providencia", "zona": "Centro", "metros2": 200, "total_ventas": 3, "monto_total": 41500, "ventas_online": 1}
    assert datos["temuco"]["metros2"] == 0
    assert datos["antofagasta centro"]["metros2"] == 236


def test_12_resumen_por_zona__fixture_con_empate():
    assert resumen_por_zona(datos_fixture()) == {
        "Centro": {"total_ventas": 40, "monto_total": 10000, "ventas_online": 15, "pct_online": 37.5, "tienda_lider": "La Reina"},
        "Norte": {"total_ventas": 3, "monto_total": 900, "ventas_online": 1, "pct_online": 33.33, "tienda_lider": "Iquique"},
        "Sur": {"total_ventas": 12, "monto_total": 11000, "ventas_online": 4, "pct_online": 33.33, "tienda_lider": "Valdivia"},
    }


def test_13_resumen_por_zona__campos_exactos():
    resumen = resumen_por_zona(datos_fixture())
    for zona in resumen.values():
        assert set(zona) == CAMPOS_ZONA
        assert isinstance(zona["pct_online"], float)


def test_14_resumen_por_zona__archivo():
    assert resumen_por_zona(datos_archivo()) == {
        "Centro": {"total_ventas": 6, "monto_total": 78500, "ventas_online": 2, "pct_online": 33.33, "tienda_lider": "Providencia"},
        "Norte": {"total_ventas": 5, "monto_total": 84500, "ventas_online": 2, "pct_online": 40.0, "tienda_lider": "Antofagasta Centro"},
        "Sur": {"total_ventas": 5, "monto_total": 71000, "ventas_online": 3, "pct_online": 60.0, "tienda_lider": "Concepción"},
    }


def test_15_ranking_venta_por_m2__fixture_con_empate():
    ranking = ranking_venta_por_m2(datos_fixture())
    assert [t["tienda"] for t in ranking] == ["Valdivia", "La Reina", "Osorno", "Maipú"]
    assert [t["venta_m2"] for t in ranking] == [140.0, 66.67, 66.67, 50.0]


def test_16_ranking_venta_por_m2__omite_sin_metros_y_campos():
    ranking = ranking_venta_por_m2(datos_fixture())
    assert "Iquique" not in [t["tienda"] for t in ranking]
    assert all(set(t) == CAMPOS_RANKING for t in ranking)
    assert ranking[0] == {"tienda": "Valdivia", "zona": "Sur", "monto_total": 7000, "metros2": 50, "venta_m2": 140.0}


def test_17_ranking_venta_por_m2__archivo():
    ranking = ranking_venta_por_m2(datos_archivo())
    assert [(t["tienda"], t["venta_m2"]) for t in ranking] == [
        ("Mall Plaza Norte", 300.0),
        ("Antofagasta Centro", 250.0),
        ("Ñuñoa", 250.0),
        ("Providencia", 207.5),
        ("Concepción", 160.0),
    ]


def test_18_ranking_venta_por_m2__tipos():
    ranking = ranking_venta_por_m2(datos_archivo())
    assert isinstance(ranking, list)
    assert all(type(t["venta_m2"]) is float for t in ranking)
    assert all(type(t["metros2"]) is int for t in ranking)
