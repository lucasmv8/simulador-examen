# Multas de la biblioteca

La biblioteca municipal registra cada préstamo como un diccionario:

```python
{"socio": " Ana Pérez ", "libro": "Rayuela", "fecha_limite": "2024-05-10", "devuelto": "no"}
```

- `socio`: nombre del socio. Puede venir con espacios al inicio o al final.
- `fecha_limite`: string `"AAAA-MM-DD"` con el último día para devolver el libro.
- `devuelto`: `"si"` o `"no"`.

Los préstamos **no devueltos** cuya fecha límite ya pasó pagan **500 pesos por cada día de atraso**. Los días de atraso son la diferencia en días entre hoy y la fecha límite; si el libro vence hoy o en el futuro, no hay multa.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de las funciones.

## Funciones

### `calcular_multas(prestamos, fecha_hoy)`

- `prestamos`: lista de diccionarios como el de arriba.
- `fecha_hoy`: string `"AAAA-MM-DD"`.

Retorna un diccionario `{socio: multa_total}` donde:

- El nombre del socio va **sin espacios** al inicio ni al final.
- Si un socio tiene varios préstamos atrasados, sus multas se **suman**.
- Solo aparecen los socios con multa mayor a 0.

### `socio_con_mayor_multa(multas)`

Recibe un diccionario como el que retorna `calcular_multas` y retorna el **nombre** del socio con la multa más alta. Si hay empate, el primero en **orden alfabético**. Si el diccionario está vacío, retorna `None`.

## Restricciones

- `0 <= len(prestamos) <= 1000`.
- Todas las fechas son válidas y tienen el formato `"AAAA-MM-DD"`.
- Puedes usar `datetime.strptime(texto, "%Y-%m-%d")`; restar dos `datetime` da un `timedelta`, y su atributo `.days` es la diferencia en días.

## Ejemplos

**Ejemplo 1**

```python
prestamos = [
    {"socio": " Ana Pérez ", "libro": "Rayuela", "fecha_limite": "2024-05-10", "devuelto": "no"},
    {"socio": "Ana Pérez", "libro": "Ficciones", "fecha_limite": "2024-05-13", "devuelto": "no"},
    {"socio": "Luis Soto", "libro": "Martín Rivas", "fecha_limite": "2024-05-01", "devuelto": "si"},
    {"socio": "Marta Rojas", "libro": "Subterra", "fecha_limite": "2024-05-20", "devuelto": "no"},
]
calcular_multas(prestamos, "2024-05-15")
# → {"Ana Pérez": 3500}
```

Ana tiene 5 días de atraso en Rayuela y 2 en Ficciones: (5 + 2) × 500 = 3500. Luis ya devolvió su libro y el de Marta todavía no vence.

**Ejemplo 2**

```python
socio_con_mayor_multa({"Ana Pérez": 1500, "Luis Soto": 4000, "Marta Rojas": 500})
# → "Luis Soto"
```

**Ejemplo 3: empate**

```python
socio_con_mayor_multa({"Luis Soto": 3000, "Ana Pérez": 3000})
# → "Ana Pérez"
```

**Ejemplo 4**

```python
socio_con_mayor_multa({})
# → None
```

Hay 10 tests.
