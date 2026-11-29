import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
EJERCICIOS = RAIZ / "ejercicios"
TIMEOUT_SEGUNDOS = 30

PISTAS_DE_ERROR = [
    (r"IndentationError|TabError|unindent does not match",
     "IndentationError: todas las líneas de un bloque deben tener los mismos espacios (el docstring cuenta). Copia la indentación de la línea vecina; no mezcles 3 y 4 espacios."),
    (r"SyntaxError",
     "SyntaxError: un error de sintaxis anula TODOS los tests. Busca una línea a medias, un paréntesis sin cerrar o {\"clave\", valor} con coma en vez de dos puntos."),
    (r"unhashable type: '(dict|list)'",
     "unhashable type: probablemente pusiste llaves extra alrededor de algo que ya es dict o lista: {\"x\": {conteo}} crea un set. Debe ser {\"x\": conteo}."),
    (r"'(method|builtin_function_or_method)' object is not (iterable|subscriptable)",
     "Te faltan paréntesis al llamar un método: .items, .values, .lower, .split, .iterrows sin () devuelven el método, no el resultado."),
    (r"'(method|builtin_function_or_method)' object has no attribute",
     "Llamaste un método sobre otro método sin paréntesis: revisa que cada .lower(), .strip(), .items() tenga sus ()."),
    (r"'dict' object has no attribute",
     "AttributeError en un dict: a los dicts se entra con corchetes y clave string, nunca con punto. pub[\"author\"][\"username\"], no pub.author.username."),
    (r"'NoneType' object|assert None ==|AssertionError: assert None\b",
     "Algo vale None: ¿hiciste return lista.sort() o x = lista.append(...)? sort(), append() y reverse() modifican en el lugar y devuelven None. Usa sorted(lista) o ordena y después return lista."),
    (r"KeyError",
     "KeyError: pediste una clave que no existe. ¿Creaste la entrada antes de acumular (if clave not in d)? ¿La clave tiene otro nivel de anidación, mayúsculas o espacios? Usa d.get(clave, 0) si puede faltar."),
    (r"list index out of range|IndexError",
     "IndexError: un índice se pasa del largo. Sospecha de range(len(x) + 1), de <= en vez de < en un borde, o de usar len(matriz) donde va len(matriz[0])."),
    (r"too many values to unpack|not enough values to unpack",
     "Error al desempaquetar: for k, v in d necesita .items(). Sin .items() el for entrega solo las claves."),
    (r"NameError",
     "NameError: usaste un nombre que no existe. ¿Faltan comillas en una clave (d[nombre] en vez de d[\"nombre\"])? ¿Tapaste un módulo, como una variable llamada json?"),
    (r"can only concatenate str|unsupported operand type\(s\) for [+\-/*]: '(int|float)' and 'str'|'str' and 'int'|not supported between instances of 'str' and 'int'|not supported between instances of 'int' and 'str'",
     "Mezclaste str con números: todo lo que viene de un CSV (y de split o slicing) es string. Convierte con int() o float() antes de sumar o comparar."),
    (r"invalid literal for int\(\)",
     "int() recibió un texto que no es un entero: revisa espacios, decimales (\"5.5\" necesita float) o si estás convirtiendo la columna equivocada. Ojo: int(x, 0) usa el 0 como base, no como default."),
    (r"ModuleNotFoundError|ImportError",
     "Error al importar: si el módulo no se importa, fallan todos los tests. Revisa los import y que no ejecutes código suelto que se caiga fuera de las funciones."),
    (r"ZeroDivisionError",
     "División por cero: filtra antes los casos con total 0 (por ejemplo, población o metros en 0)."),
]


def pistas_para(texto):
    encontradas = []
    for patron, pista in PISTAS_DE_ERROR:
        if re.search(patron, texto) and pista not in encontradas:
            encontradas.append(pista)
    return encontradas


def cargar_meta(ejercicio_id):
    with open(EJERCICIOS / ejercicio_id / "meta.json", encoding="utf-8") as f:
        return json.load(f)


def aplicar_bugs(codigo, bugs):
    for bug in bugs:
        apariciones = codigo.count(bug["buscar"])
        if apariciones != 1:
            raise ValueError(f"El bug {bug['buscar']!r} aparece {apariciones} veces en la solución")
        codigo = codigo.replace(bug["buscar"], bug["reemplazar"])
    return codigo


def codigo_inicial(ejercicio_id):
    carpeta = EJERCICIOS / ejercicio_id
    meta = cargar_meta(ejercicio_id)
    if meta["parte"] == 2:
        solucion = (carpeta / "solucion.py").read_text(encoding="utf-8")
        bugs = json.loads((carpeta / "bugs.json").read_text(encoding="utf-8"))
        return aplicar_bugs(solucion, bugs)
    return (carpeta / "inicial.py").read_text(encoding="utf-8")


def funcion_del_test(nombre_test, funciones):
    sin_prefijo = re.sub(r"^test_\d+_", "", nombre_test)
    for funcion in sorted(funciones, key=len, reverse=True):
        if sin_prefijo.startswith(funcion):
            return funcion
    return "otros"


def _texto(nodo):
    if nodo is None:
        return ""
    return (nodo.text or "").strip() or (nodo.get("message") or "")


def _limpiar_salida(texto):
    lineas = [l for l in (texto or "").splitlines() if not re.match(r"^-+ Captured (Log|Out|Err) -+$", l.strip())]
    return "\n".join(lineas).strip()


def _parsear_junit(ruta_xml):
    if not ruta_xml.exists():
        return []
    raiz = ET.parse(ruta_xml).getroot()
    tests = []
    for caso in raiz.iter("testcase"):
        nombre = caso.get("name", "")
        fallo = caso.find("failure")
        error = caso.find("error")
        saltado = caso.find("skipped")
        salida = caso.find("system-out")
        if fallo is not None:
            estado, detalle_nodo = "failed", fallo
        elif error is not None:
            estado, detalle_nodo = "error", error
        elif saltado is not None:
            estado, detalle_nodo = "skipped", saltado
        else:
            estado, detalle_nodo = "passed", None
        detalle = _texto(detalle_nodo).strip()
        tipo_error = ""
        linea = None
        if detalle_nodo is not None:
            m = re.search(r"^E\s+(\w+(?:Error|Exception|Exit))", detalle, re.M)
            if m:
                tipo_error = m.group(1)
            else:
                m = re.match(r"(\w+(?:Error|Exception))", detalle_nodo.get("message") or "")
                tipo_error = m.group(1) if m else ("AssertionError" if estado == "failed" else "")
            lineas = re.findall(r"main_student\.py:(\d+)", detalle)
            if lineas:
                linea = int(lineas[-1])
        tests.append({
            "nombre": nombre,
            "estado": estado,
            "tipo_error": tipo_error,
            "linea": linea,
            "mensaje": (detalle_nodo.get("message") if detalle_nodo is not None else "") or "",
            "detalle": detalle,
            "salida": _limpiar_salida(salida.text if salida is not None else ""),
            "segundos": float(caso.get("time", "0") or 0),
        })
    return tests


def _leer_detalles(ruta):
    if not ruta.exists():
        return {}
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def ejecutar(ejercicio_id, codigo, archivo_tests=None):
    meta = cargar_meta(ejercicio_id)
    carpeta = EJERCICIOS / ejercicio_id
    total = meta["total_tests"]
    with tempfile.TemporaryDirectory(prefix="examen_") as tmp:
        tmp_path = Path(tmp)
        (tmp_path / meta["archivo_alumno"]).write_text(codigo, encoding="utf-8")
        datos = carpeta / "datos"
        if datos.exists():
            for archivo in datos.iterdir():
                shutil.copy(archivo, tmp_path / archivo.name)
        shutil.copy(archivo_tests or (carpeta / "test_main.py"), tmp_path / "test_main.py")
        shutil.copy(RAIZ / "detalle_tests.py", tmp_path / "conftest.py")
        comando = [
            sys.executable, "-m", "pytest", "test_main.py", "-vv", "-rA", "--tb=short",
            "-p", "no:cacheprovider", "--color=no",
            "--junitxml=resultado.xml", "-o", "junit_logging=all", "-o", "junit_family=xunit1",
        ]
        try:
            proceso = subprocess.run(
                comando, cwd=tmp, capture_output=True, text=True, timeout=TIMEOUT_SEGUNDOS,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"},
            )
            log = proceso.stdout + ("\n" + proceso.stderr if proceso.stderr.strip() else "")
            tiempo_agotado = False
        except subprocess.TimeoutExpired as e:
            salida = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            log = salida + f"\n\n*** TIEMPO AGOTADO: la ejecución superó {TIMEOUT_SEGUNDOS} segundos. ¿Hay un while que nunca termina? ***"
            tiempo_agotado = True
        tests = [] if tiempo_agotado else _parsear_junit(tmp_path / "resultado.xml")
        detalles = _leer_detalles(tmp_path / "detalles.json")
        for t in tests:
            t.update(detalles.get(t["nombre"], {}))
        for ruta_tmp in sorted({tmp, str(tmp_path.resolve())}, key=len, reverse=True):
            log = log.replace(ruta_tmp + "/", "")
            for t in tests:
                t["detalle"] = t["detalle"].replace(ruta_tmp + "/", "")

    tests_reales = [t for t in tests if t["nombre"].startswith("test_")]
    error_importacion = len(tests_reales) < total
    if error_importacion:
        tests_reales = []
    aprobados = sum(1 for t in tests_reales if t["estado"] == "passed")
    nota = round(1.0 + aprobados / total * 6.0, 1)

    resumen = {}
    for funcion in meta["funciones"]:
        resumen[funcion] = {"aprobados": 0, "total": 0}
    for t in tests_reales:
        t["funcion"] = funcion_del_test(t["nombre"], meta["funciones"])
        grupo = resumen.setdefault(t["funcion"], {"aprobados": 0, "total": 0})
        grupo["total"] += 1
        if t["estado"] == "passed":
            grupo["aprobados"] += 1

    texto_errores = log + "\n".join(t["detalle"] for t in tests_reales)
    for t in tests_reales:
        t["pistas"] = pistas_para(t["detalle"]) if t["estado"] != "passed" else []

    linea_importacion = None
    if error_importacion:
        lineas = re.findall(r'main_student\.py", line (\d+)', log) or re.findall(r"main_student\.py:(\d+)", log)
        if lineas:
            linea_importacion = int(lineas[-1])

    return {
        "linea_importacion": linea_importacion,
        "aprobados": aprobados,
        "total": total,
        "nota": nota,
        "error_importacion": error_importacion,
        "tiempo_agotado": tiempo_agotado,
        "tests": tests_reales,
        "resumen_funciones": resumen,
        "pistas_generales": pistas_para(texto_errores) if aprobados < total else [],
        "log": log,
        "python": sys.version.split()[0],
    }
