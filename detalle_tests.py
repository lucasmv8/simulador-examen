import ast
import copy
import inspect
import json
import sys
import textwrap

import pytest

ARCHIVO_SALIDA = "detalles.json"
LIMITE_ELEMENTOS = 400

_detalles = {}
_test_actual = {"nombre": None}


def codificar(valor, presupuesto=None):
    if presupuesto is None:
        presupuesto = [LIMITE_ELEMENTOS]
    presupuesto[0] -= 1
    if presupuesto[0] < 0:
        return {"t": "corte"}
    if valor is None:
        return {"t": "none"}
    if isinstance(valor, bool):
        return {"t": "bool", "v": valor}
    if isinstance(valor, int):
        return {"t": "int", "v": valor}
    if isinstance(valor, float):
        return {"t": "float", "v": repr(valor)}
    if isinstance(valor, str):
        return {"t": "str", "v": valor}
    if isinstance(valor, (list, tuple)):
        return {"t": type(valor).__name__, "v": [codificar(x, presupuesto) for x in valor]}
    if isinstance(valor, dict):
        return {"t": "dict", "v": [[codificar(k, presupuesto), codificar(v, presupuesto)] for k, v in valor.items()]}
    if isinstance(valor, (set, frozenset)):
        return {"t": "set", "v": [codificar(x, presupuesto) for x in sorted(valor, key=repr)]}
    return {"t": "repr", "v": repr(valor)[:300], "tipo": type(valor).__name__}


def _variables_visibles(f_locals):
    visibles = {}
    for nombre, valor in f_locals.items():
        if nombre.startswith(("@", "_")) or inspect.ismodule(valor) or callable(valor):
            continue
        try:
            visibles[nombre] = copy.deepcopy(valor)
        except Exception:
            visibles[nombre] = valor
    return visibles


def _sentencia_en_linea(funcion, linea):
    try:
        lineas, inicio = inspect.getsourcelines(funcion)
        fuente = textwrap.dedent("".join(lineas))
        arbol = ast.parse(fuente)
    except (OSError, SyntaxError):
        return None
    relativa = linea - inicio + 1
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.stmt) and not isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if nodo.lineno <= relativa <= (nodo.end_lineno or nodo.lineno):
                if isinstance(nodo, ast.Assert) and isinstance(nodo.test, ast.Compare):
                    return ast.get_source_segment(fuente, nodo.test.left)
                return ast.get_source_segment(fuente, nodo)
    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    funcion = getattr(item, "obj", None)
    codigo = getattr(funcion, "__code__", None)
    estado = {"variables": {}, "linea": None}
    _test_actual["nombre"] = item.name

    def trazar(frame, evento, argumento):
        if frame.f_code is not codigo:
            return None

        def trazar_linea(frame, evento, argumento):
            if evento == "line":
                estado["variables"] = _variables_visibles(frame.f_locals)
                estado["linea"] = frame.f_lineno
            return trazar_linea

        return trazar_linea

    anterior = sys.gettrace()
    if codigo is not None:
        sys.settrace(trazar)
    try:
        resultado = yield
    finally:
        sys.settrace(anterior)
        _test_actual["nombre"] = None
    if resultado.excinfo is None:
        return
    entrada = _detalles.setdefault(item.name, {})
    entrada["variables"] = {k: codificar(v) for k, v in estado["variables"].items()}
    if estado["linea"] is not None:
        entrada["llamada"] = _sentencia_en_linea(funcion, estado["linea"])


def pytest_assertrepr_compare(config, op, left, right):
    nombre = _test_actual["nombre"]
    if nombre is None:
        return None
    _detalles.setdefault(nombre, {})["comparacion"] = {
        "op": op,
        "obtenido": codificar(left),
        "esperado": codificar(right),
    }
    return None


def pytest_sessionfinish(session, exitstatus):
    try:
        with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as archivo:
            json.dump(_detalles, archivo, ensure_ascii=False)
    except OSError:
        pass
