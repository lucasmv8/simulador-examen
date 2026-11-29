# Préstamos de una biblioteca universitaria

La biblioteca de una universidad quiere saber qué socios devuelven tarde los libros y qué categorías acumulan más atrasos. Tienes dos fuentes:

- **`prestamos.csv`**: una fila por préstamo, exportada desde el mesón de atención.
- **`socios.json`**: el registro de socios, mantenido por otra unidad. El **RUT no está escrito igual** que en los préstamos.

Construye un pipeline: cargar → limpiar → resumir por socio → resumir por categoría → ranking de atrasos.

Hay 15 casos. Nota = 1.0 + (aprobados / 15) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `prestamos.csv`**: separado por coma, UTF-8. Todas las columnas llegan como **string**.

| Columna | Ejemplo | Descripción |
|---|---|---|
| id | `'7'` | identificador del préstamo |
| rut_socio | `'9876543-k'` | sin puntos; el dígito verificador K viene en **minúscula**; puede traer espacios al inicio o final |
| titulo | `'Rayuela'` | |
| categoria | `' NOVELA '` | mayúsculas y espacios inconsistentes |
| fecha_prestamo | `'10/03/2024'` | formato **DD/MM/AAAA** |
| fecha_devolucion | `'24/03/2024'` o `''` | DD/MM/AAAA; **string vacío** si el libro aún no se devuelve |

**B) `socios.json`**:

```json
{"socios": [{"rut": "9.876.543-K", "nombre": "Bruno Díaz", "tipo": "DOCENTE", "fono": "+569..."}, ...]}
```

El `rut` viene **con puntos** y la K en **mayúscula**. `tipo` es `"ALUMNO"` o `"DOCENTE"`. Puede haber socios sin préstamos y préstamos de un RUT que **no aparezca** en el JSON.

**Regla de normalización del RUT** (para ambas fuentes): sin espacios al inicio ni al final, sin puntos y en mayúsculas. `' 9.876.543-k'` → `'9876543-K'`.

Ya tienes implementados:

```python
FORMATO_FECHA = "%d/%m/%Y"
DESCONOCIDO = "DESCONOCIDO"

def leer_csv(ruta):    # lista de dicts, todo como string
def leer_json(ruta):   # el contenido del JSON tal cual (dict)
```

Retorna siempre estructuras nativas de Python (dict, list, int, float, str).

## Parte A: carga y limpieza

### A.1 `cargar_prestamos(ruta)` (casos 1-2)
Retorna `leer_csv(ruta)` sin modificar.

### A.2 `cargar_socios(ruta)` (casos 3-4)
Retorna un dict `{rut normalizado: {"nombre": ..., "tipo": ...}}`. El valor tiene **exactamente** esos 2 campos (otros campos del JSON se descartan).
Ejemplo: `{'9876543-K': {'nombre': 'Bruno Díaz', 'tipo': 'DOCENTE'}, ...}`.

### A.3 `limpiar_prestamos(prestamos, fecha_corte)` (casos 5-8)
`fecha_corte` es un string `"DD/MM/AAAA"`: el día en que se sacó el reporte. Para cada préstamo, **sin modificar los campos originales**, agrega:

- `rut_key`: `rut_socio` normalizado.
- `categoria_key`: `categoria` sin espacios al inicio ni al final y en minúsculas.
- `estado`: `"DEVUELTO"` si `fecha_devolucion` no está vacía; si no, `"PENDIENTE"`.
- `dias` (int): días entre `fecha_prestamo` y `fecha_devolucion`. Si está pendiente, entre `fecha_prestamo` y `fecha_corte`. Usa `datetime.strptime(texto, FORMATO_FECHA)`.
- `atraso` según `dias` (bordes inclusivos): `"A_TIEMPO"` 0-14, `"LEVE"` 15-21, `"GRAVE"` 22 o más.

Retorna la lista en el mismo orden.

Ejemplo de entrada (con `fecha_corte = "31/12/2024"`):

```python
{'id': '50', 'rut_socio': '9876543-k', 'titulo': 'Ficciones', 'categoria': '  Cuento ',
 'fecha_prestamo': '28/02/2024', 'fecha_devolucion': '13/03/2024'}
```

Salida:

```python
{'id': '50', 'rut_socio': '9876543-k', 'titulo': 'Ficciones', 'categoria': '  Cuento ',
 'fecha_prestamo': '28/02/2024', 'fecha_devolucion': '13/03/2024',
 'rut_key': '9876543-K', 'categoria_key': 'cuento', 'estado': 'DEVUELTO',
 'dias': 14, 'atraso': 'A_TIEMPO'}
```

## Parte B: análisis

### B.1 `resumen_por_socio(prestamos, socios)` (casos 9-10)
Recibe los préstamos **ya limpios** y el dict de A.2. Retorna un dict cuya clave es `rut_key` y cuyo valor tiene **exactamente** estos 5 campos:

| Campo | Valor |
|---|---|
| `nombre` | el del JSON; si el RUT no está, `"DESCONOCIDO"` |
| `tipo` | el del JSON; si el RUT no está, `"DESCONOCIDO"` |
| `prestamos` | cantidad de préstamos de ese socio |
| `pendientes` | préstamos con `estado == "PENDIENTE"` |
| `dias_totales` | suma de `dias` |

Los socios que aparecen solo en `socios.json` **no** entran.

### B.2 `resumen_por_categoria(prestamos)` (casos 11-12)
Recibe los préstamos ya limpios. Retorna un dict cuya clave es `categoria_key` con exactamente 3 campos:

- `prestamos`: cantidad de préstamos de la categoría.
- `pct_atraso` = `round(atrasados / prestamos * 100, 2)`, donde atrasados son los préstamos con atraso `"LEVE"` o `"GRAVE"`.
- `titulo_top`: el `titulo` con más préstamos en la categoría. Si hay empate, el primero en orden alfabético.

Ejemplo: si la categoría `"poesía"` tiene estos préstamos (solo se muestran los campos relevantes):

```python
{'titulo': 'Veinte poemas', 'estado': 'DEVUELTO',  'dias': 10, 'atraso': 'A_TIEMPO'}
{'titulo': 'Canto general', 'estado': 'DEVUELTO',  'dias': 18, 'atraso': 'LEVE'}
{'titulo': 'Canto general', 'estado': 'PENDIENTE', 'dias': 25, 'atraso': 'GRAVE'}
```

el valor es `{"prestamos": 3, "pct_atraso": 66.67, "titulo_top": "Canto general"}`.

### B.3 `ranking_atrasos(prestamos, resumen_socios)` (casos 13-15)
Recibe los préstamos ya limpios y el dict de B.1.

- Cuenta, por `rut_key`, los préstamos con `atraso == "GRAVE"`.
- Considera solo socios con al menos 1 préstamo GRAVE.
- Retorna una **lista** de dicts con exactamente: `nombre` (el de `resumen_socios[rut_key]`) y `graves` (int).
- Ordena por `graves` de mayor a menor. Si hay empate, por `nombre` en orden alfabético.

```python
[{"nombre": "Sofía Ortiz", "graves": 2}, {"nombre": "Luis Paz", "graves": 1}, {"nombre": "Marta Ruiz", "graves": 1}]
```
