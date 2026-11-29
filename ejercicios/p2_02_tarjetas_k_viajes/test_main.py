from main_student import tarjetas_con_k_viajes


def armar_viajes(tarjetas):
    return [{"tarjeta": tarjeta, "estacion": "Baquedano"} for tarjeta in tarjetas]


def test_01_tarjetas_con_k_viajes__ejemplo_basico():
    viajes = armar_viajes(["A12", "B07", "C33", "A12", "C33"])
    assert tarjetas_con_k_viajes(viajes, 2) == ["A12", "C33"]


def test_02_tarjetas_con_k_viajes__k_uno_todas_distintas():
    viajes = armar_viajes(["Z9", "A12", "M4"])
    assert tarjetas_con_k_viajes(viajes, 1) == ["A12", "M4", "Z9"]


def test_03_tarjetas_con_k_viajes__lista_vacia_y_una_tarjeta():
    assert tarjetas_con_k_viajes([], 1) == []
    assert tarjetas_con_k_viajes(armar_viajes(["B07", "B07"]), 2) == ["B07"]


def test_04_tarjetas_con_k_viajes__ninguna_tiene_k_viajes():
    viajes = armar_viajes(["A12", "A12", "B07"])
    assert tarjetas_con_k_viajes(viajes, 3) == []


def test_05_tarjetas_con_k_viajes__sin_duplicados():
    viajes = armar_viajes(["A12", "A12", "A12", "A12"])
    assert tarjetas_con_k_viajes(viajes, 4) == ["A12"]


def test_06_tarjetas_con_k_viajes__orden_alfabetico():
    viajes = armar_viajes(["D1", "C1", "B1", "D1", "C1", "B1"])
    assert tarjetas_con_k_viajes(viajes, 2) == ["B1", "C1", "D1"]


def test_07_tarjetas_con_k_viajes__exactamente_k_no_mas():
    viajes = armar_viajes(["A12", "A12", "A12", "B07", "B07"])
    assert tarjetas_con_k_viajes(viajes, 2) == ["B07"]


def test_08_tarjetas_con_k_viajes__la_estacion_no_importa():
    viajes = [
        {"tarjeta": "A12", "estacion": "Baquedano"},
        {"tarjeta": "A12", "estacion": "Los Héroes"},
        {"tarjeta": "B07", "estacion": "Baquedano"},
    ]
    assert tarjetas_con_k_viajes(viajes, 2) == ["A12"]


def test_09_tarjetas_con_k_viajes__un_solo_viaje():
    viajes = armar_viajes(["A12"])
    assert tarjetas_con_k_viajes(viajes, 1) == ["A12"]


def test_10_tarjetas_con_k_viajes__k_mayor_que_el_total():
    viajes = armar_viajes(["A12", "B07"])
    assert tarjetas_con_k_viajes(viajes, 5) == []
