DIRECCIONES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def distancias_desde(mapa, x, y):
    filas = len(mapa)
    columnas = len(mapa[0])
    distancia = [[-1] * columnas for _ in range(filas)]
    distancia[x][y] = 0
    pendientes = [(x, y)]
    while pendientes:
        fila, columna = pendientes.pop(0)
        for df, dc in DIRECCIONES:
            f = fila + df
            c = columna + dc
            if 0 <= f < filas and 0 <= c < columnas:
                if mapa[f][c] == "." and distancia[f][c] == -1:
                    distancia[f][c] = distancia[fila][columna] + 1
                    pendientes.append((f, c))
    return distancia


def pedidos_en_rango(mapa, x, y, pedidos, maximo):
    distancia = distancias_desde(mapa, x, y)
    resultado = []
    for pedido, posicion in pedidos.items():
        d = distancia[posicion[0]][posicion[1]]
        if 0 <= d <= maximo:
            resultado.append(pedido)
    return sorted(resultado)
