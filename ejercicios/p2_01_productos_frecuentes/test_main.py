from main_student import productos_frecuentes


def test_01_productos_frecuentes__ejemplo_basico():
    ventas = ["lapiz", "cuaderno", "lapiz", "goma", "cuaderno", "lapiz"]
    assert productos_frecuentes(ventas, 2) == ["lapiz", "cuaderno"]


def test_02_productos_frecuentes__normaliza_mayusculas_y_espacios():
    ventas = [" Cuaderno", "cuaderno ", "CUADERNO", "Lapiz"]
    assert productos_frecuentes(ventas, 1) == ["cuaderno", "lapiz"]


def test_03_productos_frecuentes__empate_se_ordena_alfabetico():
    ventas = ["tijeras", "goma", "regla", "goma", "tijeras", "regla"]
    assert productos_frecuentes(ventas, 1) == ["goma", "regla", "tijeras"]


def test_04_productos_frecuentes__exactamente_el_minimo_cuenta():
    ventas = ["goma", "goma", "regla"]
    assert productos_frecuentes(ventas, 2) == ["goma"]


def test_05_productos_frecuentes__lista_vacia_y_un_solo_producto():
    assert productos_frecuentes([], 1) == []
    assert productos_frecuentes(["sobre", "sobre"], 2) == ["sobre"]


def test_06_productos_frecuentes__ninguno_cumple_salvo_al_normalizar():
    assert productos_frecuentes(["goma", "regla"], 3) == []
    assert productos_frecuentes(["goma ", " Goma", "GOMA", "regla"], 3) == ["goma"]


def test_07_productos_frecuentes__orden_por_cantidad_descendente():
    ventas = ["regla", "goma", "goma", "tijeras", "tijeras", "tijeras"]
    assert productos_frecuentes(ventas, 1) == ["tijeras", "goma", "regla"]


def test_08_productos_frecuentes__mezcla_normalizacion_y_desempate():
    ventas = ["Borrador", "lapiz", " LAPIZ", "borrador ", "agenda", "agenda", "Agenda", "clip"]
    assert productos_frecuentes(ventas, 2) == ["agenda", "borrador", "lapiz"]


def test_09_productos_frecuentes__minimo_uno_devuelve_todos_ordenados():
    assert productos_frecuentes(["sobre", "carpeta"], 1) == ["carpeta", "sobre"]


def test_10_productos_frecuentes__mismo_producto_escrito_distinto():
    ventas = ["  Goma  ", "GOMA", "goma"]
    assert productos_frecuentes(ventas, 3) == ["goma"]
