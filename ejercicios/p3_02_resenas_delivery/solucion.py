import csv
import json
import os

SIGNOS = [",", ".", "!", "?"]


def cargar_palabras(ruta_csv):
    lexico = {}
    with open(ruta_csv, mode="r", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            termino = fila["termino"].strip()
            lexico[termino] = {"tipo": fila["tipo"].strip(), "peso": int(fila["peso"])}
    return lexico


def leer_pedidos(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["data"]


def es_frecuente(pedido):
    return pedido["cliente"]["pedidos_previos"] >= 5


def es_rapida(pedido):
    return pedido["entrega"]["estado"] == "entregado" and pedido["entrega"]["minutos"] <= 30


def resumen_pedido(pedido):
    return {"id": pedido["id"], "restaurante": pedido["restaurante"], "cliente": pedido["cliente"]["nombre"]}


def clientes_frecuentes(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)
    return [resumen_pedido(p) for p in leer_pedidos(path) if es_frecuente(p)]


def entregas_rapidas(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)
    return [resumen_pedido(p) for p in leer_pedidos(path) if es_rapida(p)]


def detalle_entregas(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)
    resultado = []
    for p in leer_pedidos(path):
        if es_frecuente(p) and es_rapida(p):
            resultado.append({
                "id": p["id"],
                "cliente": p["cliente"]["nombre"],
                "restaurante": p["restaurante"],
                "detalle": {"minutos": p["entrega"]["minutos"], "monto": p["monto"]},
            })
    return resultado


def distribucion_por_hora(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)
    distribucion = {}
    for p in leer_pedidos(path):
        hora = str(int(p["creado_en"][11:13]))
        distribucion[hora] = distribucion.get(hora, 0) + 1
    return {"distribucion": distribucion}


def palabras_de(texto):
    texto = texto.lower()
    for signo in SIGNOS:
        texto = texto.replace(signo, "")
    return texto.split()


def pedidos_con_resena(json_path):
    return [p for p in leer_pedidos(json_path) if p["resena"] is not None]


def puntaje(texto, lexico):
    total = 0
    for palabra in palabras_de(texto):
        if palabra not in lexico:
            continue
        if lexico[palabra]["tipo"] == "positivo":
            total += lexico[palabra]["peso"]
        elif lexico[palabra]["tipo"] == "negativo":
            total -= lexico[palabra]["peso"]
    return total


def sentimiento(valor):
    if valor > 0:
        return "positivo"
    if valor < 0:
        return "negativo"
    return "neutro"


def clasificar_resenas(json_name, csv_name):
    base = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base, json_name)
    csv_path = os.path.join(base, csv_name)
    lexico = cargar_palabras(csv_path)
    pedidos = {}
    resumen = {"total_positivas": 0, "total_negativas": 0, "total_neutras": 0}
    claves_resumen = {"positivo": "total_positivas", "negativo": "total_negativas", "neutro": "total_neutras"}
    for p in pedidos_con_resena(json_path):
        valor = puntaje(p["resena"]["texto"], lexico)
        etiqueta = sentimiento(valor)
        pedidos[str(p["id"])] = {"sentimiento": etiqueta, "puntaje": valor}
        resumen[claves_resumen[etiqueta]] += 1
    return {"pedidos": pedidos, "resumen": resumen}


def palabras_frecuentes(json_name, csv_name):
    base = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base, json_name)
    csv_path = os.path.join(base, csv_name)
    lexico = cargar_palabras(csv_path)
    frecuencia = {}
    for p in pedidos_con_resena(json_path):
        for palabra in palabras_de(p["resena"]["texto"]):
            if palabra in lexico:
                frecuencia[palabra] = frecuencia.get(palabra, 0) + 1
    ordenado = sorted(frecuencia.items(), key=lambda par: (-par[1], par[0]))
    return [{"palabra": palabra, "frecuencia": total} for palabra, total in ordenado]
