# Ventas de una cadena de librerías

Una cadena de librerías con tiendas en el norte, centro y sur del país quiere saber qué tiendas venden más **por metro cuadrado**. Tienes dos fuentes:

- **`ventas.csv`**: una fila por venta, exportada desde las cajas.
- **`tiendas.csv`**: la superficie de cada tienda, mantenida a mano por otra área. Los nombres **no siempre están escritos igual** que en las ventas.

Construye un pipeline: cargar → limpiar → consolidar por tienda → resumir por zona → ranking.

Hay 18 casos. Nota = 1.0 + (aprobados / 18) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `ventas.csv`**: separado por coma, UTF-8. Todas las columnas llegan como **string**.

| Columna | Ejemplo | Descripción |
|---|---|---|
| Fecha | `'2024-03-01'` | AAAA-MM-DD |
| Hora | `'13'` | hora `'9'` a `'22'` |
| Zona | `'C'` | código de zona: `'N'`, `'C'` o `'S'` |
| Tienda | `' Providencia '` | puede traer espacios al inicio o final |
| Producto | `'Mochila'` | |
| Cantidad | `'2'` | unidades |
| Precio_unitario | `'25000'` | pesos |
| Canal | `'ONLINE'` | `'ONLINE'` o `'TIENDA'` |

**B) `tiendas.csv`**: columnas `Nombre Tienda`, `Comuna`, `Metros2`. Los nombres pueden venir con otras mayúsculas o con espacios. Puede haber tiendas sin ventas y tiendas con ventas que **no aparezcan** aquí.

Ya tienes implementados:

```python
ZONAS = {"N": "Norte", "C": "Centro", "S": "Sur"}

def leer_csv(ruta):   # lista de dicts, todo como string
```

Retorna siempre estructuras nativas de Python (dict, list, int, float, str).

## Parte A: carga y limpieza

### A.1 `cargar_ventas(ruta)` (casos 1-2)
Retorna `leer_csv(ruta)` sin modificar.

### A.2 `cargar_tiendas(ruta)` (casos 3-4)
Retorna un dict `{Nombre Tienda tal como viene: Metros2 como int}`.
Ejemplo: `{'PROVIDENCIA': 200, 'ñuñoa': 148, ...}`. **No** normalices la clave aquí.

### A.3 `limpiar_ventas(ventas)` (casos 5-8)
Para cada venta:
- Convierte a `int`: `Hora`, `Cantidad`, `Precio_unitario`. El resto queda como string.
- Agrega `tienda_key` = `Tienda` sin espacios al inicio ni al final y en minúsculas (conserva tildes y ñ).
- Agrega `Monto` = `Cantidad * Precio_unitario` (int).
- Agrega `Franja` según la hora (bordes inclusivos): `"MAÑANA"` 9-12, `"TARDE"` 13-17, `"NOCHE"` 18-22.

Retorna la lista en el mismo orden.

Ejemplo de entrada:

```python
{'Fecha': '2024-03-08', 'Hora': '14', 'Zona': 'C', 'Tienda': '  La Florida ', 'Producto': 'Mochila',
 'Cantidad': '3', 'Precio_unitario': '2500', 'Canal': 'TIENDA'}
```

Salida:

```python
{'Fecha': '2024-03-08', 'Hora': 14, 'Zona': 'C', 'Tienda': '  La Florida ', 'Producto': 'Mochila',
 'Cantidad': 3, 'Precio_unitario': 2500, 'Canal': 'TIENDA',
 'tienda_key': 'la florida', 'Monto': 7500, 'Franja': 'TARDE'}
```

### A.4 `consolidar_por_tienda(ventas, metros_por_tienda)` (casos 9-11)
Recibe las ventas **ya limpias** y el dict de A.2. Retorna un dict cuya clave es `tienda_key` y cuyo valor tiene **exactamente** estos 6 campos:

| Campo | Valor |
|---|---|
| `nombre` | `Tienda` con `.strip()` (sin cambiar mayúsculas) de la **primera** venta de esa tienda |
| `zona` | `ZONAS[Zona]` |
| `metros2` | lleva las llaves de `metros_por_tienda` a `strip().lower()` y busca `tienda_key`; si no está, `0` |
| `total_ventas` | cantidad de filas de esa tienda |
| `monto_total` | suma de `Monto` |
| `ventas_online` | filas con `Canal == "ONLINE"` |

Las tiendas que aparecen solo en `tiendas.csv` **no** entran.

## Parte B: análisis

### B.1 `resumen_por_zona(datos_tiendas)` (casos 12-14)
Recibe el dict de A.4. Retorna un dict cuya clave es el **nombre de la zona** (`"Norte"`, `"Centro"`, `"Sur"`) con exactamente 5 campos:

- `total_ventas`, `monto_total`, `ventas_online`: sumas de las tiendas de la zona.
- `pct_online` = `round(ventas_online / total_ventas * 100, 2)`, usando las sumas de la zona.
- `tienda_lider`: `nombre` de la tienda con mayor `monto_total`. Si hay empate, la primera en orden alfabético.

Ejemplo de un valor: `{"total_ventas": 40, "monto_total": 10000, "ventas_online": 15, "pct_online": 37.5, "tienda_lider": "La Reina"}`

### B.2 `ranking_venta_por_m2(datos_tiendas)` (casos 15-18)
- Omite las tiendas con `metros2 == 0`.
- `venta_m2` = `round(monto_total / metros2, 2)` (float).
- Retorna una **lista** de dicts con exactamente: `tienda` (el `nombre`), `zona`, `monto_total`, `metros2`, `venta_m2`.
- Ordena por `venta_m2` (ya redondeado) de mayor a menor. Si hay empate, por `tienda` en orden alfabético.

```python
[{"tienda": "Valdivia", "zona": "Sur", "monto_total": 7000, "metros2": 50, "venta_m2": 140.0}, ...]
```
