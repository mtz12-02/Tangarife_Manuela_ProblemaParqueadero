import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# Definir los colores que utilizaare en todas las gráficas
AZUL_OSCURO = "#20344A"
AZUL = "#527A9D"
DORADO = "#C5A46D"
VERDE = "#789B82"
VIOLETA = "#9382A8"
GRIS = "#64748B"
FONDO = "#F7F8FA"


# Configurar la apariencia general de las gráficas
def configurar_estilo():
    plt.rcParams.update({
        "figure.facecolor": FONDO,
        "axes.facecolor": "white",
        "axes.edgecolor": "#DCE2E8",
        "axes.labelcolor": AZUL_OSCURO,
        "text.color": AZUL_OSCURO,
        "xtick.color": GRIS,
        "ytick.color": GRIS,
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "legend.frameon": False,
        "grid.color": "#E8EDF2",
        "grid.linestyle": "--",
        "grid.alpha": 0.8,
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight"
    })


# Guardar cada gráfica en la carpeta de resultados
def guardar_grafica(nombre_archivo):
    # Crear la carpeta si todavía no existe
    os.makedirs("resultados", exist_ok=True)

    # Guardar la imagen con buena resolución
    ruta = os.path.join("resultados", nombre_archivo)
    plt.savefig(ruta, dpi=300, bbox_inches="tight")

    # Mostrar la gráfica en pantalla
    plt.show()

    # Cerrar la figura para liberar memoria
    plt.close()


# Comparar los tiempos promedio de atención y espera
def grafica_comparacion_cajeros(datos_cajeros):
    configurar_estilo()

    # Calcular el promedio de cada indicador entre las réplicas
    resumen = datos_cajeros.groupby("cajero").agg(
        atencion=("tiempo_promedio", "mean"),
        espera=("espera_promedio", "mean")
    ).reset_index()

    posiciones = np.arange(len(resumen))
    ancho = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    # Dibujar las barras de atención y espera
    barras_atencion = ax.bar(
        posiciones - ancho / 2,
        resumen["atencion"],
        ancho,
        label="Tiempo de atención",
        color=AZUL,
        edgecolor="white"
    )

    barras_espera = ax.bar(
        posiciones + ancho / 2,
        resumen["espera"],
        ancho,
        label="Tiempo de espera",
        color=DORADO,
        edgecolor="white"
    )

    # Mostrar los valores encima de cada barra
    ax.bar_label(barras_atencion, fmt="%.2f", padding=4)
    ax.bar_label(barras_espera, fmt="%.2f", padding=4)

    ax.set_title(
        "Comparación de tiempos por cajero",
        loc="left",
        pad=18
    )
    ax.set_ylabel("Tiempo promedio (minutos)")
    ax.set_xlabel("Cajeros")
    ax.set_xticks(posiciones)
    ax.set_xticklabels(
        [f"Cajero {c}" for c in resumen["cajero"]]
    )

    # Ubicar la leyenda debajo del título para evitar que choque con los valores
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2
    )

    # Dejar espacio suficiente en la parte superior
    ax.set_ylim(0, max(resumen["atencion"].max(),
                    resumen["espera"].max()) * 1.25)
    
    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica("01_comparacion_cajeros.png")


# Mostrar el porcentaje de utilización de cada cajero
def grafica_utilizacion(datos_utilizacion):
    configurar_estilo()

    # Calcular la utilización promedio de cada cajero
    resumen = datos_utilizacion.groupby("cajero")[
        "utilizacion"
    ].mean().reset_index()

    fig, ax = plt.subplots(figsize=(10, 6))

    # Dibujar una barra para cada cajero
    barras = ax.bar(
        [f"Cajero {c}" for c in resumen["cajero"]],
        resumen["utilizacion"],
        color=[AZUL, DORADO, VERDE],
        width=0.55,
        edgecolor="white"
    )

    # Mostrar los porcentajes encima de las barras
    ax.bar_label(
        barras,
        labels=[f"{v:.2f}%" for v in resumen["utilizacion"]],
        padding=5,
        fontsize=10
    )

    # Agregar una línea de referencia del 60 % de utilización
    ax.axhline(
        60,
        color=VIOLETA,
        linestyle="--",
        linewidth=1.5,
        label="Referencia del 60 %"
    )

    ax.set_title(
        "Nivel de utilización de los cajeros",
        loc="left",
        pad=18
    )
    ax.set_ylabel("Utilización (%)")
    ax.set_xlabel("Cajeros")
    ax.set_ylim(0, 100)

    ax.legend(loc="upper right")
    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica("02_utilizacion_cajeros.png")


# Comparar los porcentajes esperados y observados de usuarios
def grafica_tipos_usuarios(datos_tipos=None):
    configurar_estilo()

    # Cargar los resultados obtenidos durante el estado estable
    datos = pd.read_csv(
        "resultados/detalle_tipos_estado_estable.csv"
    )

    # Calcular el porcentaje promedio observado en las réplicas
    resumen = datos.groupby("tipo")[
        "porcentaje_participacion"
    ].mean().reset_index()

    # Definir los porcentajes establecidos para cada categoría
    porcentajes_esperados = {
        "Rapido": 25,
        "Normal": 20,
        "Lento": 27.5,
        "Muy lento": 27.5
    }

    resumen["esperado"] = resumen["tipo"].map(
        porcentajes_esperados
    )

    posiciones = np.arange(len(resumen))
    ancho = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    # Dibujar los porcentajes esperados y observados
    barras_esperadas = ax.bar(
        posiciones - ancho / 2,
        resumen["esperado"],
        ancho,
        label="Porcentaje esperado",
        color=AZUL
    )

    barras_observadas = ax.bar(
        posiciones + ancho / 2,
        resumen["porcentaje_participacion"],
        ancho,
        label="Porcentaje observado",
        color=DORADO
    )

    # Agregar los valores numéricos a las barras
    ax.bar_label(
        barras_esperadas,
        fmt="%.1f%%",
        padding=3
    )

    ax.bar_label(
        barras_observadas,
        fmt="%.2f%%",
        padding=3
    )

    ax.set_title(
        "Distribución de usuarios por categoría en estado estable",
        loc="left",
        pad=18
    )

    ax.set_ylabel("Participación (%)")
    ax.set_xlabel("Tipo de usuario")
    ax.set_xticks(posiciones)
    ax.set_xticklabels(resumen["tipo"])

    # Ubicar la leyenda debajo del título y centrada
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2
    )

    # Dar espacio para que los valores de las barras se vean completos
    ax.set_ylim(
        0,
        max(
            resumen["esperado"].max(),
            resumen["porcentaje_participacion"].max()
        ) * 1.25
    )

    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()

    guardar_grafica("03_distribucion_usuarios.png")


# Mostrar cómo se distribuyen los tiempos de servicio por categoría
def grafica_tiempos_servicio(resultados_replicas):
    configurar_estilo()

    # Unir los registros de todas las réplicas
    todos_los_usuarios = [
        usuario
        for replica in resultados_replicas
        for usuario in replica
    ]

    datos = pd.DataFrame(todos_los_usuarios)

    orden_tipos = ["Rapido", "Normal", "Lento", "Muy lento"]

    # Separar los tiempos de atención de cada categoría
    datos_por_tipo = [
        datos[datos["tipo"] == tipo]["tiempo_servicio"].values
        for tipo in orden_tipos
    ]

    fig, ax = plt.subplots(figsize=(10, 6))

    # Crear diagramas de caja para comparar la variabilidad
    cajas = ax.boxplot(
        datos_por_tipo,
        patch_artist=True,
        showmeans=True,
        meanprops={
            "marker": "D",
            "markerfacecolor": DORADO,
            "markeredgecolor": AZUL_OSCURO,
            "markersize": 6
        },
        medianprops={
            "color": AZUL_OSCURO,
            "linewidth": 2
        },
        whiskerprops={"color": GRIS},
        capprops={"color": GRIS},
        flierprops={
            "marker": "o",
            "markersize": 3,
            "markerfacecolor": VIOLETA,
            "markeredgecolor": "none",
            "alpha": 0.5
        }
    )

    # Aplicar un color diferente a cada categoría
    colores = [AZUL, VERDE, DORADO, VIOLETA]

    for caja, color in zip(cajas["boxes"], colores):
        caja.set_facecolor(color)
        caja.set_alpha(0.75)

    ax.set_title(
        "Distribución de los tiempos de atención",
        loc="left",
        pad=18
    )
    ax.set_ylabel("Tiempo de servicio (minutos)")
    ax.set_xlabel("Tipo de usuario")
    ax.set_xticks(range(1, len(orden_tipos) + 1))
    ax.set_xticklabels(orden_tipos)

    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica("04_distribucion_tiempos_servicio.png")


# Comparar los tiempos de espera de los tres cajeros
def grafica_tiempos_espera(resultados_replicas):
    configurar_estilo()

    # Unir los registros de todas las réplicas
    todos_los_usuarios = [
        usuario
        for replica in resultados_replicas
        for usuario in replica
    ]

    datos = pd.DataFrame(todos_los_usuarios)

    # Separar los tiempos de espera según el cajero asignado
    datos_por_cajero = [
        datos[datos["cajero"] == cajero]["tiempo_espera"].values
        for cajero in range(1, 4)
    ]

    fig, ax = plt.subplots(figsize=(10, 6))

    # Crear un diagrama de caja para cada cajero
    cajas = ax.boxplot(
        datos_por_cajero,
        patch_artist=True,
        showmeans=True,
        meanprops={
            "marker": "D",
            "markerfacecolor": DORADO,
            "markeredgecolor": AZUL_OSCURO,
            "markersize": 6
        },
        medianprops={
            "color": AZUL_OSCURO,
            "linewidth": 2
        },
        flierprops={
            "marker": "o",
            "markersize": 3,
            "markerfacecolor": VIOLETA,
            "markeredgecolor": "none",
            "alpha": 0.5
        }
    )

    # Mantener los mismos colores en las tres gráficas
    for caja, color in zip(cajas["boxes"], [AZUL, DORADO, VERDE]):
        caja.set_facecolor(color)
        caja.set_alpha(0.75)

    ax.set_title(
        "Distribución de los tiempos de espera",
        loc="left",
        pad=18
    )
    ax.set_ylabel("Tiempo de espera (minutos)")
    ax.set_xlabel("Cajeros")
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(["Cajero 1", "Cajero 2", "Cajero 3"])

    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica("05_distribucion_tiempos_espera.png")

# Analizar cómo cambian los tiempos de espera durante la simulación
def grafica_periodo_transitorio(
    resultados_replicas,
    tiempo_simulacion=480,
    intervalo=30,
    nombre_archivo="06_analisis_periodo_transitorio.png"
):
    configurar_estilo()

    # Reunir los usuarios registrados en todas las réplicas
    todos_los_usuarios = [
        usuario
        for replica in resultados_replicas
        for usuario in replica
    ]

    datos = pd.DataFrame(todos_los_usuarios)

    # Dividir la simulación en intervalos de tiempo
    datos["inicio_intervalo"] = (
        datos["llegada"] // intervalo
    ) * intervalo

    # Calcular el tiempo promedio de espera en cada intervalo
    resumen = datos.groupby("inicio_intervalo").agg(
        espera_promedio=("tiempo_espera", "mean"),
        usuarios=("usuario", "count")
    )

    # Incluir también los intervalos que no registraron usuarios
    intervalos = range(0, tiempo_simulacion, intervalo)
    resumen = resumen.reindex(intervalos)

    # Suavizar la tendencia usando un promedio móvil de tres intervalos
    resumen["promedio_movil"] = (
        resumen["espera_promedio"].rolling(
            window=3,
            min_periods=1
        ).mean()
    )

    # Ubicar cada punto en el centro de su intervalo
    minutos = resumen.index + intervalo / 2

    fig, ax = plt.subplots(figsize=(12, 6))

    # Mostrar el promedio de espera de cada intervalo
    ax.plot(
        minutos,
        resumen["espera_promedio"],
        color=AZUL,
        marker="o",
        markersize=4,
        linewidth=1.5,
        alpha=0.65,
        label="Espera promedio por intervalo"
    )

    # Mostrar la tendencia suavizada
    ax.plot(
        minutos,
        resumen["promedio_movil"],
        color=DORADO,
        marker="D",
        markersize=4,
        linewidth=2.5,
        label="Promedio móvil (3 intervalos)"
    )

    ax.set_title(
        "Comportamiento de los tiempos de espera durante la simulación",
        loc="left",
        pad=18
    )
    ax.set_xlabel("Tiempo de simulación (minutos)")
    ax.set_ylabel("Tiempo promedio de espera (minutos)")

    # Adaptar el eje horizontal a la duración de la simulación
    ax.set_xlim(0, tiempo_simulacion)
    ax.set_xticks(
        np.arange(0, tiempo_simulacion + 1, 300)
    )

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=2,
        columnspacing=2.5
    )

    fig.subplots_adjust(top=0.84)

    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica(nombre_archivo)

# Analizar la evolución del tiempo promedio de espera acumulado
def grafica_promedio_acumulado(
    resultados_replicas,
    tiempo_simulacion,
    intervalo=30
):
    configurar_estilo()

    # Guardar la evolución acumulada de cada réplica
    promedios_replicas = []

    for numero, replica in enumerate(resultados_replicas, start=1):

        # Organizar los usuarios de esta réplica en una tabla
        datos = pd.DataFrame(replica)

        # Identificar el intervalo en el que llegó cada usuario
        datos["fin_intervalo"] = (
            (datos["llegada"] // intervalo) + 1
        ) * intervalo

        # Sumar los tiempos de espera y contar usuarios por intervalo
        resumen = datos.groupby("fin_intervalo").agg(
            suma_espera=("tiempo_espera", "sum"),
            cantidad=("usuario", "count")
        )

        # Incluir todos los intervalos de la simulación
        intervalos = np.arange(
            intervalo,
            tiempo_simulacion + intervalo,
            intervalo
        )

        resumen = resumen.reindex(intervalos, fill_value=0)

        # Acumular los tiempos de espera y la cantidad de usuarios
        resumen["suma_acumulada"] = resumen["suma_espera"].cumsum()
        resumen["usuarios_acumulados"] = resumen["cantidad"].cumsum()

        # Calcular el promedio de espera acumulado
        resumen["promedio_acumulado"] = (
            resumen["suma_acumulada"] /
            resumen["usuarios_acumulados"].replace(0, np.nan)
        )

        resumen["replica"] = numero
        resumen["tiempo"] = intervalos

        promedios_replicas.append(
            resumen[["replica", "tiempo", "promedio_acumulado"]]
        )

    # Unir los promedios acumulados de las diez réplicas
    datos_completos = pd.concat(
        promedios_replicas,
        ignore_index=True
    )

    # Calcular el promedio de las réplicas en cada momento
    resumen_final = datos_completos.groupby("tiempo").agg(
        promedio_general=("promedio_acumulado", "mean")
    ).reset_index()

    fig, ax = plt.subplots(figsize=(12, 6))

    # Dibujar la evolución promedio de las réplicas
    ax.plot(
        resumen_final["tiempo"],
        resumen_final["promedio_general"],
        color=DORADO,
        linewidth=2.5,
        label="Promedio acumulado de las réplicas"
    )

    ax.set_title(
        "Evolución del tiempo promedio de espera acumulado",
        loc="left",
        pad=18
    )
    ax.set_xlabel("Tiempo de simulación (minutos)")
    ax.set_ylabel("Tiempo promedio de espera acumulado (minutos)")

    ax.set_xlim(0, tiempo_simulacion)
    ax.set_xticks(
        np.arange(0, tiempo_simulacion + 1, 300)
    )

    ax.legend(loc="upper right")
    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()
    guardar_grafica("07_promedio_acumulado_espera.png")


def graficas_comparacion_escenarios():
    import pandas as pd
    import matplotlib.pyplot as plt
    import numpy as np

    # Cargar los resultados de la comparación controlada
    datos = pd.read_csv(
        "resultados/comparacion_controlada_resumen.csv"
    )

    # Definir los nombres de los escenarios
    escenarios = [
        "Modelo original",
        "Asignación al cajero con menor carga"
    ]

    # Indicadores que vamos a comparar
    indicadores = [
        {
            "columna": "espera_promedio",
            "titulo": "Tiempo promedio de espera",
            "unidad": "Minutos",
            "archivo": "08_comparacion_espera.png"
        },
        {
            "columna": "sistema_promedio",
            "titulo": "Tiempo promedio en el sistema",
            "unidad": "Minutos",
            "archivo": "09_comparacion_sistema.png"
        },
        {
            "columna": "porcentaje_espera_mayor_5",
            "titulo": "Usuarios con espera superior a 5 minutos",
            "unidad": "Porcentaje (%)",
            "archivo": "10_comparacion_esperas_mayores_5.png"
        },
        {
            "columna": "utilizacion_promedio",
            "titulo": "Utilización promedio de los cajeros",
            "unidad": "Porcentaje (%)",
            "archivo": "11_comparacion_utilizacion.png"
        }
    ]

    # Crear una gráfica independiente para cada indicador
    for indicador in indicadores:

        columna = indicador["columna"]

        # Obtener los promedios e intervalos de confianza
        promedios = []
        errores_inferiores = []
        errores_superiores = []

        for escenario in escenarios:

            fila = datos[
                (datos["escenario"] == escenario) &
                (datos["indicador"] == columna)
            ].iloc[0]

            promedio = fila["promedio"]
            promedios.append(promedio)

            errores_inferiores.append(
                promedio - fila["IC_95_inferior"]
            )

            errores_superiores.append(
                fila["IC_95_superior"] - promedio
            )

        # Crear la figura
        fig, ax = plt.subplots(figsize=(10, 6))

        posiciones = np.arange(len(escenarios))

        barras = ax.bar(
            posiciones,
            promedios,
            width=0.55,
            color=["#17283f", "#c5a46d"],
            edgecolor="#17283f",
            linewidth=1.2,
            yerr=[
                errores_inferiores,
                errores_superiores
            ],
            capsize=7,
            error_kw={
                "elinewidth": 1.5,
                "capthick": 1.5
            }
        )

        # Mostrar el valor por encima de la barra y de la línea del intervalo
        for barra, valor, error_superior in zip(
            barras,
            promedios,
            errores_superiores
        ):

            ax.text(
                barra.get_x() + barra.get_width() / 2,
                valor + error_superior + max(promedios) * 0.025,
                f"{valor:.2f}",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold"
            )

        # Dar espacio adicional arriba en la gráfica 11
        if columna == "utilizacion_promedio":

            limite_superior = max(
                valor + error
                for valor, error in zip(
                    promedios,
                    errores_superiores
                )
            )

            ax.set_ylim(
                top=limite_superior + max(promedios) * 0.12
            )

        # Personalizar la presentación
        ax.set_title(
            indicador["titulo"],
            fontsize=14,
            fontweight="bold",
            color="#17283f",
            pad=18
        )

        ax.set_ylabel(
            indicador["unidad"],
            fontsize=11
        )

        ax.set_xticks(posiciones)
        ax.set_xticklabels(
            escenarios,
            fontsize=9
        )

        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.3
        )

        ax.set_axisbelow(True)

        # Ajustar el espacio para que no se corten los textos
        plt.tight_layout()

        # Guardar la gráfica
        plt.savefig(
            f"resultados/{indicador['archivo']}",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

    print("Las cuatro gráficas comparativas se generaron correctamente.")


# Comparar los tiempos de atención, espera y permanencia por tipo de usuario
def grafica_tiempos_por_tipo_usuario():

    configurar_estilo()

    # Cargar los resultados del período de estado estable
    datos = pd.read_csv(
        "resultados/detalle_tipos_estado_estable.csv"
    )

    # Calcular los tiempos promedio de cada tipo de usuario
    resumen = datos.groupby("tipo")[
        [
            "servicio_promedio",
            "espera_promedio",
            "sistema_promedio"
        ]
    ].mean().reset_index()

    # Organizar las categorías para facilitar su lectura
    orden_tipos = [
        "Rapido",
        "Normal",
        "Lento",
        "Muy lento"
    ]

    resumen["tipo"] = pd.Categorical(
        resumen["tipo"],
        categories=orden_tipos,
        ordered=True
    )

    resumen = resumen.sort_values("tipo")

    posiciones = np.arange(len(resumen))
    ancho = 0.25

    fig, ax = plt.subplots(figsize=(11, 6))

    # Dibujar los tiempos promedio de cada categoría
    barras_servicio = ax.bar(
        posiciones - ancho,
        resumen["servicio_promedio"],
        ancho,
        label="Tiempo de servicio",
        color=AZUL
    )

    barras_espera = ax.bar(
        posiciones,
        resumen["espera_promedio"],
        ancho,
        label="Tiempo de espera",
        color=DORADO
    )

    barras_sistema = ax.bar(
        posiciones + ancho,
        resumen["sistema_promedio"],
        ancho,
        label="Tiempo en el sistema",
        color="#8797a8"
    )

    # Mostrar los valores encima de cada barra
    ax.bar_label(
        barras_servicio,
        fmt="%.2f",
        padding=3,
        fontsize=8
    )

    ax.bar_label(
        barras_espera,
        fmt="%.2f",
        padding=3,
        fontsize=8
    )

    ax.bar_label(
        barras_sistema,
        fmt="%.2f",
        padding=3,
        fontsize=8
    )

    ax.set_title(
        "Tiempos promedio por tipo de usuario en estado estable",
        loc="left",
        pad=18
    )

    ax.set_ylabel("Tiempo (minutos)")
    ax.set_xlabel("Tipo de usuario")

    ax.set_xticks(posiciones)
    ax.set_xticklabels(resumen["tipo"])

    # Ubicar la leyenda debajo del título
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3
    )

    # Dejar espacio para las etiquetas de los valores
    ax.set_ylim(
        0,
        resumen["sistema_promedio"].max() * 1.25
    )

    ax.grid(axis="y")
    ax.set_axisbelow(True)

    plt.tight_layout()

    guardar_grafica(
        "12_tiempos_por_tipo_usuario.png"
    )
