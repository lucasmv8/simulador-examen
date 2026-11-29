from main_student import resumen_curso


def test_01_resumen_curso__ejemplo_1():
    notas = [
        {"alumno": " Sofía Rojas", "nota": "5.5"},
        {"alumno": "Sofía Rojas  ", "nota": "6.5"},
        {"alumno": "Diego Soto", "nota": "3.5"},
    ]
    assert resumen_curso(notas) == {
        "alumnos": {
            "Sofía Rojas": {"promedio": 6.0, "estado": "aprobado"},
            "Diego Soto": {"promedio": 3.5, "estado": "reprobado"},
        },
        "resumen": {"aprobados": 1, "reprobados": 1, "pct_aprobacion": 50.0},
    }


def test_02_resumen_curso__una_sola_nota():
    notas = [{"alumno": "Ana Pérez", "nota": "5.5"}]
    assert resumen_curso(notas) == {
        "alumnos": {"Ana Pérez": {"promedio": 5.5, "estado": "aprobado"}},
        "resumen": {"aprobados": 1, "reprobados": 0, "pct_aprobacion": 100.0},
    }


def test_03_resumen_curso__promedio_con_decimal():
    notas = [{"alumno": "Sofía Rojas", "nota": "5.0"}, {"alumno": "Sofía Rojas", "nota": "6.0"}]
    assert resumen_curso(notas)["alumnos"] == {"Sofía Rojas": {"promedio": 5.5, "estado": "aprobado"}}


def test_04_resumen_curso__agrupa_nombres_con_espacios():
    notas = [
        {"alumno": "  Ignacio Fuentes", "nota": "6.0"},
        {"alumno": "Ignacio Fuentes ", "nota": "7.0"},
        {"alumno": "Ignacio Fuentes", "nota": "6.0"},
    ]
    assert resumen_curso(notas)["alumnos"] == {"Ignacio Fuentes": {"promedio": 6.3, "estado": "aprobado"}}


def test_05_resumen_curso__promedio_exacto_4_aprueba():
    notas = [{"alumno": "Tomás Lagos", "nota": "3.5"}, {"alumno": "Tomás Lagos", "nota": "4.5"}]
    assert resumen_curso(notas) == {
        "alumnos": {"Tomás Lagos": {"promedio": 4.0, "estado": "aprobado"}},
        "resumen": {"aprobados": 1, "reprobados": 0, "pct_aprobacion": 100.0},
    }


def test_06_resumen_curso__reprobado_con_decimal():
    notas = [{"alumno": "Matías Vera", "nota": "3.0"}, {"alumno": "Matías Vera", "nota": "4.0"}]
    assert resumen_curso(notas)["alumnos"] == {"Matías Vera": {"promedio": 3.5, "estado": "reprobado"}}


def test_07_resumen_curso__redondea_a_un_decimal():
    notas = [
        {"alumno": "Laura Díaz", "nota": "5.0"},
        {"alumno": "Laura Díaz", "nota": "6.0"},
        {"alumno": "Laura Díaz", "nota": "6.0"},
    ]
    assert resumen_curso(notas)["alumnos"] == {"Laura Díaz": {"promedio": 5.7, "estado": "aprobado"}}


def test_08_resumen_curso__porcentaje_por_alumnos_no_por_filas():
    notas = [
        {"alumno": "Ana", "nota": "6.0"},
        {"alumno": "Beto", "nota": "2.0"},
        {"alumno": "Carla", "nota": "4.0"},
        {"alumno": "Ana", "nota": "5.0"},
        {"alumno": "Carla", "nota": "5.0"},
        {"alumno": "Beto", "nota": "3.0"},
        {"alumno": "Carla", "nota": "6.0"},
    ]
    assert resumen_curso(notas) == {
        "alumnos": {
            "Ana": {"promedio": 5.5, "estado": "aprobado"},
            "Beto": {"promedio": 2.5, "estado": "reprobado"},
            "Carla": {"promedio": 5.0, "estado": "aprobado"},
        },
        "resumen": {"aprobados": 2, "reprobados": 1, "pct_aprobacion": 66.67},
    }


def test_09_resumen_curso__lista_vacia_y_un_alumno_con_4():
    assert resumen_curso([]) == {"alumnos": {}, "resumen": {"aprobados": 0, "reprobados": 0, "pct_aprobacion": 0.0}}
    assert resumen_curso([{"alumno": "Ana Pérez", "nota": "4.0"}])["resumen"] == {
        "aprobados": 1, "reprobados": 0, "pct_aprobacion": 100.0,
    }


def test_10_resumen_curso__nota_4_justa_en_el_resumen():
    notas = [{"alumno": "Diego Soto", "nota": "4.0"}, {"alumno": "Elisa Mora", "nota": "3.9"}]
    assert resumen_curso(notas)["resumen"] == {"aprobados": 1, "reprobados": 1, "pct_aprobacion": 50.0}
