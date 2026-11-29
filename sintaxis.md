## 8.1 Abrir archivos

### Ruta (viene hecha en el examen)
```python
import os
base = os.path.dirname(os.path.abspath(__file__))  # carpeta del .py
path = os.path.join(base, file_name)               # carpeta + nombre
```
Usar siempre `path`; nunca `"data.json"` escrito a mano.

### JSON
```python
import json
with open(path, encoding="utf-8") as f:
    data = json.load(f)      # archivo → dict o list
json.loads(texto)            # string → dict/list
json.dumps(obj)              # dict/list → string
```
Tipos: `{}` objeto→dict; `[]` arreglo→list; `"texto"`→str; `123`/`1.5`→int/float; `true`/`false`→True/False; `null`→None

### Navegar un JSON
`{` → entrar con `["clave"]`; `[` → recorrer con `for` o entrar con `[0]`.
```python
data["productos"][0]["stock"]["sala"]
p.get("campo", 0)        # si puede faltar
```

### Entrar a un ítem: SIEMPRE corchetes, nunca punto
```python
pub["author"]["username"]
pub["engagement"]["likes"]["count"]
eng = pub["engagement"]          # variable intermedia
```
`pub.author` → AttributeError; `pub["likes"]` → KeyError (falta el nivel "engagement")

### CSV
```python
import csv
with open(path, encoding="utf-8", newline="") as f:
    for fila in csv.DictReader(f):     # cada fila = dict con encabezados como claves
        edad = int(fila["edad"])       # todo llega str
```
`csv.reader(f)` → listas; `csv.DictReader(f, delimiter=";")` separador distinto

## 8.2 Diccionarios

### Básicos
`{}` = dict vacío; `set()` = set vacío; `{1,2,3}` = set; `{"x":1}` = dict.
`d.get(k, default)` → valor o default (None si no se da); no modifica el dict. `d[k]` → KeyError si falta.

### Recorrer
```python
for k in d: ...              # claves
for v in d.values(): ...
for k, v in d.items(): ...
```
`for k, v in d` (sin `.items()`) → ValueError too many values to unpack.

### Conteo
```python
contador = {}
for x in lista:
    contador[x] = contador.get(x, 0) + 1
# x="a": get→0 guarda 1 → {"a":1}; x="b": → {"a":1,"b":1}; x="a": get→1 guarda 2 → {"a":2,"b":1}
contador[k] = contador.get(k, 0) + int(fila["Monto"])   # para sumar un valor
```

### Agregar
Lista → `append`; dict → asignar clave (crea o reemplaza).

### Dict anidado con ids
```python
resultado = {"alumnos": {}}                                   # antes del for
resultado["alumnos"][alumno["rut"]] = {"estado": "aprobado"}  # dentro
resultado["resumen"] = {...}                                  # después
```

### Trampa: llaves extra
`resultado = {"distribucion": conteo}` ✓ ; `{"distribucion": {conteo}}` ✗ (set → TypeError unhashable)

### Acumular varias métricas por clave (crear una vez + acumular siempre)
```python
resumen = {}
for venta in ventas:
    clave = venta["tienda_key"]
    if clave not in resumen:                 # 1. solo la primera vez
        resumen[clave] = {"nombre": venta["Tienda"], "cantidad_ventas": 0, "monto_total": 0, "ventas_online": 0}
    resumen[clave]["cantidad_ventas"] += 1           # contar filas
    resumen[clave]["monto_total"] += venta["Monto"]  # sumar valor
    if venta["Canal"] == "ONLINE":
        resumen[clave]["ventas_online"] += 1         # contar con condición
```
Error típico: asignar el dict completo en cada vuelta (se pisa).

### Normalizar claves
Reasignar la variable del for NO cambia el dict; construir uno nuevo:
```python
normalizado = {c.strip().lower(): t for c, t in poblacion.items()}
# {'Providencia':168000,'ÑUÑOA':250000} → {'providencia':168000,'ñuñoa':250000}
```
Normalizar AMBOS lados igual y buscar con `.get(clave, 0)`.

### Armar dict nuevo solo con lo pedido
```python
nuevo = {"id": pub["id"], "author": pub["author"]["username"], "extra": {"likes": ...}}
resultado.append(nuevo)  # for + append mantiene el orden
```

### Modificar varios campos
```python
for campo in ["precio", "stock"]:
    producto[campo] = int(producto[campo])
producto.update({"categoria": "oficina", "activo": True})
nuevo = {k: int(v) if k in ("a", "b") else v for k, v in original.items()}
```

### Clasificar por rangos (if/elif en orden; bordes inclusivos <=)
```python
def clasificar_edad(edad):
    if edad <= 12: return "NIÑO"
    elif edad <= 17: return "ADOLESCENTE"
    else: return "ADULTO"
```
Convertir a int antes: `"9" <= 11` → TypeError; `"9" <= "11"` → False (alfabético).

## 8.3 Strings y fechas

### split
```python
"2024-11-15T10:45:00Z".split("T")   # ['2024-11-15', '10:45:00Z']
"10:45:00Z".split(":")              # ['10', '45', '00Z']
"hola que tal".split()              # ['hola', 'que', 'tal']
```

### Slicing s[inicio:fin] (fin excluido)
`fecha[0:4]` año, `[5:7]` mes, `[8:10]` día, `[11:13]` hora, `[14:16]` minuto, `[:10]` fecha, `[-1]` último.
Todo lo de split/slicing es str: `"08" != "8" != 8`. `int("08")` → 8; `str(8)` → "8".

### Métodos de string
Devuelven string nuevo (guardar el resultado) y van con paréntesis: `.lower()`, `.upper()`, `.strip()`, `.strip(",")`, `.replace(",", "")`, `"mal" in "muy malo"` → True.

### datetime
```python
from datetime import datetime
dt = datetime.strptime("2024-11-15T10:45:00Z", "%Y-%m-%dT%H:%M:%SZ")
dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second   # int
dt.weekday()                                               # 0 = lunes
dt.strftime("%Y-%m-%dT%H:%M:%SZ"); dt.strftime("%d/%m/%Y")  # '15/11/2024'
(dt2 - dt1).days
```
`%Y` año 4 dígitos, `%m` mes, `%d` día, `%H` hora 00-23, `%M` minuto, `%S` segundo.
Se comparan con `< > min max sorted`. Strings ISO del mismo formato se ordenan bien como texto (min/max directo).

## 8.4 Ordenar

### sort vs sorted
`lista.sort()` ordena en el lugar y devuelve None; `sorted(x)` devuelve lista nueva (cualquier iterable).
`sorted({3,1,2})` → [1,2,3]; `sorted("cba")` → ['a','b','c']; `sorted({"b":1,"a":2})` → ['a','b'] (claves)

### Trampa: return lista.sort()
`return lista.sort()` ✗; `lista.sort(); return lista` ✓; `return sorted(lista)` ✓.
`.append()` y `.reverse()` también devuelven None.

### reverse y key
`reverse=True` → mayor a menor. `key=función` → ordena según lo que devuelve.
```python
sorted(["bb", "a", "ccc"], key=len)
sorted(personas, key=lambda p: (-p[1], p[0]))
sorted(alumnos, key=lambda a: a["nota"])
sorted(alumnos, key=lambda a: (-a["nota"], a["nombre"]))   # con desempate
```

### Ordenar un dict
No tiene `.sort()`. `sorted(d)` claves; `sorted(d.items())` pares por clave; `sorted(d.items(), key=lambda par: par[1])` por valor; `dict(sorted(d.items()))` volver a dict.
Comparar dicts ignora orden: `{"a":1,"b":2} == {"b":2,"a":1}` → True.

### Fórmula del desempate key=lambda x: (-x[...], x[...])
- La lambda es una función de una línea; sorted/min/max la llaman una vez por elemento.
- `x` (o par, c, a) es un nombre inventado = un elemento, como la variable de un for.
- `d.items()` → cada x es tupla (clave, valor): `x[0]`, `x[1]`. Lista de dicts → `x["campo"]`.
- La tupla devuelta = criterios en orden de prioridad (compara el 1º, si empatan el 2º).
- Descendente: con `-` (solo números). Alfabético: tal cual. NO usar `reverse=True` (invierte el desempate).

Traza `{"malo":5,"bueno":5,"terrible":3}`: ("malo",5)→(-5,"malo"); ("bueno",5)→(-5,"bueno"); ("terrible",3)→(-3,"terrible") → `[("bueno",5),("malo",5),("terrible",3)]`.

### Patrón frecuencias
```python
ordenado = sorted(frecuencia.items(), key=lambda par: (-par[1], par[0]))
frecuentes = [{"palabra": p, "frecuencia": c} for p, c in ordenado]
```

### Elegir un ganador
```python
max(votos)                              # clave mayor ALFABÉTICAMENTE
max(votos.values())                     # valor más alto
max(votos, key=votos.get)               # clave con mayor valor
max(votos.items(), key=lambda par: par[1])   # par
min(d.items(), key=lambda par: (-par[1], par[0]))[0]          # mayor valor con desempate alfabético
min(lista_dicts, key=lambda c: (-c["fallecidos"], c["nombre"]))["nombre"]
```
`max(sorted(votos))` ✗ alfabético; `sorted(max(votos))` ✗ ordena letras. En empate max devuelve el primero que encuentra. No se puede negar un string.

## 8.5 Pandas

### Leer y mirar
```python
import pandas as pd
df = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
df.head(); df.columns; len(df); df["Col"]; df[["A", "B"]]
```

### Recorrer
`for x in df` ✗ (nombres de columnas); `for i, fila in df.iterrows()` ✓ (con paréntesis); `for fila in df.to_dict("records")` ✓

### Columnas
```python
df["Pob"] = df["Pob"].astype(int)
df["key"] = df["Comuna"].str.strip().str.lower()
df["total"] = df["A"] + df["B"]          # si sigue str, + concatena ("1"+"2"="12")
df["franja"] = df["Hora"].apply(funcion)
```

### Filtrar, agrupar, ordenar
```python
df[df["Pob"] > 0]
df[(df["Hora"] >= 18) & (df["Region"] == "13")]
df.groupby("Comuna")["Pob"].sum(); .size()
.agg(total=("F", "count"), fallecidos=("F", "sum"))
df.sort_values(["tasa", "comuna"], ascending=[False, True])
```

### Volver a nativo
```python
df.to_dict("records"); df.set_index("key").to_dict("index"); dict(serie)
{k: int(v) for k, v in serie.items()}   # evitar numpy.int64
```

## 8.6 Otras trampas

### in / not in
En listas/sets busca elementos; en dicts SOLO claves (valores: `x in d.values()`). En listas es lento; con sets es rápido.

### Matrices
`[[-1]*c for _ in range(r)]` ✓ ; `[[-1]*c]*r` ✗ (misma fila repetida).

### Indentación
Todas las líneas de un bloque con los mismos espacios (el docstring cuenta). No reindentar código base; copiar la indentación de la línea vecina.

### int(x, 0)
El 2º argumento es la base, no un default; usar `d.get(k, 0)`.
