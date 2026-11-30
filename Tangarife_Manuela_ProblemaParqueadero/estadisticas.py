import numpy as np
import pandas as pd
from scipy import stats


# Analizar los tiempos de atención y espera de cada cajero
def resumen_cajeros(resultados):
    # Convertir los registros en una tabla para facilitar los cálculos
    datos = pd.DataFrame(resultados)

    # Preparar los resultados de los tres cajeros
    resumen = []

    for cajero in range(1, 4):
        # Filtrar los usuarios que fueron atendidos por este cajero
        usuarios = datos[datos["cajero"] == cajero]

        # Calcular las estadísticas de los tiempos de atención
        resumen.append({
            "cajero": cajero,
            "usuarios_atendidos": len(usuarios),
            "tiempo_promedio": usuarios["tiempo_servicio"].mean(),
            "desviacion_estandar": usuarios["tiempo_servicio"].std(),
            "tiempo_minimo": usuarios["tiempo_servicio"].min(),
            "tiempo_maximo": usuarios["tiempo_servicio"].max(),
            "espera_promedio": usuarios["tiempo_espera"].mean()
        })

    return pd.DataFrame(resumen)


# Analizar cuántos usuarios llegaron de cada tipo
def resumen_tipos(resultados):
    # Organizar los registros en una tabla
    datos = pd.DataFrame(resultados)

    # Agrupar los usuarios según su categoría
    resumen = datos.groupby("tipo").agg(
        cantidad=("usuario", "count"),
        servicio_promedio=("tiempo_servicio", "mean"),
        espera_promedio=("tiempo_espera", "mean"),
        tiempo_sistema_promedio=("tiempo_sistema", "mean")
    ).reset_index()

    # Calcular qué porcentaje representa cada tipo de usuario
    total_usuarios = len(datos)
    resumen["porcentaje_observado"] = (
        resumen["cantidad"] / total_usuarios * 100
    )

    return resumen


# Calcular la utilización de cada cajero durante la jornada
def calcular_utilizacion(resultados, tiempo_simulacion):
    datos = pd.DataFrame(resultados)

    utilizacion = []

    for cajero in range(1, 4):
        # Consultar los usuarios asignados a este cajero
        usuarios = datos[datos["cajero"] == cajero]

        # Sumar solamente el tiempo de atención que ocurre dentro
        # de los minutos que estamos simulando
        tiempo_ocupado = sum(
            max(
                0,
                min(fin, tiempo_simulacion) - inicio
            )
            for inicio, fin in zip(
                usuarios["inicio_atencion"],
                usuarios["fin_atencion"]
            )
        )

        # Comparar el tiempo ocupado con el tiempo total de la jornada
        porcentaje_utilizacion = (
            tiempo_ocupado / tiempo_simulacion
        ) * 100

        utilizacion.append({
            "cajero": cajero,
            "tiempo_ocupado": tiempo_ocupado,
            "utilizacion": porcentaje_utilizacion
        })

    return pd.DataFrame(utilizacion)


# Calcular un intervalo de confianza del 95 % para una media
def intervalo_confianza_media(valores, confianza=0.95):
    # Convertir los resultados en un arreglo numérico
    valores = np.array(valores, dtype=float)

    # Ignorar los valores que no sean números válidos
    valores = valores[~np.isnan(valores)]

    # Necesitamos al menos dos observaciones para calcular el intervalo
    if len(valores) < 2:
        return np.nan, np.nan

    # Calcular la media y el error estándar
    media = np.mean(valores)
    error_estandar = stats.sem(valores)

    # Obtener el valor crítico de la distribución t de Student
    valor_critico = stats.t.ppf(
        (1 + confianza) / 2,
        df=len(valores) - 1
    )

    # Calcular los límites inferior y superior
    margen_error = valor_critico * error_estandar

    limite_inferior = media - margen_error
    limite_superior = media + margen_error

    return limite_inferior, limite_superior
