def tarjetas_con_k_viajes(viajes, k):
    if len(viajes) == 0:
        return []
    conteo = {}
    for viaje in viajes:
        tarjeta = viaje["tarjeta"]
        conteo[tarjeta] = conteo.get(tarjeta, 0) + 1
    candidatas = []
    for viaje in viajes:
        if conteo[viaje["tarjeta"]] == k:
            candidatas.append(viaje["tarjeta"])
    resultado = []
    for i in range(len(candidatas)):
        actual = candidatas[i]
        if actual not in resultado:
            resultado.append(actual)
    resultado.sort()
    return resultado
