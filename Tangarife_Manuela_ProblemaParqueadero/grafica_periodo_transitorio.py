import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# Cargar los resultados de las diez réplicas
datos = pd.read_csv(
    "resultados/datos_diagnostico_transitorio.csv"
)


# Definir los intervalos de tiempo de 300 minutos
duracion_bloque = 300

datos["bloque"] = (
    datos["llegada"] // duracion_bloque
) * duracion_bloque


# Calcular el tiempo promedio de espera en cada intervalo
espera_por_bloque = (
    datos.groupby("bloque")["tiempo_espera"]
    .mean()
    .reset_index()
)


# Ubicar cada punto en el centro de su intervalo
espera_por_bloque["minuto"] = (
    espera_por_bloque["bloque"] + duracion_bloque / 2
)


# Crear la gráfica
plt.figure(figsize=(10, 4.5))

plt.plot(
    espera_por_bloque["minuto"],
    espera_por_bloque["tiempo_espera"],
    marker="o",
    linewidth=2,
    markersize=5,
    label="Espera promedio"
)


# Marcar el final del periodo transitorio
plt.axvline(
    x=1200,
    color="red",
    linestyle="--",
    linewidth=1.5,
    label="Corte del periodo transitorio (1.200 min)"
)


# Diferenciar visualmente los dos periodos
plt.axvspan(
    0, 1200,
    alpha=0.10,
    color="gray",
    label="Periodo transitorio"
)


# Configurar títulos y ejes
plt.title(
    "Comportamiento del tiempo de espera durante la simulación"
)

plt.xlabel("Tiempo de simulación (minutos)")
plt.ylabel("Tiempo promedio de espera (minutos)")

plt.xlim(0, 4800)
plt.xticks(np.arange(0, 4801, 600))

plt.grid(alpha=0.25)
plt.legend(fontsize=8)
plt.tight_layout()


# Guardar la gráfica
plt.savefig(
    "resultados/13_periodo_transitorio.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Gráfica del periodo transitorio generada correctamente.")
