# Productos más vendidos

Una librería registra cada venta como un string con el nombre del producto. Las cajeras escriben a mano, así que el mismo producto puede venir con mayúsculas o espacios distintos: `" Cuaderno"`, `"cuaderno "` y `"CUADERNO"` son el mismo producto.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de la función.

## Función

### `productos_frecuentes(ventas, minimo)`

- `ventas`: lista de strings, uno por venta.
- `minimo`: entero positivo.

Debe:

1. **Normalizar** cada nombre: sin espacios al inicio ni al final y en minúsculas.
2. **Contar** cuántas veces se vendió cada producto normalizado.
3. Quedarse con los productos que se vendieron **al menos** `minimo` veces.
4. Retornar una lista con los nombres normalizados, ordenada por **cantidad de mayor a menor**. Si dos productos tienen la misma cantidad, van en **orden alfabético**.

Si la lista está vacía o ningún producto cumple, retorna `[]`.

## Restricciones

- `0 <= len(ventas) <= 1000`.
- `minimo >= 1`.
- Los nombres no traen tildes.

## Ejemplos

**Ejemplo 1**

```python
productos_frecuentes(["lapiz", "cuaderno", "lapiz", "goma", "cuaderno", "lapiz"], 2)
# → ["lapiz", "cuaderno"]
```

`lapiz` se vendió 3 veces, `cuaderno` 2 y `goma` 1. Con `minimo = 2` queda fuera `goma`.

**Ejemplo 2: normalización**

```python
productos_frecuentes([" Cuaderno", "cuaderno ", "CUADERNO", "Lapiz"], 1)
# → ["cuaderno", "lapiz"]
```

**Ejemplo 3: empate**

```python
productos_frecuentes(["tijeras", "goma", "regla", "goma", "tijeras", "regla"], 1)
# → ["goma", "regla", "tijeras"]
```

Los tres tienen 2 ventas, así que van en orden alfabético.

**Ejemplo 4**

```python
productos_frecuentes([], 1)
# → []
```

Hay 10 tests.
