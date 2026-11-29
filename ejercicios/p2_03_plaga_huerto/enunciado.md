# Plaga en el huerto

Un huerto se representa como una matriz (lista de listas) de strings:

- `"P"`: planta con plaga
- `"S"`: planta sana
- `"."`: tierra vacía

Cada día, **toda planta sana que tenga 2 o más vecinas con plaga** se contagia y pasa a `"P"`. Las vecinas son las **8 celdas** que la rodean (horizontal, vertical y diagonal) y que estén dentro de la matriz.

Todos los contagios de un día ocurren **al mismo tiempo**: se calculan mirando el huerto como estaba al **inicio** del día. Una planta que se contagia hoy recién cuenta como vecina con plaga mañana.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de las funciones.

## Funciones

### `avanzar_un_dia(huerto)`
Retorna una **matriz nueva** con el huerto después de un día. **No debe modificar** la matriz recibida.

### `simular(huerto, dias)`
Avanza `dias` días (puede ser 0) y retorna:

```python
{"huerto": <matriz final>, "con_plaga": <cantidad de "P">, "sanas": <cantidad de "S">}
```

## Restricciones

- `1 <= filas <= 50`, `1 <= columnas <= 50`. La matriz **no** es necesariamente cuadrada.
- `dias >= 0`.

## Ejemplos

**Ejemplo 1**

```python
avanzar_un_dia([["P", "S", "."],
                ["S", "P", "S"]])
# → [["P", "P", "."],
#    ["P", "P", "S"]]
```

La celda (0,1) tiene 2 vecinas con plaga, (0,0) y (1,1), así que se contagia. La celda (1,2) tiene solo 1, (1,1), y sigue sana.

**Ejemplo 2: contagios simultáneos**

```python
avanzar_un_dia([["P", "S", "S"],
                ["P", "S", "S"]])
# → [["P", "P", "S"],
#    ["P", "P", "S"]]
```

La columna 2 no se contagia hoy, porque al inicio del día sus vecinas (0,1) y (1,1) estaban sanas.

**Ejemplo 3**

```python
simular([["P", "S", "S"], ["P", "S", "S"]], 2)
# → {"huerto": [["P", "P", "P"], ["P", "P", "P"]], "con_plaga": 6, "sanas": 0}
```

Hay 10 tests.
