import pandas as pd

import simulacion
import estadisticas
import graficas


# Configurar los parámetros generales de la simulación
tiempo_simulacion = 480
numero_replicas = 10
semilla = 42


# Guardar los resultados de todas las réplicas
resultados_replicas = []

# Guardar los análisis de cada réplica para compararlos después
analisis_cajeros = []
analisis_tipos = []
analisis_utilizacion = []


# Ejecutar las diez réplicas de la simulación
for replica in range(1, numero_replicas + 1):

    # Cambiar la semilla para que cada réplica tenga resultados independientes
    resultados = simulacion.simular_replicacion(
        tiempo_simulacion,
        semilla + replica - 1
    )

    resultados_replicas.append(resultados)

    # Analizar los resultados de los cajeros en esta réplica
    resumen_cajeros = estadisticas.resumen_cajeros(resultados)
    resumen_cajeros["replica"] = replica
    analisis_cajeros.append(resumen_cajeros)

    # Analizar los tipos de usuarios de esta réplica
    resumen_usuarios = estadisticas.resumen_tipos(resultados)
    resumen_usuarios["replica"] = replica
    analisis_tipos.append(resumen_usuarios)

    # Calcular la utilización de cada cajero
    resumen_utilizacion = estadisticas.calcular_utilizacion(
        resultados,
        tiempo_simulacion
    )
    resumen_utilizacion["replica"] = replica
    analisis_utilizacion.append(resumen_utilizacion)

    print(f"Réplica {replica} finalizada: {len(resultados)} usuarios")


# Unir los análisis de las diez réplicas en tablas completas
datos_cajeros = pd.concat(analisis_cajeros, ignore_index=True)
datos_tipos = pd.concat(analisis_tipos, ignore_index=True)
datos_utilizacion = pd.concat(analisis_utilizacion, ignore_index=True)


# Mostrar el resumen general de la simulación
print("\n" + "=" * 55)
print("RESULTADOS GENERALES DE LA SIMULACIÓN")
print("=" * 55)

total_usuarios = sum(len(replica) for replica in resultados_replicas)

print(f"Réplicas ejecutadas: {numero_replicas}")
print(f"Tiempo de cada réplica: {tiempo_simulacion} minutos")
print(f"Total de usuarios registrados: {total_usuarios}")
print(f"Promedio de usuarios por réplica: {total_usuarios / numero_replicas:.2f}")


# Mostrar el análisis promedio de los tres cajeros
print("\nRESUMEN ESTADÍSTICO POR CAJERO")

resumen_final_cajeros = datos_cajeros.groupby("cajero").agg(
    usuarios_promedio=("usuarios_atendidos", "mean"),
    servicio_promedio=("tiempo_promedio", "mean"),
    espera_promedio=("espera_promedio", "mean"),
    desviacion_promedio=("desviacion_estandar", "mean"),
    tiempo_minimo=("tiempo_minimo", "mean"),
    tiempo_maximo=("tiempo_maximo", "mean")
).reset_index()

print(resumen_final_cajeros.round(2).to_string(index=False))


# Calcular intervalos de confianza usando los promedios de cada réplica
print("\nINTERVALOS DE CONFIANZA DEL 95 %")

for cajero in range(1, 4):

    datos = datos_cajeros[datos_cajeros["cajero"] == cajero]

    inferior, superior = estadisticas.intervalo_confianza_media(
        datos["tiempo_promedio"]
    )

    print(
        f"Cajero {cajero} - Tiempo de atención: "
        f"{datos['tiempo_promedio'].mean():.2f} minutos "
        f"(IC 95 %: {inferior:.2f} - {superior:.2f})"
    )


# Mostrar la cantidad y el porcentaje de cada tipo de usuario
print("\nRESUMEN DE TIPOS DE USUARIOS")

resumen_final_tipos = datos_tipos.groupby("tipo").agg(
    cantidad_promedio=("cantidad", "mean"),
    porcentaje_promedio=("porcentaje_observado", "mean"),
    servicio_promedio=("servicio_promedio", "mean"),
    espera_promedio=("espera_promedio", "mean")
).reset_index()

print(resumen_final_tipos.round(2).to_string(index=False))


# Mostrar la utilización promedio de cada cajero
print("\nUTILIZACIÓN DE LOS CAJEROS")

resumen_final_utilizacion = datos_utilizacion.groupby("cajero").agg(
    utilizacion_promedio=("utilizacion", "mean")
).reset_index()

print(resumen_final_utilizacion.round(2).to_string(index=False))


# Calcular el intervalo de confianza de la utilización de cada cajero
print("\nINTERVALOS DE CONFIANZA DE LA UTILIZACIÓN")

for cajero in range(1, 4):

    datos = datos_utilizacion[
        datos_utilizacion["cajero"] == cajero
    ]

    inferior, superior = estadisticas.intervalo_confianza_media(
        datos["utilizacion"]
    )

    print(
        f"Cajero {cajero}: "
        f"{datos['utilizacion'].mean():.2f}% "
        f"(IC 95 %: {inferior:.2f}% - {superior:.2f}%)"
    )

# Generar las gráficas para visualizar los resultados
print("\nGENERANDO GRÁFICAS...")

graficas.grafica_comparacion_cajeros(datos_cajeros)

graficas.grafica_utilizacion(datos_utilizacion)

graficas.grafica_tipos_usuarios(datos_tipos)

graficas.grafica_tiempos_servicio(resultados_replicas)

graficas.grafica_tiempos_espera(resultados_replicas)
graficas.grafica_tiempos_espera(resultados_replicas)

# Analizar el comportamiento de los tiempos de espera
graficas.grafica_periodo_transitorio(resultados_replicas)

print("\nTodas las gráficas fueron generadas correctamente.")

