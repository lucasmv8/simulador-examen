import json
import os
import threading
import webbrowser
from datetime import datetime

from flask import Flask, abort, jsonify, request, send_from_directory

from runner import EJERCICIOS, RAIZ, cargar_meta, codigo_inicial, ejecutar

PUERTO = int(os.environ.get("PUERTO", "5050"))
ARCHIVO_PROGRESO = RAIZ / "progreso.json"
DURACION_EXAMEN = 60 * 60
CANDADO = threading.Lock()

app = Flask(__name__, static_folder=str(RAIZ / "static"), static_url_path="/static")


def leer_progreso():
    if not ARCHIVO_PROGRESO.exists():
        return {}
    try:
        return json.loads(ARCHIVO_PROGRESO.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def guardar_progreso(progreso):
    temporal = ARCHIVO_PROGRESO.with_suffix(".tmp")
    temporal.write_text(json.dumps(progreso, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporal, ARCHIVO_PROGRESO)


def actualizar_progreso(ejercicio_id, cambios):
    with CANDADO:
        progreso = leer_progreso()
        entrada = progreso.setdefault(ejercicio_id, {"estado": "no_empezado", "pistas_vistas": 0})
        entrada.update(cambios)
        entrada["actualizado"] = datetime.now().isoformat(timespec="seconds")
        guardar_progreso(progreso)
        return entrada


def ids_ejercicios():
    return sorted(c.name for c in EJERCICIOS.iterdir() if (c / "meta.json").exists())


def validar_id(ejercicio_id):
    if ejercicio_id not in ids_ejercicios():
        abort(404)


def meta_publica(meta):
    return {k: v for k, v in meta.items() if k != "pistas"}


def archivos_datos(ejercicio_id):
    carpeta = EJERCICIOS / ejercicio_id / "datos"
    if not carpeta.exists():
        return []
    return sorted(a.name for a in carpeta.iterdir() if a.is_file())


@app.get("/")
def inicio():
    return send_from_directory(RAIZ / "static", "index.html")


@app.get("/api/ejercicios")
def listar():
    progreso = leer_progreso()
    lista = []
    for ejercicio_id in ids_ejercicios():
        meta = meta_publica(cargar_meta(ejercicio_id))
        p = progreso.get(ejercicio_id, {})
        meta["estado"] = p.get("estado", "no_empezado")
        meta["mejor_nota"] = p.get("mejor_nota")
        meta["mejor_aprobados"] = p.get("mejor_aprobados")
        meta["ultima_entrega"] = (p.get("entregas") or [None])[-1]
        lista.append(meta)
    return jsonify(lista)


@app.get("/api/ejercicios/<ejercicio_id>")
def detalle(ejercicio_id):
    validar_id(ejercicio_id)
    meta = cargar_meta(ejercicio_id)
    p = leer_progreso().get(ejercicio_id, {})
    enunciado = (EJERCICIOS / ejercicio_id / "enunciado.md").read_text(encoding="utf-8")
    vistas = p.get("pistas_vistas", 0)
    return jsonify({
        "meta": meta_publica(meta),
        "enunciado": enunciado,
        "codigo": p.get("codigo") or codigo_inicial(ejercicio_id),
        "archivos_datos": archivos_datos(ejercicio_id),
        "estado": p.get("estado", "no_empezado"),
        "mejor_nota": p.get("mejor_nota"),
        "pistas_totales": len(meta["pistas"]),
        "pistas_vistas": meta["pistas"][:vistas],
        "vio_solucion": p.get("vio_solucion", False),
        "entregado": p.get("entregado", False),
        "ultima_entrega": (p.get("entregas") or [None])[-1],
    })


def rechazar_si_entregado(ejercicio_id):
    if leer_progreso().get(ejercicio_id, {}).get("entregado"):
        abort(409)


@app.get("/api/ejercicios/<ejercicio_id>/archivo/<nombre>")
def archivo(ejercicio_id, nombre):
    validar_id(ejercicio_id)
    if nombre not in archivos_datos(ejercicio_id):
        abort(404)
    texto = (EJERCICIOS / ejercicio_id / "datos" / nombre).read_text(encoding="utf-8-sig")
    return jsonify({"nombre": nombre, "contenido": texto})


@app.post("/api/ejercicios/<ejercicio_id>/codigo")
def guardar_codigo(ejercicio_id):
    validar_id(ejercicio_id)
    rechazar_si_entregado(ejercicio_id)
    codigo = request.get_json(force=True).get("codigo", "")
    p = leer_progreso().get(ejercicio_id, {})
    cambios = {"codigo": codigo}
    if p.get("estado", "no_empezado") == "no_empezado" and codigo != codigo_inicial(ejercicio_id):
        cambios["estado"] = "en_progreso"
    entrada = actualizar_progreso(ejercicio_id, cambios)
    return jsonify({"ok": True, "estado": entrada["estado"]})


@app.post("/api/ejercicios/<ejercicio_id>/correr")
def correr(ejercicio_id):
    validar_id(ejercicio_id)
    rechazar_si_entregado(ejercicio_id)
    codigo = request.get_json(force=True).get("codigo", "")
    resultado, entrada = correr_y_registrar(ejercicio_id, codigo)
    resultado["estado"] = entrada["estado"]
    resultado["mejor_nota"] = entrada.get("mejor_nota")
    return jsonify(resultado)


def correr_y_registrar(ejercicio_id, codigo, extra=None):
    resultado = ejecutar(ejercicio_id, codigo)
    p = leer_progreso().get(ejercicio_id, {})
    mejor = p.get("mejor_nota") or 0
    cambios = {"codigo": codigo, "ultima_nota": resultado["nota"]}
    if resultado["nota"] >= mejor:
        cambios["mejor_nota"] = resultado["nota"]
        cambios["mejor_aprobados"] = f"{resultado['aprobados']}/{resultado['total']}"
    if resultado["aprobados"] == resultado["total"]:
        cambios["estado"] = "resuelto"
    elif p.get("estado") != "resuelto":
        cambios["estado"] = "en_progreso"
    if extra:
        cambios.update(extra(p, resultado))
    return resultado, actualizar_progreso(ejercicio_id, cambios)


@app.post("/api/ejercicios/<ejercicio_id>/iniciar_examen")
def iniciar_examen(ejercicio_id):
    validar_id(ejercicio_id)
    inicial = codigo_inicial(ejercicio_id)
    actualizar_progreso(ejercicio_id, {"codigo": inicial, "entregado": False})
    return jsonify({"codigo": inicial})


@app.post("/api/ejercicios/<ejercicio_id>/entregar")
def entregar(ejercicio_id):
    validar_id(ejercicio_id)
    rechazar_si_entregado(ejercicio_id)
    cuerpo = request.get_json(force=True)
    guardado = leer_progreso().get(ejercicio_id, {}).get("codigo")
    codigo = cuerpo.get("codigo") or guardado or codigo_inicial(ejercicio_id)
    segundos = min(max(int(cuerpo.get("segundos", 0)), 0), DURACION_EXAMEN)

    def registrar_entrega(p, resultado):
        entrega = {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "nota": resultado["nota"],
            "aprobados": resultado["aprobados"],
            "total": resultado["total"],
            "segundos": segundos,
            "automatica": bool(cuerpo.get("automatica")),
        }
        return {"entregado": True, "entregas": [*p.get("entregas", []), entrega]}

    resultado, entrada = correr_y_registrar(ejercicio_id, codigo, registrar_entrega)
    resultado["estado"] = entrada["estado"]
    resultado["mejor_nota"] = entrada.get("mejor_nota")
    resultado["entrega"] = entrada["entregas"][-1]
    resultado["codigo"] = codigo
    return jsonify(resultado)


@app.post("/api/ejercicios/<ejercicio_id>/reabrir")
def reabrir(ejercicio_id):
    validar_id(ejercicio_id)
    actualizar_progreso(ejercicio_id, {"entregado": False})
    return jsonify({"ok": True})


@app.post("/api/ejercicios/<ejercicio_id>/pista")
def pista(ejercicio_id):
    validar_id(ejercicio_id)
    pistas = cargar_meta(ejercicio_id)["pistas"]
    vistas = leer_progreso().get(ejercicio_id, {}).get("pistas_vistas", 0)
    if vistas >= len(pistas):
        return jsonify({"pistas_vistas": pistas})
    actualizar_progreso(ejercicio_id, {"pistas_vistas": vistas + 1})
    return jsonify({"pistas_vistas": pistas[: vistas + 1]})


@app.post("/api/ejercicios/<ejercicio_id>/solucion")
def solucion(ejercicio_id):
    validar_id(ejercicio_id)
    if not request.get_json(force=True).get("confirmo"):
        abort(400)
    carpeta = EJERCICIOS / ejercicio_id
    bugs = []
    if (carpeta / "bugs.json").exists():
        bugs = [b["descripcion"] for b in json.loads((carpeta / "bugs.json").read_text(encoding="utf-8"))]
    actualizar_progreso(ejercicio_id, {"vio_solucion": True})
    return jsonify({"codigo": (carpeta / "solucion.py").read_text(encoding="utf-8"), "bugs": bugs})


@app.post("/api/ejercicios/<ejercicio_id>/reiniciar")
def reiniciar(ejercicio_id):
    validar_id(ejercicio_id)
    rechazar_si_entregado(ejercicio_id)
    inicial = codigo_inicial(ejercicio_id)
    actualizar_progreso(ejercicio_id, {"codigo": inicial})
    return jsonify({"codigo": inicial})


@app.get("/api/sintaxis")
def sintaxis():
    return jsonify({"contenido": (RAIZ / "sintaxis.md").read_text(encoding="utf-8")})


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PUERTO}"
    print(f"\n  Simulador listo en {url}  (Ctrl+C para detener)\n")
    if os.environ.get("SIN_NAVEGADOR") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=PUERTO, debug=False, threaded=True)
