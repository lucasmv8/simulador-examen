import json
import py_compile
import sys
import tempfile
from pathlib import Path

from runner import EJERCICIOS, RAIZ, aplicar_bugs, cargar_meta, codigo_inicial, ejecutar

PROHIBIDOS = ["var" + "Pcb", "var" + "Ocg", "var" + "FiltersCg", "__define-" + "pcb__", "__define-" + "ocg__"]
EXTENSIONES_REVISADAS = {".py", ".md", ".json", ".csv", ".html", ".js", ".css", ".txt", ".toml"}


def compila(codigo):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(codigo)
        ruta = f.name
    try:
        py_compile.compile(ruta, doraise=True)
        return True
    except py_compile.PyCompileError:
        return False
    finally:
        Path(ruta).unlink()


def verificar_parte2(ejercicio_id, meta):
    carpeta = EJERCICIOS / ejercicio_id
    solucion = (carpeta / "solucion.py").read_text(encoding="utf-8")
    bugs = json.loads((carpeta / "bugs.json").read_text(encoding="utf-8"))
    inicial = codigo_inicial(ejercicio_id)
    r_inicial = ejecutar(ejercicio_id, inicial)
    fila = {
        "compila": compila(inicial),
        "importa": not r_inicial["error_importacion"],
        "inicial": f"{r_inicial['aprobados']}/{r_inicial['total']}",
        "inicial_falla_varios": r_inicial["total"] - r_inicial["aprobados"] >= 2,
        "bugs": len(bugs),
        "bugs_detectados": 0,
        "bugs_sin_test": [],
    }
    for bug in bugs:
        r_bug = ejecutar(ejercicio_id, aplicar_bugs(solucion, [bug]))
        if r_bug["aprobados"] < r_bug["total"] and not r_bug["error_importacion"]:
            fila["bugs_detectados"] += 1
        else:
            fila["bugs_sin_test"].append(bug["buscar"])
    fila["ok_inicial"] = (
        fila["compila"] and fila["importa"] and fila["inicial_falla_varios"]
        and 2 <= len(bugs) <= 4 and not fila["bugs_sin_test"]
    )
    return fila


def verificar_parte3(ejercicio_id, meta):
    inicial = codigo_inicial(ejercicio_id)
    r_inicial = ejecutar(ejercicio_id, inicial)
    fila = {
        "compila": compila(inicial),
        "importa": not r_inicial["error_importacion"],
        "inicial": f"{r_inicial['aprobados']}/{r_inicial['total']}",
    }
    fila["ok_inicial"] = fila["compila"] and fila["importa"] and r_inicial["aprobados"] == 0 and 10 <= meta["total_tests"] <= 20
    return fila


def buscar_prohibidos():
    hallazgos = []
    for ruta in RAIZ.rglob("*"):
        if ".venv" in ruta.parts or not ruta.is_file() or ruta.suffix not in EXTENSIONES_REVISADAS:
            continue
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for palabra in PROHIBIDOS:
            if palabra in texto:
                hallazgos.append(f"{ruta.relative_to(RAIZ)}: {palabra}")
    return hallazgos


def main():
    filtro = sys.argv[1:]
    filas = []
    todo_ok = True
    for carpeta in sorted(EJERCICIOS.iterdir()):
        if not (carpeta / "meta.json").exists():
            continue
        if filtro and carpeta.name not in filtro:
            continue
        meta = cargar_meta(carpeta.name)
        solucion = (carpeta / "solucion.py").read_text(encoding="utf-8")
        r_sol = ejecutar(carpeta.name, solucion)
        detalle = verificar_parte2(carpeta.name, meta) if meta["parte"] == 2 else verificar_parte3(carpeta.name, meta)
        ok_sol = r_sol["aprobados"] == r_sol["total"] and not r_sol["error_importacion"]
        sin_tests = [f for f in meta["funciones"] if r_sol["resumen_funciones"].get(f, {}).get("total", 0) == 0]
        if sin_tests or "otros" in r_sol["resumen_funciones"]:
            print(f"\n[{carpeta.name}] funciones sin tests: {sin_tests}; tests sin función: {'otros' in r_sol['resumen_funciones']}")
            ok_sol = False
        if not ok_sol:
            fallidos = [t["nombre"] for t in r_sol["tests"] if t["estado"] != "passed"]
            print(f"\n[{carpeta.name}] la solución falla: {fallidos or 'error de importación'}")
            print(r_sol["log"][-3000:])
        if not detalle["ok_inicial"]:
            print(f"\n[{carpeta.name}] problema con el archivo inicial: {detalle}")
        todo_ok = todo_ok and ok_sol and detalle["ok_inicial"]
        filas.append((carpeta.name, meta, r_sol, detalle, ok_sol))

    print()
    print(f"Python usado por los tests: {sys.version.split()[0]}")
    print()
    print("| Ejercicio | Parte | Tests | Solución | Inicial | Compila/importa | Bugs detectados | OK |")
    print("|---|---|---|---|---|---|---|---|")
    for nombre, meta, r_sol, d, ok_sol in filas:
        bugs = f"{d['bugs_detectados']}/{d['bugs']}" if meta["parte"] == 2 else "-"
        ok = "✅" if ok_sol and d["ok_inicial"] else "❌"
        print(f"| {nombre} | {meta['parte']} | {meta['total_tests']} | {r_sol['aprobados']}/{r_sol['total']} | "
              f"{d['inicial']} | {'sí' if d['compila'] and d['importa'] else 'NO'} | {bugs} | {ok} |")

    prohibidos = buscar_prohibidos()
    print()
    print("Nombres prohibidos en el proyecto:", "ninguno" if not prohibidos else prohibidos)
    sys.exit(0 if todo_ok and not prohibidos else 1)


if __name__ == "__main__":
    main()
