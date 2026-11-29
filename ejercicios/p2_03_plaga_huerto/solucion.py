DIRECCIONES = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def contar_vecinas_con_plaga(huerto, fila, columna):
    num_filas = len(huerto)
    num_columnas = len(huerto[0])
    total = 0
    for df, dc in DIRECCIONES:
        f = fila + df
        c = columna + dc
        if 0 <= f < num_filas and 0 <= c < num_columnas:
            if huerto[f][c] == "P":
                total += 1
    return total


def avanzar_un_dia(huerto):
    num_filas = len(huerto)
    num_columnas = len(huerto[0])
    nuevo = [fila[:] for fila in huerto]
    for f in range(num_filas):
        for c in range(num_columnas):
            if huerto[f][c] == "S" and contar_vecinas_con_plaga(huerto, f, c) >= 2:
                nuevo[f][c] = "P"
    return nuevo


def simular(huerto, dias):
    actual = [fila[:] for fila in huerto]
    for _ in range(dias):
        actual = avanzar_un_dia(actual)
    con_plaga = 0
    sanas = 0
    for fila in actual:
        for celda in fila:
            if celda == "P":
                con_plaga += 1
            elif celda == "S":
                sanas += 1
    return {"huerto": actual, "con_plaga": con_plaga, "sanas": sanas}
