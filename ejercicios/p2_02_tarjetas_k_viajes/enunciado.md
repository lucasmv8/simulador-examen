# Tarjetas con k viajes

El sistema de transporte público registra cada viaje como un diccionario con la tarjeta que se usó y la estación donde se validó:

```python
{"tarjeta": "A12", "estacion": "Baquedano"}
```

Se quiere saber qué tarjetas hicieron **exactamente** `k` viajes.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de la función.

## Función

### `tarjetas_con_k_viajes(viajes, k)`

- `viajes`: lista de diccionarios con las claves `"tarjeta"` y `"estacion"`.
- `k`: entero positivo.

Retorna una lista **sin duplicados** y **ordenada alfabéticamente** (de menor a mayor) con las tarjetas que aparecen exactamente `k` veces en `viajes`. La estación no influye en el conteo.

Si ninguna tarjeta cumple, o la lista está vacía, retorna `[]`.

## Restricciones

- `0 <= len(viajes) <= 1000`.
- `k >= 1`.
- Los códigos de tarjeta son strings sin espacios.

## Ejemplos

**Ejemplo 1**

```python
viajes = [
    {"tarjeta": "A12", "estacion": "Baquedano"},
    {"tarjeta": "B07", "estacion": "Los Héroes"},
    {"tarjeta": "C33", "estacion": "Baquedano"},
    {"tarjeta": "A12", "estacion": "Tobalaba"},
    {"tarjeta": "C33", "estacion": "Pajaritos"},
]
tarjetas_con_k_viajes(viajes, 2)
# → ["A12", "C33"]
```

**Ejemplo 2**

```python
tarjetas_con_k_viajes(viajes, 1)
# → ["B07"]
```

**Ejemplo 3**

```python
tarjetas_con_k_viajes(viajes, 9)
# → []
```

**Ejemplo 4**

```python
tarjetas_con_k_viajes([], 1)
# → []
```

Hay 10 tests.
