def resumen_curso(notas):
    sumas = {}
    cantidades = {}
    for fila in notas:
        alumno = fila["alumno"].strip()
        nota = float(fila["nota"])
        if alumno not in sumas:
            sumas[alumno] = 0
            cantidades[alumno] = 0
        sumas[alumno] += nota
        cantidades[alumno] += 1

    alumnos = {}
    aprobados = 0
    reprobados = 0
    for alumno in sumas:
        promedio = round(sumas[alumno] / cantidades[alumno], 1)
        if promedio >= 4.0:
            estado = "aprobado"
            aprobados += 1
        else:
            estado = "reprobado"
            reprobados += 1
        alumnos[alumno] = {"promedio": promedio, "estado": estado}

    if len(alumnos) == 0:
        pct_aprobacion = 0.0
    else:
        pct_aprobacion = round(aprobados / len(alumnos) * 100, 2)

    return {
        "alumnos": alumnos,
        "resumen": {"aprobados": aprobados, "reprobados": reprobados, "pct_aprobacion": pct_aprobacion},
    }
