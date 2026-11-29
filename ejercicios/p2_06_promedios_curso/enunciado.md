# Promedios del curso

Un profesor exportó las notas de su curso como una lista de diccionarios, **una fila por nota**:

```python
[{"alumno": " Sofía Rojas", "nota": "5.5"},
 {"alumno": "Sofía Rojas  ", "nota": "6.5"},
 {"alumno": "Diego Soto", "nota": "3.5"}]
```

- Un alumno puede tener **varias filas**.
- El nombre puede venir con espacios al inicio o al final: `" Sofía Rojas"` y `"Sofía Rojas  "` son la misma persona.
- La nota viene como **string**.

El código base debería resolver el problema, pero tiene errores de **lógica**. Arréglalo sin cambiar el nombre ni la firma de la función.

## Función

### `resumen_curso(notas)`

Para cada alumno (nombre sin espacios al inicio ni al final):

- `promedio = round(suma_de_sus_notas / cantidad_de_sus_notas, 1)`
- `estado = "aprobado"` si `promedio >= 4.0`; si no, `"reprobado"`.

Retorna:

```python
{
    "alumnos": {nombre: {"promedio": float, "estado": str}, ...},
    "resumen": {
        "aprobados": int,
        "reprobados": int,
        "pct_aprobacion": round(aprobados / cantidad_de_alumnos * 100, 2),
    },
}
```

Si `notas` está vacía, retorna `{"alumnos": {}, "resumen": {"aprobados": 0, "reprobados": 0, "pct_aprobacion": 0.0}}`.

## Restricciones

- Cada nota está entre `"1.0"` y `"7.0"`.
- `0 <= len(notas) <= 1000`.

## Ejemplos

**Ejemplo 1**

```python
resumen_curso([{"alumno": " Sofía Rojas", "nota": "5.5"},
               {"alumno": "Sofía Rojas  ", "nota": "6.5"},
               {"alumno": "Diego Soto", "nota": "3.5"}])
# → {"alumnos": {"Sofía Rojas": {"promedio": 6.0, "estado": "aprobado"},
#                "Diego Soto": {"promedio": 3.5, "estado": "reprobado"}},
#    "resumen": {"aprobados": 1, "reprobados": 1, "pct_aprobacion": 50.0}}
```

Hay 3 filas pero 2 alumnos: el porcentaje es 1 de 2.

**Ejemplo 2: el 4.0 aprueba**

```python
resumen_curso([{"alumno": "Tomás Lagos", "nota": "3.5"},
               {"alumno": "Tomás Lagos", "nota": "4.5"}])
# → {"alumnos": {"Tomás Lagos": {"promedio": 4.0, "estado": "aprobado"}},
#    "resumen": {"aprobados": 1, "reprobados": 0, "pct_aprobacion": 100.0}}
```

**Ejemplo 3**

```python
resumen_curso([])
# → {"alumnos": {}, "resumen": {"aprobados": 0, "reprobados": 0, "pct_aprobacion": 0.0}}
```

Hay 10 tests.
