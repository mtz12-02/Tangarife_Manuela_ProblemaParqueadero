import pandas as pd
from scipy import stats


# Cargar los resultados del diagnóstico
datos = pd.read_csv(
    "resultados/datos_diagnostico_transitorio.csv"
)


# Definir el período de calentamiento provisional
periodo_calentamiento = 1200


# Conservar únicamente los usuarios que llegaron después del corte
datos_estables = datos[
    datos["llegada"] >= periodo_calentamiento
].copy()


# Calcular las estadísticas por cada réplica
resultados_replicas = []

for replica, grupo in datos_estables.groupby("replica"):

    resultados_replicas.append({
        "replica": replica,
        "usuarios": len(grupo),
        "espera_promedio": grupo["tiempo_espera"].mean(),
        "servicio_promedio": grupo["tiempo_servicio"].mean(),
        "sistema_promedio": grupo["tiempo_sistema"].mean(),
        "espera_mayor_5": (
            grupo["tiempo_espera"] > 5
        ).mean() * 100
    })


# Organizar los resultados en una tabla
resumen = pd.DataFrame(resultados_replicas)


# Calcular el intervalo de confianza del 95 % entre réplicas
def calcular_intervalo_confianza(valores):

    promedio = valores.mean()
    desviacion = valores.std(ddof=1)
    cantidad = len(valores)

    error = stats.t.ppf(
        0.975,
        cantidad - 1
    ) * desviacion / (cantidad ** 0.5)

    return promedio - error, promedio + error


# Preparar el resumen general
metricas = [
    "usuarios",
    "espera_promedio",
    "servicio_promedio",
    "sistema_promedio",
    "espera_mayor_5"
]

resumen_general = []

for metrica in metricas:

    valores = resumen[metrica]

    inferior, superior = calcular_intervalo_confianza(
        valores
    )

    resumen_general.append({
        "metrica": metrica,
        "promedio": valores.mean(),
        "desviacion": valores.std(ddof=1),
        "minimo": valores.min(),
        "maximo": valores.max(),
        "IC_95_inferior": inferior,
        "IC_95_superior": superior
    })


# Mostrar los resultados por réplica
print("\nRESULTADOS DESPUÉS DEL PERÍODO DE CALENTAMIENTO")
print("=" * 75)
print(resumen.round(3).to_string(index=False))


# Mostrar el resumen general
print("\nRESUMEN GENERAL E INTERVALOS DE CONFIANZA DEL 95 %")
print("=" * 95)
print(
    pd.DataFrame(resumen_general)
    .round(3)
    .to_string(index=False)
)


# Guardar los resultados para utilizarlos posteriormente
resumen.to_csv(
    "resultados/estadisticas_por_replica_estado_estable.csv",
    index=False
)

pd.DataFrame(resumen_general).to_csv(
    "resultados/resumen_estado_estable.csv",
    index=False
)


print("\nAnálisis del estado estable finalizado.")
print("Los resultados se guardaron en la carpeta resultados.")
