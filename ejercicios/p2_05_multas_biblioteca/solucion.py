from datetime import datetime

MULTA_POR_DIA = 500


def calcular_multas(prestamos, fecha_hoy):
    hoy = datetime.strptime(fecha_hoy, "%Y-%m-%d")
    multas = {}
    for prestamo in prestamos:
        if prestamo["devuelto"] == "si":
            continue
        limite = datetime.strptime(prestamo["fecha_limite"], "%Y-%m-%d")
        dias = (hoy - limite).days
        if dias > 0:
            socio = prestamo["socio"].strip()
            multas[socio] = multas.get(socio, 0) + dias * MULTA_POR_DIA
    return multas


def socio_con_mayor_multa(multas):
    if len(multas) == 0:
        return None
    ordenados = sorted(multas.items(), key=lambda par: (-par[1], par[0]))
    return ordenados[0][0]
