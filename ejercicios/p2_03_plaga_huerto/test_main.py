import copy

from main_student import avanzar_un_dia, simular


def test_01_avanzar_un_dia__ejemplo_1():
    huerto = [["P", "S", "."], ["S", "P", "S"]]
    assert avanzar_un_dia(huerto) == [["P", "P", "."], ["P", "P", "S"]]


def test_02_avanzar_un_dia__contagios_simultaneos():
    huerto = [["P", "S", "S"], ["P", "S", "S"]]
    assert avanzar_un_dia(huerto) == [["P", "P", "S"], ["P", "P", "S"]]


def test_03_avanzar_un_dia__no_modifica_la_entrada():
    huerto = [["P", "P", "S"], ["P", "S", "S"], ["S", "S", "S"]]
    original = copy.deepcopy(huerto)
    avanzar_un_dia(huerto)
    assert huerto == original


def test_04_avanzar_un_dia__mas_columnas_que_filas():
    huerto = [["P", "P", "S", "S"], ["S", "S", "S", "P"]]
    assert avanzar_un_dia(huerto) == [["P", "P", "P", "S"], ["P", "P", "P", "P"]]


def test_05_avanzar_un_dia__mas_filas_que_columnas():
    huerto = [["P"], ["S"], ["P"]]
    assert avanzar_un_dia(huerto) == [["P"], ["P"], ["P"]]


def test_06_avanzar_un_dia__una_vecina_no_contagia_dos_si():
    huerto = [["P", "S", "P"], ["S", ".", "."]]
    assert avanzar_un_dia(huerto) == [["P", "P", "P"], ["S", ".", "."]]


def test_07_simular__dos_dias():
    huerto = [["P", "S", "S"], ["P", "S", "S"]]
    assert simular(huerto, 2) == {"huerto": [["P", "P", "P"], ["P", "P", "P"]], "con_plaga": 6, "sanas": 0}


def test_08_simular__cero_dias_no_avanza_y_dos_si():
    huerto = [["P", "S", "."], ["S", "P", "S"]]
    assert simular(huerto, 0) == {"huerto": [["P", "S", "."], ["S", "P", "S"]], "con_plaga": 2, "sanas": 3}
    assert simular(huerto, 2) == {"huerto": [["P", "P", "."], ["P", "P", "P"]], "con_plaga": 5, "sanas": 0}


def test_09_simular__un_dia():
    huerto = [["P", "S", "."], ["S", "P", "S"]]
    assert simular(huerto, 1) == {"huerto": [["P", "P", "."], ["P", "P", "S"]], "con_plaga": 4, "sanas": 1}


def test_10_simular__sin_plaga_no_cambia_con_plaga_avanza():
    huerto = [["S", "S"], ["S", "S"]]
    assert simular(huerto, 5) == {"huerto": [["S", "S"], ["S", "S"]], "con_plaga": 0, "sanas": 4}
    huerto = [["P", "S"], ["P", "S"], ["S", "S"]]
    assert simular(huerto, 5) == {"huerto": [["P", "P"], ["P", "P"], ["P", "P"]], "con_plaga": 6, "sanas": 0}
