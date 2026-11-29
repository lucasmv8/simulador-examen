from main_student import calcular_multas, socio_con_mayor_multa


def test_01_calcular_multas__ejemplo_basico():
    prestamos = [{"socio": " Ana Pérez ", "libro": "Rayuela", "fecha_limite": "2024-05-10", "devuelto": "no"}]
    assert calcular_multas(prestamos, "2024-05-15") == {"Ana Pérez": 2500}


def test_02_calcular_multas__acumula_prestamos_del_mismo_socio():
    prestamos = [
        {"socio": "Ana Pérez", "libro": "Rayuela", "fecha_limite": "2024-05-10", "devuelto": "no"},
        {"socio": " Ana Pérez ", "libro": "Ficciones", "fecha_limite": "2024-05-13", "devuelto": "no"},
    ]
    assert calcular_multas(prestamos, "2024-05-15") == {"Ana Pérez": 3500}


def test_03_calcular_multas__devueltos_no_pagan():
    prestamos = [
        {"socio": "Ana Pérez", "libro": "Rayuela", "fecha_limite": "2024-05-01", "devuelto": "si"},
        {"socio": "Luis Soto", "libro": "Martín Rivas", "fecha_limite": "2024-05-14", "devuelto": "no"},
    ]
    assert calcular_multas(prestamos, "2024-05-15") == {"Luis Soto": 500}


def test_04_calcular_multas__vence_hoy_no_tiene_multa():
    prestamos = [
        {"socio": "Ana Pérez", "libro": "Rayuela", "fecha_limite": "2024-05-15", "devuelto": "no"},
        {"socio": "Luis Soto", "libro": "Martín Rivas", "fecha_limite": "2024-05-13", "devuelto": "no"},
    ]
    assert calcular_multas(prestamos, "2024-05-15") == {"Luis Soto": 1000}


def test_05_calcular_multas__vence_en_el_futuro_no_suma_al_socio():
    prestamos = [
        {"socio": "Ana Pérez", "libro": "Rayuela", "fecha_limite": "2024-05-20", "devuelto": "no"},
        {"socio": "Ana Pérez", "libro": "Ficciones", "fecha_limite": "2024-05-11", "devuelto": "no"},
    ]
    assert calcular_multas(prestamos, "2024-05-15") == {"Ana Pérez": 2000}


def test_06_calcular_multas__atraso_que_cruza_de_mes():
    prestamos = [{"socio": "Marta Rojas", "libro": "Subterra", "fecha_limite": "2024-02-27", "devuelto": "no"}]
    assert calcular_multas(prestamos, "2024-03-02") == {"Marta Rojas": 2000}


def test_07_calcular_multas__varios_socios():
    prestamos = [
        {"socio": "Ana Pérez", "libro": "Rayuela", "fecha_limite": "2024-05-10", "devuelto": "no"},
        {"socio": "Luis Soto ", "libro": "Martín Rivas", "fecha_limite": "2024-05-12", "devuelto": "no"},
        {"socio": "Marta Rojas", "libro": "Subterra", "fecha_limite": "2024-05-01", "devuelto": "si"},
    ]
    assert calcular_multas(prestamos, "2024-05-15") == {"Ana Pérez": 2500, "Luis Soto": 1500}


def test_08_socio_con_mayor_multa__elige_por_monto():
    multas = {"Ana Pérez": 1500, "Luis Soto": 4000, "Marta Rojas": 500}
    assert socio_con_mayor_multa(multas) == "Luis Soto"


def test_09_socio_con_mayor_multa__empate_se_resuelve_alfabetico():
    multas = {"Luis Soto": 3000, "Ana Pérez": 3000, "Bruno Díaz": 1000}
    assert socio_con_mayor_multa(multas) == "Ana Pérez"


def test_10_socio_con_mayor_multa__dict_vacio_y_dos_socios():
    assert socio_con_mayor_multa({}) is None
    assert socio_con_mayor_multa({"Bruno Díaz": 500, "Ana Pérez": 2000}) == "Ana Pérez"
