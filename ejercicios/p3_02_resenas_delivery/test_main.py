import json

from main_student import (
    clasificar_resenas,
    clientes_frecuentes,
    detalle_entregas,
    distribucion_por_hora,
    entregas_rapidas,
    palabras_frecuentes,
)

JSON = "pedidos.json"
CSV = "palabras.csv"


def pedido(id_pedido, previos=0, minutos=20, estado="entregado", creado_en="2024-10-05T13:00:00Z", texto=None):
    return {
        "id": id_pedido,
        "cliente": {"nombre": f"Cliente {id_pedido}", "pedidos_previos": previos},
        "restaurante": "Local X",
        "creado_en": creado_en,
        "entrega": {"minutos": minutos, "estado": estado},
        "monto": 1000 * id_pedido,
        "resena": None if texto is None else {"texto": texto, "estrellas": 3},
    }


def escribir_json(tmp_path, pedidos):
    ruta = tmp_path / "pedidos_prueba.json"
    ruta.write_text(json.dumps({"data": pedidos, "meta": {"total": len(pedidos)}}, ensure_ascii=False), encoding="utf-8")
    return str(ruta)


def escribir_lexico(tmp_path):
    ruta = tmp_path / "palabras_prueba.csv"
    ruta.write_text("termino,tipo,peso\nrico,positivo,2\nexcelente,positivo,3\nmalo,negativo,2\nnormal,neutro,5\n", encoding="utf-8")
    return str(ruta)


def fixture_filtros(tmp_path):
    return escribir_json(tmp_path, [
        pedido(1, previos=5, minutos=30),
        pedido(2, previos=4, minutos=10),
        pedido(3, previos=8, minutos=31),
        pedido(4, previos=6, minutos=10, estado="cancelado"),
    ])


def fixture_resenas(tmp_path):
    ruta_json = escribir_json(tmp_path, [
        pedido(1, texto="MALO malo, pero RICO!"),
        pedido(2),
        pedido(3, texto="Ricos y excelentes, normal."),
        pedido(4, texto="Excelente? excelente."),
    ])
    return ruta_json, escribir_lexico(tmp_path)


def test_01_clientes_frecuentes__archivo():
    resultado = clientes_frecuentes(JSON)
    assert [p["id"] for p in resultado] == [501, 503, 505, 506, 507, 509, 511, 513, 514, 515, 517, 518]
    assert resultado[0] == {"id": 501, "restaurante": "Sushi Kento", "cliente": "Ana Rojas"}


def test_02_clientes_frecuentes__borde_cinco(tmp_path):
    assert [p["id"] for p in clientes_frecuentes(fixture_filtros(tmp_path))] == [1, 3, 4]


def test_03_entregas_rapidas__archivo():
    resultado = entregas_rapidas(JSON)
    assert [p["id"] for p in resultado] == [501, 503, 504, 507, 509, 510, 512, 513, 515, 516, 518]
    assert resultado[2] == {"id": 504, "restaurante": "Sushi Kento", "cliente": "Diego Pérez"}


def test_04_entregas_rapidas__borde_y_cancelado(tmp_path):
    assert [p["id"] for p in entregas_rapidas(fixture_filtros(tmp_path))] == [1, 2]


def test_05_detalle_entregas__archivo():
    assert detalle_entregas(JSON) == [
        {"id": 501, "cliente": "Ana Rojas", "restaurante": "Sushi Kento", "detalle": {"minutos": 25, "monto": 18900}},
        {"id": 503, "cliente": "Camila Díaz", "restaurante": "Burger Barrio", "detalle": {"minutos": 30, "monto": 9900}},
        {"id": 507, "cliente": "Gabriela Lagos", "restaurante": "Burger Barrio", "detalle": {"minutos": 18, "monto": 11200}},
        {"id": 509, "cliente": "Isidora Reyes", "restaurante": "Sushi Kento", "detalle": {"minutos": 28, "monto": 25400}},
        {"id": 513, "cliente": "María Torres", "restaurante": "Pizzería Napoli", "detalle": {"minutos": 30, "monto": 16800}},
        {"id": 515, "cliente": "Olivia Paredes", "restaurante": "Burger Barrio", "detalle": {"minutos": 12, "monto": 8900}},
        {"id": 518, "cliente": "Sebastián Mora", "restaurante": "Pizzería Napoli", "detalle": {"minutos": 27, "monto": 14200}},
    ]


def test_06_detalle_entregas__ambas_condiciones(tmp_path):
    assert detalle_entregas(fixture_filtros(tmp_path)) == [
        {"id": 1, "cliente": "Cliente 1", "restaurante": "Local X", "detalle": {"minutos": 30, "monto": 1000}},
    ]


def test_07_distribucion_por_hora__archivo():
    assert distribucion_por_hora(JSON) == {
        "distribucion": {"13": 6, "20": 5, "21": 2, "0": 1, "9": 2, "12": 1, "19": 1},
    }


def test_08_distribucion_por_hora__claves_sin_cero(tmp_path):
    ruta = escribir_json(tmp_path, [
        pedido(1, creado_en="2024-10-05T09:05:00Z"),
        pedido(2, creado_en="2024-10-05T00:30:00Z"),
        pedido(3, creado_en="2024-10-06T09:59:00Z"),
        pedido(4, creado_en="2024-10-06T23:00:00Z"),
    ])
    assert distribucion_por_hora(ruta) == {"distribucion": {"9": 2, "0": 1, "23": 1}}


def test_09_clasificar_resenas__fixture(tmp_path):
    ruta_json, ruta_csv = fixture_resenas(tmp_path)
    assert clasificar_resenas(ruta_json, ruta_csv) == {
        "pedidos": {
            "1": {"sentimiento": "negativo", "puntaje": -2},
            "3": {"sentimiento": "neutro", "puntaje": 0},
            "4": {"sentimiento": "positivo", "puntaje": 6},
        },
        "resumen": {"total_positivas": 1, "total_negativas": 1, "total_neutras": 1},
    }


def test_10_clasificar_resenas__claves_string_y_sin_resena():
    pedidos = clasificar_resenas(JSON, CSV)["pedidos"]
    assert len(pedidos) == 13
    assert "501" in pedidos and 501 not in pedidos
    assert "503" not in pedidos and "517" not in pedidos


def test_11_clasificar_resenas__palabra_completa():
    pedidos = clasificar_resenas(JSON, CSV)["pedidos"]
    assert pedidos["504"] == {"sentimiento": "positivo", "puntaje": 1}
    assert pedidos["509"] == {"sentimiento": "positivo", "puntaje": 6}
    assert pedidos["508"] == {"sentimiento": "negativo", "puntaje": -1}


def test_12_clasificar_resenas__mayusculas_puntuacion_y_neutro():
    pedidos = clasificar_resenas(JSON, CSV)["pedidos"]
    assert pedidos["501"] == {"sentimiento": "positivo", "puntaje": 7}
    assert pedidos["511"] == {"sentimiento": "negativo", "puntaje": -7}
    assert pedidos["506"] == {"sentimiento": "neutro", "puntaje": 0}
    assert pedidos["518"] == {"sentimiento": "neutro", "puntaje": 0}


def test_13_clasificar_resenas__resumen_archivo():
    assert clasificar_resenas(JSON, CSV)["resumen"] == {"total_positivas": 7, "total_negativas": 4, "total_neutras": 2}


def test_14_palabras_frecuentes__archivo():
    assert palabras_frecuentes(JSON, CSV) == [
        {"palabra": "rico", "frecuencia": 5},
        {"palabra": "tarde", "frecuencia": 4},
        {"palabra": "excelente", "frecuencia": 3},
        {"palabra": "frío", "frecuencia": 3},
        {"palabra": "rápido", "frecuencia": 3},
        {"palabra": "amable", "frecuencia": 2},
        {"palabra": "caliente", "frecuencia": 2},
        {"palabra": "malo", "frecuencia": 2},
        {"palabra": "normal", "frecuencia": 2},
        {"palabra": "pésimo", "frecuencia": 2},
        {"palabra": "lento", "frecuencia": 1},
    ]


def test_15_palabras_frecuentes__empates_fixture(tmp_path):
    ruta_json, ruta_csv = fixture_resenas(tmp_path)
    assert palabras_frecuentes(ruta_json, ruta_csv) == [
        {"palabra": "excelente", "frecuencia": 2},
        {"palabra": "malo", "frecuencia": 2},
        {"palabra": "normal", "frecuencia": 1},
        {"palabra": "rico", "frecuencia": 1},
    ]
