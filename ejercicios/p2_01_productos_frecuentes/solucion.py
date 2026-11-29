def productos_frecuentes(ventas, minimo):
    conteo = {}
    for venta in ventas:
        producto = venta.strip().lower()
        conteo[producto] = conteo.get(producto, 0) + 1
    seleccionados = []
    for producto, cantidad in conteo.items():
        if cantidad >= minimo:
            seleccionados.append((producto, cantidad))
    ordenados = sorted(seleccionados, key=lambda par: (-par[1], par[0]))
    resultado = []
    for producto, cantidad in ordenados:
        resultado.append(producto)
    return resultado
