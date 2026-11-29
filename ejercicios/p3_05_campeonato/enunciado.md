# Tabla de un campeonato de fútbol

La asociación de un torneo de verano quiere publicar la tabla de posiciones y un resumen por ciudad. Tienes dos fuentes:

- **`partidos.csv`**: un partido por fila, digitado por los planilleros de cada cancha. Los nombres de los equipos **no siempre están escritos igual** (`"Colo Colo"`, `" colo colo"`, `"COLO COLO"`).
- **`equipos.json`**: la ficha de cada club, mantenida por otra persona. Los nombres vienen con otras mayúsculas o espacios, hay clubes que **no jugaron** y equipos que jugaron pero **no aparecen** aquí.

Construye un pipeline: cargar → limpiar → tabla de posiciones → ranking → resumen por ciudad.

Hay 14 casos. Nota = 1.0 + (aprobados / 14) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `partidos.csv`**: separado por coma, UTF-8. Todas las columnas llegan como **string**.

| Columna | Ejemplo | Descripción |
|---|---|---|
| fecha | `'2024-03-03'` | AAAA-MM-DD |
| local | `'Everton'` | puede traer espacios y otras mayúsculas |
| visita | `' Huachipato '` | puede traer espacios y otras mayúsculas |
| goles_local | `'1'` | goles del local |
| goles_visita | `'2'` | goles de la visita |

**B) `equipos.json`**: un objeto con la clave `"equipos"`, que es una lista de `{"nombre": str, "ciudad": str, "fundacion": int}`.

Ya tienes implementados:

```python
PUNTOS_VICTORIA = 3
PUNTOS_EMPATE = 1
CIUDAD_DESCONOCIDA = "Desconocida"

def leer_csv(ruta):    # lista de dicts, todo como string
def leer_json(ruta):   # el objeto del JSON tal cual
```

Retorna siempre estructuras nativas de Python (dict, list, int, float, str).

## Parte A: carga y limpieza

### A.1 `cargar_partidos(ruta)` (casos 1-2)
Retorna `leer_csv(ruta)` sin modificar.

### A.2 `limpiar_partidos(partidos)` (casos 3-5)
Para cada partido:
- Convierte a `int`: `goles_local`, `goles_visita`. El resto queda como string.
- Agrega `local_key` y `visita_key` = el nombre sin espacios al inicio ni al final y en minúsculas (conserva tildes y ñ).
- Agrega `resultado`: `"LOCAL"` si ganó el local, `"VISITA"` si ganó la visita, `"EMPATE"` si igualaron.

Retorna la lista en el mismo orden.

Ejemplo de entrada:

```python
{'fecha': '2024-05-01', 'local': ' COLO COLO', 'visita': 'Universidad de Chile ',
 'goles_local': '3', 'goles_visita': '1'}
```

Salida:

```python
{'fecha': '2024-05-01', 'local': ' COLO COLO', 'visita': 'Universidad de Chile ',
 'goles_local': 3, 'goles_visita': 1,
 'local_key': 'colo colo', 'visita_key': 'universidad de chile', 'resultado': 'LOCAL'}
```

## Parte B: análisis

### B.1 `tabla_posiciones(partidos)` (casos 6-8)
Recibe los partidos **ya limpios**. Cada partido cuenta para los dos equipos. Retorna un dict cuya clave es la clave normalizada (`local_key` / `visita_key`) y cuyo valor tiene **exactamente** estos 9 campos:

| Campo | Valor |
|---|---|
| `equipo` | nombre con `.strip()` (sin cambiar mayúsculas) de la **primera** aparición del equipo, sea como local o como visita |
| `pj` | partidos jugados |
| `pg`, `pe`, `pp` | partidos ganados, empatados y perdidos |
| `gf` | goles a favor |
| `gc` | goles en contra |
| `dg` | `gf - gc` |
| `puntos` | 3 por victoria, 1 por empate, 0 por derrota |

### B.2 `ranking(tabla)` (casos 9-11)
Recibe el dict de B.1. Retorna una **lista** de dicts con exactamente: `posicion` (int, desde 1), `equipo`, `puntos`, `dg`.

Orden:
1. `puntos` de mayor a menor;
2. si empatan, `dg` de mayor a menor;
3. si siguen empatados, `gf` de mayor a menor;
4. si siguen empatados, `equipo` en orden alfabético.

`posicion` es el lugar en la lista ya ordenada (no hay posiciones compartidas).

```python
[{"posicion": 1, "equipo": "Rangers", "puntos": 6, "dg": -1},
 {"posicion": 2, "equipo": "Audax", "puntos": 4, "dg": 1}]
```

### B.3 `resumen_por_ciudad(tabla, equipos)` (casos 12-14)
Recibe el dict de B.1 y la **lista** de equipos ya cargada (`leer_json(ruta)["equipos"]`).

- Cruza cada clave de la tabla con `nombre.strip().lower()` de los equipos del JSON.
- Si un equipo de la tabla no calza con ninguno, su ciudad es `CIUDAD_DESCONOCIDA`.
- Los equipos del JSON que no están en la tabla (no jugaron) **no** entran.

Retorna un dict cuya clave es la ciudad con exactamente 4 campos:

- `equipos`: cantidad de equipos de la tabla en esa ciudad.
- `puntos`: suma de `puntos` de esos equipos.
- `promedio_puntos` = `round(puntos / equipos, 2)` (float).
- `lider`: `equipo` con más `puntos` de la ciudad. Si hay empate, el primero en orden alfabético (aquí **no** se usa `dg` ni `gf`).

Ejemplo de un valor: `{"equipos": 3, "puntos": 17, "promedio_puntos": 5.67, "lider": "Palestino"}`
