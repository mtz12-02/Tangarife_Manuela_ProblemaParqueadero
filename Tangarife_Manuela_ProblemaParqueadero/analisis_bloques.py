import pandas as pd
from scipy import stats

# Cargar los datos de las diez réplicas
datos = pd.read_csv(
    "resultados/datos_diagnostico_transitorio.csv"
)


# Configurar el análisis
periodo_calentamiento = 1200
duracion_bloque = 300
tiempo_final = 4800

resultados = []


# Analizar cada réplica por separado
for replica, grupo in datos.groupby("replica"):

    # Ordenar los usuarios por su hora de llegada
    grupo = grupo.sort_values("llegada")

    # Revisar cada bloque después del período de calentamiento
    for inicio in range(
        periodo_calentamiento,
        tiempo_final,
        duracion_bloque
    ):

        fin = min(
            inicio + duracion_bloque,
            tiempo_final
        )

        # Seleccionar los usuarios que llegaron durante este bloque
        usuarios = grupo[
            (grupo["llegada"] >= inicio) &
            (grupo["llegada"] < fin)
        ]

        # Calcular el promedio de espera de esos usuarios
        espera_promedio = usuarios["tiempo_espera"].mean()

        # Calcular el promedio de servicio
        servicio_promedio = usuarios["tiempo_servicio"].mean()

        # Calcular el porcentaje que esperó más de cinco minutos
        porcentaje_mayor_5 = (
            usuarios["tiempo_espera"] > 5
        ).mean() * 100

        # Calcular cuánto tiempo estuvo ocupada la fila
        # por usuarios que todavía no habían comenzado su atención
        tiempo_ocupado_cola = 0

        for _, usuario in grupo.iterrows():

            # Identificar el tiempo durante el cual este usuario esperó
            inicio_espera = usuario["llegada"]
            fin_espera = usuario["inicio_atencion"]

            # Calcular cuánto de esa espera coincide con el bloque
            tiempo_superpuesto = max(
                0,
                min(fin_espera, fin) -
                max(inicio_espera, inicio)
            )

            tiempo_ocupado_cola += tiempo_superpuesto

        # Obtener la longitud promedio temporal de la fila
        longitud_promedio_cola = (
            tiempo_ocupado_cola / (fin - inicio)
        )

        resultados.append({
            "replica": replica,
            "inicio_bloque": inicio,
            "fin_bloque": fin,
            "usuarios": len(usuarios),
            "espera_promedio": espera_promedio,
            "servicio_promedio": servicio_promedio,
            "porcentaje_mayor_5": porcentaje_mayor_5,
            "longitud_promedio_cola": longitud_promedio_cola
        })


# Organizar todos los resultados
detalle = pd.DataFrame(resultados)


# Calcular el promedio y la variabilidad de las diez réplicas
resumen = detalle.groupby(
    ["inicio_bloque", "fin_bloque"]
).agg(
    usuarios_promedio=("usuarios", "mean"),
    espera_promedio=("espera_promedio", "mean"),
    desviacion_espera=("espera_promedio", "std"),
    servicio_promedio=("servicio_promedio", "mean"),
    porcentaje_mayor_5=("porcentaje_mayor_5", "mean"),
    longitud_promedio_cola=("longitud_promedio_cola", "mean")
).reset_index()

# Calcular intervalos de confianza del 95 % por bloque
metricas = [
    "espera_promedio",
    "porcentaje_mayor_5",
    "longitud_promedio_cola"
]

for metrica in metricas:

    # Obtener la variabilidad entre las diez réplicas
    dispersion = detalle.groupby(
        ["inicio_bloque", "fin_bloque"]
    )[metrica].agg(["std", "count"]).reset_index()

    # Calcular el margen de error de cada bloque
    margen = (
        stats.t.ppf(0.975, dispersion["count"] - 1)
        * dispersion["std"]
        / (dispersion["count"] ** 0.5)
    )

    # Incorporar los límites del intervalo al resumen
    resumen[f"{metrica}_inferior"] = (
        resumen[metrica] - margen
    )

    resumen[f"{metrica}_superior"] = (
        resumen[metrica] + margen
    )


# Mostrar los resultados
print("\nANÁLISIS DEL SISTEMA POR BLOQUES DE 300 MINUTOS")
print("=" * 105)

print(resumen.round(3).to_string(index=False))

# Mostrar los resultados
print("\nANÁLISIS DEL SISTEMA POR BLOQUES DE 300 MINUTOS")
print("=" * 105)

print(resumen.round(3).to_string(index=False))


# Guardar los resultados detallados y el resumen
detalle.to_csv(
    "resultados/detalle_analisis_bloques.csv",
    index=False
)

resumen.to_csv(
    "resultados/resumen_analisis_bloques.csv",
    index=False
)


print("\nAnálisis por bloques finalizado correctamente.")
print("Los archivos se guardaron en la carpeta resultados.")


# Comprobar si las métricas presentan una tendencia temporal
print("\nANÁLISIS DE TENDENCIA ENTRE BLOQUES")
print("=" * 75)

metricas_tendencia = [
    "espera_promedio",
    "longitud_promedio_cola",
    "porcentaje_mayor_5"
]

for metrica in metricas_tendencia:

    pendientes = []

    # Calcular una pendiente para cada réplica
    for replica, grupo in detalle.groupby("replica"):

        grupo = grupo.sort_values("inicio_bloque")

        # Usar el número del bloque como referencia temporal
        x = range(len(grupo))
        y = grupo[metrica].values

        pendiente = stats.linregress(x, y).slope

        pendientes.append(pendiente)

    # Comparar las pendientes de las diez réplicas
    pendientes = pd.Series(pendientes)

    promedio = pendientes.mean()
    desviacion = pendientes.std(ddof=1)

    prueba = stats.ttest_1samp(
        pendientes,
        popmean=0
    )

    margen = (
        stats.t.ppf(0.975, len(pendientes) - 1)
        * desviacion
        / (len(pendientes) ** 0.5)
    )

    print(f"\nMétrica: {metrica}")
    print(f"Pendiente promedio: {promedio:.5f}")
    print(
        f"Intervalo de confianza 95 %: "
        f"[{promedio - margen:.5f}, "
        f"{promedio + margen:.5f}]"
    )
    print(f"Valor p: {prueba.pvalue:.4f}")

    if prueba.pvalue < 0.05:
        print("Resultado: se detecta una tendencia lineal significativa.")
    else:
        print("Resultado: no se detecta una tendencia lineal significativa.")

