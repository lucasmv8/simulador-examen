# Reservas de un hotel boutique

Un hotel boutique de Valparaíso quiere cerrar el mes de julio: cuántas noches vendió por tipo de habitación, de dónde vienen sus huéspedes y quién le debe plata. Tienes dos fuentes:

- **`reservas.json`**: exportado desde el sistema de reservas. Los textos (`estado`, `pais`, `nombre`) se escribieron a mano y **no siempre vienen igual**.
- **`habitaciones.csv`**: la tarifa de cada habitación, mantenida por administración.

Construye un pipeline: cargar → filtrar confirmadas → detalle por reserva → resumir por tipo → ranking de deudores.

Hay 16 casos. Nota = 1.0 + (aprobados / 16) × 6.0. Un error de sintaxis anula todos los casos.

## Datos

**A) `reservas.json`**: un objeto con la clave `"reservas"`, que es una lista. Cada reserva:

| Campo | Ejemplo | Descripción |
|---|---|---|
| codigo | `"R-002"` | identificador único |
| huesped | `{"nombre": " John Smith ", "pais": "USA"}` | el nombre puede traer espacios; el país, otras mayúsculas o espacios |
| habitacion | `201` | **int** en el JSON |
| check_in | `"2024-07-11"` | AAAA-MM-DD, día de llegada |
| check_out | `"2024-07-15"` | AAAA-MM-DD, día de salida (esa noche no se cobra) |
| estado | `" Confirmada"` | `confirmada`, `cancelada` u otro, con mayúsculas y espacios inconsistentes |
| pagos | `[{"monto": 100000, "medio": "tarjeta"}]` | lista de abonos; **puede venir vacía** |

**B) `habitaciones.csv`**: columnas `numero`, `tipo`, `precio_noche`. Todo llega como **string** (`"101"`, `"SIMPLE"`, `"40000"`). `tipo` es `SIMPLE`, `DOBLE` o `SUITE`.

Ya tienes implementados:

```python
FORMATO_FECHA = "%Y-%m-%d"

def leer_csv(ruta):   # lista de dicts, todo como string
```

Retorna siempre estructuras nativas de Python (dict, list, int, float, str).

## Parte A: carga y filtro

### A.1 `cargar_reservas(ruta)` (casos 1-2)
Abre el JSON y retorna la lista que está en la clave `"reservas"`, sin modificar.

### A.2 `cargar_habitaciones(ruta)` (casos 3-4)
Retorna un dict `{numero como str: {"tipo": str, "precio_noche": int}}`.
Ejemplo: `{"101": {"tipo": "SIMPLE", "precio_noche": 40000}, ...}`. La clave queda como **string**.

### A.3 `reservas_confirmadas(reservas)` (casos 5-6)
Retorna solo las reservas cuyo `estado`, sin espacios al inicio ni al final y en minúsculas, es exactamente `"confirmada"`. Mismo orden, y cada reserva sale tal cual (no modifiques `estado`). Cualquier otro estado queda fuera, no solo `"cancelada"`.

## Parte B: cruce y análisis

### B.1 `detalle_reservas(reservas, habitaciones)` (casos 7-9)
Recibe una lista de reservas (no filtra: procesa todas las que recibe) y el dict de A.2. Retorna una **lista**, en el mismo orden, de dicts con **exactamente** estos 8 campos:

| Campo | Valor |
|---|---|
| `codigo` | el de la reserva |
| `huesped` | `nombre` del huésped con `.strip()` |
| `habitacion` | número de habitación como **str** |
| `tipo` | `tipo` de esa habitación en `habitaciones` |
| `noches` | días entre `check_in` y `check_out` calculados con `datetime` (int) |
| `total` | `noches * precio_noche` |
| `pagado` | suma de los `monto` de `pagos` (`0` si no hay pagos) |
| `saldo` | `total - pagado` |

Todas las habitaciones de las reservas existen en `habitaciones`.

Ejemplo de entrada (con `habitaciones = {"202": {"tipo": "DOBLE", "precio_noche": 65000}}`):

```python
{"codigo": "R-900", "huesped": {"nombre": "  Rosa Ortiz ", "pais": "Chile"}, "habitacion": 202,
 "check_in": "2024-12-30", "check_out": "2025-01-02", "estado": "confirmada",
 "pagos": [{"monto": 100000, "medio": "tarjeta"}, {"monto": 30000, "medio": "efectivo"}]}
```

Salida:

```python
{"codigo": "R-900", "huesped": "Rosa Ortiz", "habitacion": "202", "tipo": "DOBLE",
 "noches": 3, "total": 195000, "pagado": 130000, "saldo": 65000}
```

### B.2 `ocupacion_por_tipo(detalle)` (casos 10-11)
Recibe la lista de B.1. Retorna un dict cuya clave es el `tipo` de habitación, con exactamente 4 campos:

- `reservas`: cantidad de filas de ese tipo.
- `noches`: suma de `noches`.
- `ingresos`: suma de `total`.
- `pct_noches` = `round(noches del tipo / noches de todos los tipos * 100, 2)` (float).

Ejemplo de un valor: `{"reservas": 2, "noches": 4, "ingresos": 160000, "pct_noches": 57.14}`

### B.3 `huespedes_por_pais(reservas)` (casos 12-13)
Recibe una lista de reservas (**no** filtra por estado: cuenta todas las que recibe). Retorna `{pais con .strip().lower(): cantidad de reservas}`.
Ejemplo: `{"chile": 3, "perú": 2}`.

### B.4 `ranking_deudores(detalle)` (casos 14-16)
- Considera solo las filas de B.1 con `saldo > 0`.
- Retorna una **lista** de dicts con exactamente: `huesped`, `codigo`, `saldo`.
- Ordena por `saldo` de mayor a menor. Si hay empate, por `huesped` en orden alfabético.

```python
[{"huesped": "Carlos", "codigo": "R-4", "saldo": 70000},
 {"huesped": "Bea", "codigo": "R-3", "saldo": 50000},
 {"huesped": "Zoe", "codigo": "R-1", "saldo": 50000}]
```

En los casos sobre los archivos, el pipeline completo es `detalle_reservas(reservas_confirmadas(cargar_reservas(...)), cargar_habitaciones(...))`.
