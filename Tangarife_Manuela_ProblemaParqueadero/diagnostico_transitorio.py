import os
import pandas as pd

import simulacion
import graficas


# Configurar los parámetros del diagnóstico
tiempo_simulacion = 4800
numero_replicas = 10
semilla = 42

# Definir dónde se guardarán los resultados
os.makedirs("resultados", exist_ok=True)

archivo_datos = os.path.join(
    "resultados",
    "datos_diagnostico_transitorio.csv"
)


# Ejecutar nuevamente las diez réplicas con los parámetros actuales
print("=" * 55)
print("EJECUCIÓN DEL DIAGNÓSTICO TRANSITORIO")
print("=" * 55)

resultados_replicas = []

for replica in range(1, numero_replicas + 1):

    resultados = simulacion.simular_replicacion(
        tiempo_simulacion,
        semilla + replica - 1
    )

    # Identificar a qué réplica pertenece cada usuario
    for usuario in resultados:
        usuario["replica"] = replica

    resultados_replicas.append(resultados)

    print(
        f"Réplica {replica} finalizada: "
        f"{len(resultados)} usuarios"
    )


# Unir los registros de todas las réplicas
datos_completos = pd.DataFrame([
    usuario
    for replica in resultados_replicas
    for usuario in replica
])


# Guardar los resultados nuevos y reemplazar el CSV anterior
datos_completos.to_csv(
    archivo_datos,
    index=False
)

print("\nLos resultados actualizados se guardaron correctamente.")


# Recuperar los registros separados por réplica
resultados_replicas = []

for numero_replica, grupo in datos_completos.groupby("replica"):

    # Retirar la columna auxiliar antes de recuperar los registros
    registros = grupo.drop(columns=["replica"]).to_dict(
        orient="records"
    )

    resultados_replicas.append(registros)


# Generar la gráfica del comportamiento por intervalos
print("\nGenerando gráfica del período transitorio...")

graficas.grafica_periodo_transitorio(
    resultados_replicas,
    tiempo_simulacion,
    intervalo=30,
    nombre_archivo="06_diagnostico_periodo_transitorio.png"
)


# Generar la gráfica del promedio acumulado
print("\nGenerando la gráfica del promedio acumulado...")

graficas.grafica_promedio_acumulado(
    resultados_replicas,
    tiempo_simulacion,
    intervalo=30
)


print("\nAnálisis del diagnóstico finalizado correctamente.")
print(f"Total de usuarios registrados: {len(datos_completos)}")
print(f"Archivo de datos: {archivo_datos}")
print(
    f"Intervalo promedio de llegadas: "
    f"{simulacion.intervalo_promedio_llegadas:.2f} minutos"
)
