# Viajes en la red de metro

La empresa de metro quiere saber qué estaciones y líneas concentran los viajes en hora punta y quiénes son sus usuarios más frecuentes. Tienes dos fuentes:

- **`viajes.csv`**: una fila por validación de tarjeta en el torniquete de origen.
- **`estaciones.json`**: la red, organizada por línea. La mantiene otra área y los nombres **no siempre están escritos igual** que en los viajes.

Construye un pipeline: cargar → limpiar → consolidar por estación → resumir por línea → ranking de tarjetas.

Hay 15 casos. Nota = 1.0 + (aprobados / 15) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `viajes.csv`**: separado por coma, UTF-8. Todas las columnas llegan como **string**.

| Columna | Ejemplo | Descripción |
|---|---|---|
| id_viaje | `'7'` | identificador |
| tarjeta | `'T500'` | código de la tarjeta |
| fecha_hora | `'2024-09-03 19:15'` | `AAAA-MM-DD HH:MM` |
| estacion_origen | `'  LOS HÉROES  '` | puede traer espacios y mayúsculas distintas |
| estacion_destino | `'Franklin'` | |
| tarifa | `'830'` | pesos |
| tipo_tarjeta | `'ADULTO'` | `'ADULTO'`, `'ESTUDIANTE'` o `'ADULTO MAYOR'` |

**B) `estaciones.json`**: JSON anidado por línea. Hay estaciones del CSV que **no aparecen** aquí.

```json
{
  "lineas": [
    {"linea": "L1", "estaciones": [{"nombre": "Los Héroes", "comuna": "Santiago"}, ...]},
    ...
  ]
}
```

Ya tienes implementados:

```python
SIN_LINEA = "SIN LINEA"

def leer_csv(ruta):   # lista de dicts, todo como string
```

Retorna siempre estructuras nativas de Python (dict, list, int, float, str).

## Parte A: carga y limpieza

### A.1 `cargar_viajes(ruta)` (casos 1-2)
Retorna `leer_csv(ruta)` sin modificar.

### A.2 `cargar_estaciones(ruta)` (casos 3-4)
Lee el JSON y retorna un dict plano cuya clave es el `nombre` de la estación con `.strip().lower()` (conserva tildes y ñ) y cuyo valor es `{"linea": ..., "comuna": ...}`.

```python
{"los héroes": {"linea": "L1", "comuna": "Santiago"}, "tobalaba": {"linea": "L1", "comuna": "Providencia"}, ...}
```

### A.3 `limpiar_viajes(viajes)` (casos 5-7)
Para cada viaje:
- Convierte `tarifa` a `int`. El resto de las columnas queda como string.
- Agrega `hora` (int): la hora de `fecha_hora`. `'2024-09-02 07:45'` → `7`.
- Agrega `origen_key` = `estacion_origen` con `.strip().lower()`.
- Agrega `periodo` según la hora (bordes inclusivos): `"PUNTA"` de 7 a 8 y de 18 a 19, `"VALLE"` de 9 a 17, `"BAJO"` el resto (0 a 6 y 20 a 23).

Retorna la lista en el mismo orden.

Ejemplo de entrada:

```python
{'id_viaje': '7', 'tarjeta': 'T500', 'fecha_hora': '2024-09-03 19:15', 'estacion_origen': '  LOS HÉROES  ',
 'estacion_destino': 'Franklin', 'tarifa': '830', 'tipo_tarjeta': 'ADULTO'}
```

Salida:

```python
{'id_viaje': '7', 'tarjeta': 'T500', 'fecha_hora': '2024-09-03 19:15', 'estacion_origen': '  LOS HÉROES  ',
 'estacion_destino': 'Franklin', 'tarifa': 830, 'tipo_tarjeta': 'ADULTO',
 'hora': 19, 'origen_key': 'los héroes', 'periodo': 'PUNTA'}
```

### A.4 `viajes_por_estacion(viajes, estaciones)` (casos 8-9)
Recibe los viajes **ya limpios** y el dict de A.2. Retorna un dict cuya clave es `origen_key` y cuyo valor tiene **exactamente** estos 5 campos:

| Campo | Valor |
|---|---|
| `estacion` | `estacion_origen` con `.strip()` (sin cambiar mayúsculas) del **primer** viaje de esa estación |
| `linea` | la línea que trae `estaciones` para `origen_key`; si no está, `"SIN LINEA"` |
| `total_viajes` | cantidad de viajes que salen de esa estación |
| `recaudacion` | suma de `tarifa` |
| `viajes_punta` | viajes con `periodo == "PUNTA"` |

Las estaciones que aparecen solo en el JSON **no** entran.

## Parte B: análisis

### B.1 `resumen_por_linea(datos)` (casos 10-12)
Recibe el dict de A.4. Retorna un dict cuya clave es la línea (incluida `"SIN LINEA"` si existe) con exactamente 4 campos:

- `total_viajes`, `recaudacion`: sumas de las estaciones de la línea.
- `pct_punta` = `round(viajes_punta / total_viajes * 100, 2)`, usando las sumas de la línea.
- `estacion_top`: el campo `estacion` de la estación con más `total_viajes`. Si hay empate, la primera en orden alfabético según ese mismo campo `estacion`, comparando strings como lo hace Python (`min`/`sorted`): ahí la `Ñ` va **después** de la `Z`, así que `"Plaza"` va antes que `"Ñuble"`.

Ejemplo de un valor: `{"total_viajes": 6, "recaudacion": 3900, "pct_punta": 33.33, "estacion_top": "Cal y Canto"}`

### B.2 `tarjetas_frecuentes(viajes, minimo)` (casos 13-15)
Recibe los viajes **ya limpios**. Agrupa por `tarjeta` y retorna una **lista** de dicts con exactamente `tarjeta`, `viajes` (cantidad) y `gasto` (suma de `tarifa`), solo para las tarjetas con `viajes >= minimo`.

Ordena por `viajes` de mayor a menor. Si hay empate, por `tarjeta` en orden alfabético.

```python
[{"tarjeta": "T100", "viajes": 4, "gasto": 3010}, ...]
```
