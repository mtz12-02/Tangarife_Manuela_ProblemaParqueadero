import pandas as pd


# Cargar los resultados de las diez réplicas
datos = pd.read_csv(
    "resultados/datos_diagnostico_transitorio.csv"
)


# Definir los minutos en los que vamos a comparar los resultados
puntos_revision = [
    600, 1200, 1800, 2400,
    3000, 3600, 4200, 4800
]

resultados = []


# Analizar el promedio acumulado de espera de cada réplica
for replica, grupo in datos.groupby("replica"):

    # Ordenar los usuarios según su momento de llegada
    grupo = grupo.sort_values("llegada")

    for minuto in puntos_revision:

        # Seleccionar los usuarios que llegaron hasta ese momento
        usuarios = grupo[grupo["llegada"] <= minuto]

        # Calcular el promedio acumulado de espera
        promedio = usuarios["tiempo_espera"].mean()

        resultados.append({
            "replica": replica,
            "minuto": minuto,
            "espera_acumulada": promedio
        })


# Organizar los resultados en una tabla
resumen = pd.DataFrame(resultados)


# Comparar los resultados de las diez réplicas
comparacion = resumen.groupby("minuto").agg(
    espera_promedio=("espera_acumulada", "mean"),
    desviacion=("espera_acumulada", "std"),
    minimo=("espera_acumulada", "min"),
    maximo=("espera_acumulada", "max")
).reset_index()


# Mostrar la evolución del promedio acumulado
print("\nEVOLUCIÓN DEL PROMEDIO ACUMULADO DE ESPERA")
print("=" * 70)
print(comparacion.round(3).to_string(index=False))


# Calcular los cambios entre los puntos de revisión
comparacion["cambio"] = (
    comparacion["espera_promedio"].diff().abs()
)


print("\nCAMBIOS ENTRE INTERVALOS DE REVISIÓN")
print("=" * 70)

print(
    comparacion[
        ["minuto", "espera_promedio", "cambio"]
    ].round(3).to_string(index=False)
)


# Guardar la comparación para consultarla posteriormente
comparacion.to_csv(
    "resultados/analisis_convergencia.csv",
    index=False
)

print("\nAnálisis guardado correctamente.")
