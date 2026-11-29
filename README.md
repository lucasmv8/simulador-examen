# Simulador de examen: Partes 2 y 3

Web local para practicar **arreglar código** (Parte 2) e **implementar** (Parte 3) en Python, imitando Coderbyte.
Tu código se ejecuta con **Python 3.11.9 y pytest 9.1.1**, las mismas versiones que usa Coderbyte.

## Iniciar

Solo necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
git clone https://github.com/lucasmv8/simulador-examen.git
cd simulador-examen
uv run app.py
```

Se abre el navegador en <http://127.0.0.1:5050>. La primera vez, uv descarga Python 3.11.9 y las dependencias (Flask, pytest y pandas).

Opciones:

- `PUERTO=8000 uv run app.py`: usa otro puerto.
- `SIN_NAVEGADOR=1 uv run app.py`: no abre el navegador.

## Qué tiene

- **Catálogo** separado en Parte 2 y Parte 3, con dificultad, estado (no empezado / en progreso / resuelto) y tu mejor nota.
- **Vista de ejercicio**, como en Coderbyte:
  - enunciado a la izquierda, con los archivos arriba (los CSV y JSON se abren en solo lectura);
  - editor al centro;
  - log de tests a la derecha.

  Las columnas se ajustan arrastrando el divisor (doble clic lo restablece).
- **Editor** con autocierre de paréntesis y comillas, indentación automática, guías de indentación, plegado de bloques, comentar con ⌘/, mover líneas con ⌥↑/↓, multicursor con ⌘D, buscar y reemplazar, y autocompletado con Ctrl+Espacio.
- **Correr tests** (o Ctrl/⌘ + Enter) muestra:
  - qué test pasa o falla, con el tipo de error y la línea, que además se marca en el editor;
  - para cada test que falla, una vista legible: qué se probó, con qué valores, y lo que obtuviste al lado de lo esperado (tablas por clave, grillas con las celdas distintas marcadas, avisos de tipo como `int` vs `str` o `None`). Si tu código lanza una excepción, cita la línea que la lanzó. En modo examen se oculta y queda solo la salida de pytest, como en Coderbyte;
  - la salida de tus `print`;
  - los tests agrupados por función, con su conteo de aprobados;
  - la nota: `1.0 + aprobados/total × 6.0`;
  - el log completo de pytest.

  Cada ejecución corre en una carpeta temporal y se corta a los 30 segundos. Si el archivo no se puede importar (error de sintaxis o de indentación), fallan todos los tests, igual que en el examen.
- **Pistas de error**: cuando aparece un error conocido (KeyError, AttributeError por usar punto, unhashable type, 'method' object is not iterable, IndentationError, NoneType por `return lista.sort()`, etc.), se muestra una pista corta.
- **Pistas graduales**, 3 por ejercicio: dónde mirar → qué concepto revisar → casi la respuesta.
- **Ver solución**: pide confirmación. En la Parte 2 también lista los bugs que tenía el código.
- **Modo examen**: se inicia desde un ejercicio. El código vuelve al inicial, corre un temporizador de 60 minutos y se ocultan las pistas y la solución.
  - **Entregar examen** corre los tests con tu código actual, muestra la nota y el tiempo usado, y bloquea el editor. Igual que en Coderbyte, cuenta lo que entregas, no tu mejor corrida.
  - Si el tiempo se acaba, se entrega solo.
  - Cada entrega queda en el historial y el catálogo muestra la última. «Desbloquear» te deja seguir practicando.
- **Resumen de sintaxis** con buscador. Ignora tildes y resalta las coincidencias.
- **Progreso** guardado en `progreso.json` (no se sube al repo): código, estado, mejor nota, pistas vistas y entregas. Para empezar de cero, borra ese archivo.

## Estructura

```
app.py            servidor Flask y API
runner.py         ejecuta pytest en una carpeta temporal y parsea el resultado
detalle_tests.py  plugin que se copia como conftest.py: guarda valores comparados y variables de cada test fallido
verify.py         verifica todos los ejercicios
sintaxis.md       resumen de sintaxis (pestaña "Resumen de sintaxis")
static/           frontend (HTML, CSS, JS con CodeMirror)
ejercicios/<id>/
  meta.json       título, parte, dificultad, funciones, total de tests y pistas
  enunciado.md
  solucion.py     solución de referencia
  bugs.json       (Parte 2) reemplazos que convierten la solución en el código con bugs
  inicial.py      (Parte 3) plantilla con funciones vacías
  test_main.py    tests ocultos
  datos/          CSV y JSON que se copian junto a tu código
```

En la Parte 2, el código con bugs **se genera** aplicando `bugs.json` sobre `solucion.py`. Así los dos archivos nunca se desincronizan.

Los tests, las pistas y la solución no viajan al navegador hasta que los pides. Están en el repo, eso sí: si quieres practicar a ciegas, no abras `test_main.py`, `solucion.py`, `bugs.json` ni `meta.json` del ejercicio que vas a resolver.

## Verificar los ejercicios

```bash
uv run python verify.py              # todos
uv run python verify.py p2_03_plaga_huerto
```

Para cada ejercicio comprueba:

- la solución de referencia pasa el 100 % de los tests;
- en la Parte 2, el código con bugs compila, se importa y no pasa ningún test (partes con nota 1.0), y cada bug por separado hace fallar al menos uno;
- en la Parte 3, la plantilla vacía se importa y falla todos los tests.

También revisa que ningún archivo contenga los nombres trampa del examen.

## Agregar un ejercicio

Copia una carpeta de `ejercicios/` del mismo tipo, cambia sus archivos y corre `verify.py`.
Los tests se nombran `test_NN_<funcion>__<descripcion>`: el prefijo `<funcion>` se usa para el resumen por función.
