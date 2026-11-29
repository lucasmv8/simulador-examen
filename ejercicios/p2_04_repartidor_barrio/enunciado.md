# Repartidor del barrio

Una app de delivery representa el barrio como una matriz (lista de listas) de strings:

- `"."`: calle (se puede pasar)
- `"#"`: edificio (no se puede pasar)

El repartidor se mueve un paso a la vez en **4 direcciones**: arriba, abajo, izquierda y derecha (nunca en diagonal), solo por calles y sin salir de la matriz.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de las funciones.

## Funciones

### `distancias_desde(mapa, x, y)`
`x` es la fila e `y` la columna del repartidor (desde 0). Siempre parte en una calle.

Retorna una matriz de enteros del mismo tamaño que `mapa`, donde cada celda tiene la **cantidad mínima de pasos** para llegar desde `(x, y)`:

- `0` en la posición del repartidor.
- `-1` en los edificios y en las calles a las que **no se puede llegar**.

### `pedidos_en_rango(mapa, x, y, pedidos, maximo)`
`pedidos` es un diccionario `{"id_pedido": [fila, columna], ...}`.

Retorna una **lista ordenada alfabéticamente** con los ids de los pedidos a los que el repartidor puede llegar en **a lo más** `maximo` pasos (usa `distancias_desde`). Un pedido inalcanzable nunca está en rango.

## Restricciones

- `1 <= filas <= 50`, `1 <= columnas <= 50`. La matriz **no** es necesariamente cuadrada.
- `maximo >= 0`.

## Ejemplos

**Ejemplo 1: barrio sin edificios**

```python
distancias_desde([[".", ".", "."],
                  [".", ".", "."],
                  [".", ".", "."]], 0, 0)
# → [[0, 1, 2],
#    [1, 2, 3],
#    [2, 3, 4]]
```

**Ejemplo 2: con edificios**

```python
distancias_desde([[".", ".", "#"],
                  ["#", ".", "."],
                  [".", ".", "."]], 0, 0)
# → [[0, 1, -1],
#    [-1, 2, 3],
#    [4, 3, 4]]
```

Para llegar a `(2, 0)` hay que bajar por la columna 1 y doblar: 4 pasos.

**Ejemplo 3: calles inalcanzables**

```python
distancias_desde([[".", "#", "."],
                  [".", "#", "."]], 0, 0)
# → [[0, -1, -1],
#    [1, -1, -1]]
```

La columna 2 es calle, pero el edificio la separa: queda en `-1`.

**Ejemplo 4**

```python
mapa = [[".", ".", "#"],
        ["#", ".", "."],
        [".", ".", "."]]
pedidos_en_rango(mapa, 0, 0, {"P3": [2, 2], "P1": [1, 1], "P2": [0, 1]}, 2)
# → ["P1", "P2"]
```

`P2` está a 1 paso, `P1` a 2 y `P3` a 4.

Hay 10 tests.
