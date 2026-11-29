from main_student import distancias_desde, pedidos_en_rango


def barrio_con_edificios():
    return [[".", ".", "#"], ["#", ".", "."], [".", ".", "."]]


def test_01_distancias_desde__barrio_abierto():
    mapa = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
    assert distancias_desde(mapa, 0, 0) == [[0, 1, 2], [1, 2, 3], [2, 3, 4]]


def test_02_distancias_desde__con_edificios():
    assert distancias_desde(barrio_con_edificios(), 0, 0) == [[0, 1, -1], [-1, 2, 3], [4, 3, 4]]


def test_03_distancias_desde__calles_inalcanzables():
    mapa = [[".", "#", "."], [".", "#", "."]]
    assert distancias_desde(mapa, 0, 0) == [[0, -1, -1], [1, -1, -1]]


def test_04_distancias_desde__mas_columnas_que_filas():
    mapa = [[".", ".", "#", ".", "."], [".", ".", ".", ".", "#"]]
    assert distancias_desde(mapa, 0, 4) == [[6, 5, -1, 1, 0], [5, 4, 3, 2, -1]]


def test_05_distancias_desde__mas_filas_que_columnas():
    mapa = [["."], ["."], ["."], ["."]]
    assert distancias_desde(mapa, 1, 0) == [[1], [0], [1], [2]]


def test_06_distancias_desde__rodea_un_edificio():
    mapa = [[".", ".", "."], [".", "#", "."], [".", ".", "."]]
    assert distancias_desde(mapa, 0, 0) == [[0, 1, 2], [1, -1, 3], [2, 3, 4]]


def test_07_distancias_desde__origen_en_el_centro():
    mapa = [[".", ".", "."], [".", ".", "."], [".", ".", "."]]
    assert distancias_desde(mapa, 1, 1) == [[2, 1, 2], [1, 0, 1], [2, 1, 2]]


def test_08_pedidos_en_rango__ejemplo_ordenado():
    pedidos = {"P3": [2, 2], "P1": [1, 1], "P2": [0, 1]}
    assert pedidos_en_rango(barrio_con_edificios(), 0, 0, pedidos, 2) == ["P1", "P2"]


def test_09_pedidos_en_rango__inalcanzables_no_cuentan():
    mapa = [[".", "#", "."], [".", "#", "."]]
    pedidos = {"C": [1, 2], "A": [1, 0], "B": [0, 2]}
    assert pedidos_en_rango(mapa, 0, 0, pedidos, 5) == ["A"]


def test_10_pedidos_en_rango__limite_incluido():
    pedidos = {"P5": [2, 0], "P4": [2, 1], "P0": [0, 0]}
    assert pedidos_en_rango(barrio_con_edificios(), 0, 0, pedidos, 3) == ["P0", "P4"]
