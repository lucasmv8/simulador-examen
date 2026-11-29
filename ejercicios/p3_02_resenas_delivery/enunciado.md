# Reseñas de una app de delivery

Una app de delivery quiere entender a sus clientes: quiénes piden seguido, qué entregas llegan rápido, a qué hora se concentran los pedidos y qué dicen las reseñas. Tienes dos fuentes:

- **`pedidos.json`**: exportación de la API, con datos anidados.
- **`palabras.csv`**: un léxico de términos con su tipo (positivo, negativo o neutro) y su peso.

Cada función recibe el **nombre** del archivo (no la ruta completa) y arma la ruta con la plantilla que ya viene en `main_student.py`:

```python
def clientes_frecuentes(file_name):
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, file_name)  # ocupa este path
```

Las funciones de sentimientos reciben `json_name` y `csv_name` y arman `json_path` y `csv_path`. Puedes crear funciones auxiliares propias, pero no cambies los nombres ni los parámetros de las pedidas.

Hay 15 casos. Nota = 1.0 + (aprobados / 15) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `pedidos.json`**: `{"data": [ ...pedidos... ], "meta": {"total": 18}}`. Cada pedido:

```json
{
  "id": 501,
  "cliente": {"nombre": "Ana Rojas", "pedidos_previos": 7},
  "restaurante": "Sushi Kento",
  "creado_en": "2024-10-05T13:20:00Z",
  "entrega": {"minutos": 25, "estado": "entregado"},
  "monto": 18900,
  "resena": {"texto": "Todo RICO y rápido, excelente!", "estrellas": 5}
}
```

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | int | identificador del pedido |
| `cliente.nombre` | str | nombre del cliente |
| `cliente.pedidos_previos` | int | pedidos que el cliente hizo antes de este |
| `restaurante` | str | |
| `creado_en` | str | fecha y hora ISO `AAAA-MM-DDTHH:MM:SSZ` |
| `entrega.minutos` | int | minutos que tardó la entrega |
| `entrega.estado` | str | `"entregado"` o `"cancelado"` |
| `monto` | int | pesos |
| `resena` | dict o `null` | `null` si el cliente no dejó reseña |

**B) `palabras.csv`**: columnas `termino`, `tipo`, `peso`. El `tipo` es `positivo`, `negativo` o `neutro`; el `peso` siempre es un entero positivo o cero.

Ya tienes implementado:

```python
def cargar_palabras(ruta_csv):
    # {"rico": {"tipo": "positivo", "peso": 2}, "frío": {"tipo": "negativo", "peso": 2}, ...}
```

Retorna siempre estructuras nativas de Python (dict, list, int, str). Respeta el orden en que vienen los pedidos en el JSON.

## Parte A: extracción

### A.1 `clientes_frecuentes(file_name)` (casos 1-2)
Pedidos cuyo cliente tiene **5 o más** `pedidos_previos`. Retorna una lista de dicts con exactamente `id`, `restaurante` y `cliente` (el nombre, como string).

```python
[{"id": 501, "restaurante": "Sushi Kento", "cliente": "Ana Rojas"}, ...]
```

### A.2 `entregas_rapidas(file_name)` (casos 3-4)
Pedidos con estado `"entregado"` que tardaron **30 minutos o menos**. Misma forma de salida que A.1.

### A.3 `detalle_entregas(file_name)` (casos 5-6)
Extrae únicamente los pedidos que cumplan todas las condiciones anteriores. Retorna una lista de dicts con exactamente:

```python
[{"id": 501, "cliente": "Ana Rojas", "restaurante": "Sushi Kento", "detalle": {"minutos": 25, "monto": 18900}}, ...]
```

## Parte B: temporal

### B.1 `distribucion_por_hora(file_name)` (casos 7-8)
Cuenta **todos** los pedidos según la hora de `creado_en` (0 a 23). Las claves son **strings sin cero a la izquierda** y el resultado va envuelto en `"distribucion"`:

```python
{"distribucion": {"13": 6, "9": 2, "0": 1, ...}}
```

Un pedido creado a las `"2024-10-06T09:30:00Z"` cuenta en la clave `"9"`, no en `"09"` ni en `9`.

## Parte C: sentimientos

### C.1 `clasificar_resenas(json_name, csv_name)` (casos 9-13)
Solo considera los pedidos **con reseña** (`resena` distinto de `null`). Para cada reseña:

1. Pasa `resena["texto"]` a minúsculas.
2. Elimina los signos `,` `.` `!` `?`.
3. Separa por espacios en palabras.
4. Cada palabra que esté **exactamente** en el léxico aporta: `+peso` si es positiva, `-peso` si es negativa y `0` si es neutra (aunque su peso no sea 0). Una palabra repetida aporta cada vez que aparece. Una palabra que solo contiene a un término (por ejemplo `"ricos"` frente a `"rico"`) no cuenta.

El `sentimiento` es `"positivo"` si el puntaje es mayor que 0, `"negativo"` si es menor que 0 y `"neutro"` si es 0.

Retorna:

```python
{
  "pedidos": {"501": {"sentimiento": "positivo", "puntaje": 7}, ...},
  "resumen": {"total_positivas": 0, "total_negativas": 0, "total_neutras": 0}
}
```

Las claves de `"pedidos"` son el `id` **como string**, aunque en el JSON venga como int.

Ejemplo: `"Llegó tarde y frío, pésimo."` → palabras `llegó`, `tarde`, `y`, `frío`, `pésimo` → `-2 - 2 - 3 = -7` → negativo.

### C.2 `palabras_frecuentes(json_name, csv_name)` (casos 14-15)
Cuenta cuántas veces aparece cada término del léxico (positivo, negativo **o neutro**) en las reseñas, contando las repeticiones y tokenizando igual que en C.1. Solo incluye los términos que aparecen al menos una vez.

Retorna una lista ordenada por `frecuencia` de mayor a menor y, si hay empate, por `palabra` en orden alfabético:

```python
[{"palabra": "rico", "frecuencia": 5}, {"palabra": "tarde", "frecuencia": 4}, ...]
```
