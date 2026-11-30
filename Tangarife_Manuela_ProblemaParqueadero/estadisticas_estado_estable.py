import pandas as pd
from scipy import stats


# Cargar los resultados del diagnóstico
datos = pd.read_csv(
    "resultados/datos_diagnostico_transitorio.csv"
)


# Definir el período que vamos a analizar
inicio_analisis = 1200
fin_analisis = 4800
duracion_analisis = fin_analisis - inicio_analisis


# ============================================================
# 1. ESTADÍSTICAS POR CAJERO
# ============================================================

resultados = []


# Analizar cada réplica por separado
for replica, grupo in datos.groupby("replica"):

    # Revisar cada uno de los tres cajeros
    for cajero in [1, 2, 3]:

        usuarios_cajero = grupo[
            grupo["cajero"] == cajero
        ]

        # Seleccionar los usuarios que llegaron durante el período
        usuarios_periodo = usuarios_cajero[
            (usuarios_cajero["llegada"] >= inicio_analisis) &
            (usuarios_cajero["llegada"] < fin_analisis)
        ]

        # Calcular el tiempo de atención dentro del período
        tiempo_ocupado = 0

        for _, usuario in usuarios_cajero.iterrows():

            tiempo_superpuesto = max(
                0,
                min(usuario["fin_atencion"], fin_analisis) -
                max(usuario["inicio_atencion"], inicio_analisis)
            )

            tiempo_ocupado += tiempo_superpuesto

        # Calcular el tiempo durante el cual hubo usuarios esperando
        tiempo_en_cola = 0

        for _, usuario in usuarios_cajero.iterrows():

            tiempo_superpuesto = max(
                0,
                min(usuario["inicio_atencion"], fin_analisis) -
                max(usuario["llegada"], inicio_analisis)
            )

            tiempo_en_cola += tiempo_superpuesto

        # Calcular la utilización del cajero
        utilizacion = (
            tiempo_ocupado / duracion_analisis
        ) * 100

        # Calcular la longitud promedio temporal de la fila
        longitud_cola = (
            tiempo_en_cola / duracion_analisis
        )

        resultados.append({
            "replica": replica,
            "cajero": cajero,
            "usuarios": len(usuarios_periodo),
            "espera_promedio": usuarios_periodo[
                "tiempo_espera"
            ].mean(),
            "servicio_promedio": usuarios_periodo[
                "tiempo_servicio"
            ].mean(),
            "sistema_promedio": usuarios_periodo[
                "tiempo_sistema"
            ].mean(),
            "porcentaje_espera_mayor_5": (
                usuarios_periodo["tiempo_espera"] > 5
            ).mean() * 100,
            "utilizacion": utilizacion,
            "longitud_promedio_cola": longitud_cola
        })


# Organizar los resultados por cajero
detalle = pd.DataFrame(resultados)


# Calcular el resumen de las réplicas por cajero
metricas = [
    "usuarios",
    "espera_promedio",
    "servicio_promedio",
    "sistema_promedio",
    "porcentaje_espera_mayor_5",
    "utilizacion",
    "longitud_promedio_cola"
]

resumen = detalle.groupby("cajero")[metricas].agg(
    ["mean", "std", "min", "max"]
)


# Calcular los intervalos de confianza del 95 % por cajero
intervalos = []

for cajero, grupo in detalle.groupby("cajero"):

    for metrica in metricas:

        valores = grupo[metrica].dropna()

        promedio = valores.mean()
        desviacion = valores.std(ddof=1)
        cantidad = len(valores)

        margen = (
            stats.t.ppf(0.975, cantidad - 1)
            * desviacion
            / (cantidad ** 0.5)
        )

        intervalos.append({
            "cajero": cajero,
            "metrica": metrica,
            "promedio": promedio,
            "desviacion": desviacion,
            "IC_95_inferior": promedio - margen,
            "IC_95_superior": promedio + margen
        })


# Mostrar los resultados por cajero
print("\nESTADÍSTICAS POR CAJERO EN ESTADO ESTABLE")
print("=" * 75)

print(resumen.round(3).to_string())


print("\nINTERVALOS DE CONFIANZA DEL 95 % POR CAJERO")
print("=" * 75)

tabla_intervalos = pd.DataFrame(intervalos)

print(tabla_intervalos.round(3).to_string(index=False))


# Guardar los resultados por cajero
detalle.to_csv(
    "resultados/detalle_cajeros_estado_estable.csv",
    index=False
)

tabla_intervalos.to_csv(
    "resultados/resumen_cajeros_estado_estable.csv",
    index=False
)


# ============================================================
# 2. ESTADÍSTICAS POR TIPO DE USUARIO
# ============================================================

resultados_tipos = []

# Obtener los nombres de los tipos de usuarios
tipos_usuarios = datos["tipo"].dropna().unique()


# Analizar cada réplica por separado
for replica, grupo in datos.groupby("replica"):

    # Seleccionar los usuarios que llegaron durante el período estable
    usuarios_periodo = grupo[
        (grupo["llegada"] >= inicio_analisis) &
        (grupo["llegada"] < fin_analisis)
    ]

    # Calcular el total de usuarios de esta réplica
    total_usuarios = len(usuarios_periodo)

    # Revisar cada tipo de usuario
    for tipo in tipos_usuarios:

        usuarios_tipo = usuarios_periodo[
            usuarios_periodo["tipo"] == tipo
        ]

        cantidad = len(usuarios_tipo)

        # Calcular el porcentaje de participación de este tipo
        porcentaje = (
            cantidad / total_usuarios * 100
            if total_usuarios > 0 else 0
        )

        resultados_tipos.append({
            "replica": replica,
            "tipo": tipo,
            "usuarios": cantidad,
            "porcentaje_participacion": porcentaje,
            "servicio_promedio": usuarios_tipo[
                "tiempo_servicio"
            ].mean(),
            "espera_promedio": usuarios_tipo[
                "tiempo_espera"
            ].mean(),
            "sistema_promedio": usuarios_tipo[
                "tiempo_sistema"
            ].mean()
        })


# Organizar los resultados por tipo de usuario
detalle_tipos = pd.DataFrame(resultados_tipos)


# Calcular el resumen de las réplicas para cada tipo
metricas_tipos = [
    "usuarios",
    "porcentaje_participacion",
    "servicio_promedio",
    "espera_promedio",
    "sistema_promedio"
]

resumen_tipos = detalle_tipos.groupby("tipo")[
    metricas_tipos
].agg(
    ["mean", "std", "min", "max"]
)


# Calcular los intervalos de confianza del 95 % por tipo
intervalos_tipos = []

for tipo, grupo in detalle_tipos.groupby("tipo"):

    for metrica in metricas_tipos:

        valores = grupo[metrica].dropna()

        promedio = valores.mean()
        desviacion = valores.std(ddof=1)
        cantidad = len(valores)

        margen = (
            stats.t.ppf(0.975, cantidad - 1)
            * desviacion
            / (cantidad ** 0.5)
        )

        intervalos_tipos.append({
            "tipo": tipo,
            "metrica": metrica,
            "promedio": promedio,
            "desviacion": desviacion,
            "IC_95_inferior": promedio - margen,
            "IC_95_superior": promedio + margen
        })


# Mostrar los resultados por tipo de usuario
print("\nESTADÍSTICAS POR TIPO DE USUARIO EN ESTADO ESTABLE")
print("=" * 85)

print(resumen_tipos.round(3).to_string())


print("\nINTERVALOS DE CONFIANZA DEL 95 % POR TIPO DE USUARIO")
print("=" * 85)

tabla_intervalos_tipos = pd.DataFrame(intervalos_tipos)

print(tabla_intervalos_tipos.round(3).to_string(index=False))


# Guardar los resultados por tipo de usuario
detalle_tipos.to_csv(
    "resultados/detalle_tipos_estado_estable.csv",
    index=False
)

tabla_intervalos_tipos.to_csv(
    "resultados/resumen_tipos_estado_estable.csv",
    index=False
)


print("\nAnálisis por cajero y por tipo de usuario finalizado correctamente.")
