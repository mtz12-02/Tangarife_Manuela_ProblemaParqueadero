import os
import numpy as np
import pandas as pd
from scipy import stats

import simulacion


# Configurar las condiciones de la comparación
numero_replicas = 10
tiempo_simulacion = 4800
inicio_analisis = 1200
fin_analisis = 4800

duracion_analisis = fin_analisis - inicio_analisis

os.makedirs("resultados", exist_ok=True)


# Generar una secuencia común de usuarios para ambos escenarios
def generar_usuarios(semilla):

    generador = np.random.default_rng(semilla)

    nombres_tipos = list(simulacion.tipos_usuarios.keys())

    probabilidades = [
        simulacion.tipos_usuarios[tipo]["porcentaje"]
        for tipo in nombres_tipos
    ]

    usuarios = []
    tiempo_llegada = 0.0
    numero_usuario = 1

    while True:

        # Generar el momento de llegada
        tiempo_llegada += generador.exponential(
            scale=simulacion.intervalo_promedio_llegadas
        )

        if tiempo_llegada > tiempo_simulacion:
            break

        # Seleccionar el tipo de usuario
        tipo_usuario = generador.choice(
            nombres_tipos,
            p=probabilidades
        )

        # Generar el tiempo de servicio según su tipo
        promedio_servicio = simulacion.tipos_usuarios[
            tipo_usuario
        ]["tiempo_servicio"]

        tiempo_servicio = generador.exponential(
            scale=promedio_servicio
        )

        # Guardar los mismos datos que recibirán ambos escenarios
        usuarios.append({
            "usuario": numero_usuario,
            "llegada": tiempo_llegada,
            "tipo": tipo_usuario,
            "tiempo_servicio": tiempo_servicio
        })

        numero_usuario += 1

    return usuarios


# Ejecutar una secuencia de usuarios con una estrategia de asignación
def simular_escenario(usuarios, estrategia, semilla):

    generador = np.random.default_rng(semilla)

    numero_cajeros = 3

    disponibilidad_cajeros = [0.0] * numero_cajeros

    usuarios_por_cajero = [
        [] for _ in range(numero_cajeros)
    ]

    resultados = []

    for usuario in usuarios:

        tiempo_llegada = usuario["llegada"]


        # Contar cuántos usuarios hay en el sistema de cada cajero
        usuarios_en_fila = []

        for cajero in range(numero_cajeros):

            # Contar las personas que ya llegaron a esta fila y todavía no han terminado su atención
            cantidad_en_sistema = sum(
                registro["llegada"] <= tiempo_llegada
                and registro["fin_atencion"] > tiempo_llegada
                for registro in usuarios_por_cajero[cajero]
            )

            usuarios_en_fila.append(cantidad_en_sistema)

        # Seleccionar el cajero según la estrategia del escenario
        if estrategia == "aleatoria":

            # Modelo original: seleccionar cualquier cajero al azar
            cajero = generador.integers(0, numero_cajeros)

        elif estrategia == "fila_menor_carga":

            # Buscar el cajero con menos usuarios en su sistema
            menor_carga = min(usuarios_en_fila)

            cajeros_disponibles = [
                indice
                for indice in range(numero_cajeros)
                if usuarios_en_fila[indice] == menor_carga
            ]

            # Si hay empate, elegir aleatoriamente entre esos cajeros
            cajero = generador.choice(cajeros_disponibles)

        else:
            raise ValueError("Estrategia de asignación no reconocida.")

        # Utilizar el tiempo de servicio que ya fue generado
        tiempo_servicio = usuario["tiempo_servicio"]

        # Calcular el inicio y el final de la atención
        inicio_atencion = max(
            tiempo_llegada,
            disponibilidad_cajeros[cajero]
        )

        fin_atencion = inicio_atencion + tiempo_servicio

        tiempo_espera = inicio_atencion - tiempo_llegada

        # Actualizar la disponibilidad del cajero
        disponibilidad_cajeros[cajero] = fin_atencion

        # Registrar toda la información del usuario
        registro = {
            "usuario": usuario["usuario"],
            "llegada": tiempo_llegada,
            "tipo": usuario["tipo"],
            "cajero": cajero + 1,
            "inicio_atencion": inicio_atencion,
            "fin_atencion": fin_atencion,
            "tiempo_servicio": tiempo_servicio,
            "tiempo_espera": tiempo_espera,
            "tiempo_sistema": fin_atencion - tiempo_llegada,
            "usuarios_en_sistema": usuarios_en_fila[cajero]
        }

        usuarios_por_cajero[cajero].append(registro)
        resultados.append(registro)

    return resultados


# Calcular los indicadores de una réplica
def calcular_indicadores(resultados, nombre_escenario, replica):

    datos = pd.DataFrame(resultados)

    # Considerar las llegadas dentro del período de análisis
    usuarios = datos[
        (datos["llegada"] >= inicio_analisis) &
        (datos["llegada"] < fin_analisis)
    ].copy()

    # Calcular la utilización de los tres cajeros
    utilizaciones = []

    for cajero in [1, 2, 3]:

        registros_cajero = datos[
            datos["cajero"] == cajero
        ]

        tiempo_ocupado = 0.0

        for _, usuario in registros_cajero.iterrows():

            # Contar solamente el servicio dentro del período analizado
            tiempo_superpuesto = max(
                0,
                min(usuario["fin_atencion"], fin_analisis) -
                max(usuario["inicio_atencion"], inicio_analisis)
            )

            tiempo_ocupado += tiempo_superpuesto

        utilizacion = (
            tiempo_ocupado / duracion_analisis
        ) * 100

        utilizaciones.append(utilizacion)

    # Calcular los indicadores generales del sistema
    return {
        "escenario": nombre_escenario,
        "replica": replica,
        "usuarios": len(usuarios),
        "espera_promedio": usuarios["tiempo_espera"].mean(),
        "servicio_promedio": usuarios["tiempo_servicio"].mean(),
        "sistema_promedio": usuarios["tiempo_sistema"].mean(),
        "porcentaje_espera_mayor_5": (
            usuarios["tiempo_espera"] > 5
        ).mean() * 100,
        "utilizacion_promedio": np.mean(utilizaciones)
    }


# Ejecutar las réplicas de los dos escenarios
print("=" * 70)
print("COMPARACIÓN CONTROLADA DE ESCENARIOS")
print("=" * 70)

resultados_completos = []

for replica in range(1, numero_replicas + 1):

    semilla = 42 + replica - 1

    # Generar los usuarios una sola vez para esta réplica
    usuarios = generar_usuarios(semilla)

    # Ejecutar ambos escenarios con exactamente los mismos usuarios
    original = simular_escenario(
        usuarios,
        "aleatoria",
        semilla + 10000
    )

    mejorado = simular_escenario(
        usuarios,
        "fila_menor_carga",
        semilla + 20000
    )

    # Calcular los indicadores de ambos escenarios
    resultados_completos.append(
        calcular_indicadores(
            original,
            "Modelo original",
            replica
        )
    )

    resultados_completos.append(
        calcular_indicadores(
            mejorado,
            "Asignación al cajero con menor carga",
            replica
        )
    )

    print(
        f"Réplica {replica} finalizada. "
        f"Usuarios comunes: {len(usuarios)}"
    )


# Organizar todos los resultados
comparacion = pd.DataFrame(resultados_completos)

# Calcular los promedios y los intervalos de confianza
def resumir_escenarios(datos):

    metricas = [
        "usuarios",
        "espera_promedio",
        "servicio_promedio",
        "sistema_promedio",
        "porcentaje_espera_mayor_5",
        "utilizacion_promedio"
    ]

    resumen = []

    for escenario, grupo in datos.groupby("escenario"):

        for metrica in metricas:

            valores = grupo[metrica].dropna()

            promedio = valores.mean()
            desviacion = valores.std()
            cantidad = len(valores)

            margen = (
                stats.t.ppf(0.975, cantidad - 1)
                * desviacion
                / np.sqrt(cantidad)
            )

            resumen.append({
                "escenario": escenario,
                "indicador": metrica,
                "promedio": promedio,
                "desviacion": desviacion,
                "IC_95_inferior": promedio - margen,
                "IC_95_superior": promedio + margen
            })

    return pd.DataFrame(resumen)


resumen = resumir_escenarios(comparacion)


# Mostrar la comparación de promedios
print("\nRESULTADOS PROMEDIO DE LOS ESCENARIOS")
print("=" * 70)

print(
    comparacion.groupby("escenario")[
        [
            "usuarios",
            "espera_promedio",
            "servicio_promedio",
            "sistema_promedio",
            "porcentaje_espera_mayor_5",
            "utilizacion_promedio"
        ]
    ].mean().round(3)
)


print("\nINTERVALOS DE CONFIANZA DEL 95 %")
print("=" * 70)

print(resumen.round(3).to_string(index=False))


# Comparar las diferencias entre réplicas emparejadas
print("\nCOMPARACIÓN ESTADÍSTICA DE LAS DIFERENCIAS")
print("=" * 70)

metricas_comparar = [
    "espera_promedio",
    "sistema_promedio",
    "porcentaje_espera_mayor_5",
    "utilizacion_promedio"
]

originales = (
    comparacion[comparacion["escenario"] == "Modelo original"]
    .set_index("replica")
)

mejorados = (
    comparacion[
        comparacion["escenario"] == "Asignación al cajero con menor carga"
    ]
    .set_index("replica")
)

for metrica in metricas_comparar:

    # Una diferencia positiva representa una reducción con la mejora
    diferencias = (
        originales[metrica] - mejorados[metrica]
    )

    promedio = diferencias.mean()
    desviacion = diferencias.std()

    margen = (
        stats.t.ppf(0.975, len(diferencias) - 1)
        * desviacion
        / np.sqrt(len(diferencias))
    )

    prueba = stats.ttest_1samp(diferencias, popmean=0)

    print(f"\nIndicador: {metrica}")
    print(f"Diferencia promedio: {promedio:.4f}")
    print(
        f"IC 95 %: "
        f"[{promedio - margen:.4f}, {promedio + margen:.4f}]"
    )
    print(f"Valor p: {prueba.pvalue:.4f}")

    if prueba.pvalue < 0.05:
        print("Resultado: diferencia estadísticamente significativa.")
    else:
        print("Resultado: no se encontró una diferencia estadísticamente significativa.")


# Calcular la reducción porcentual de los indicadores principales
print("\nPORCENTAJE DE REDUCCIÓN")
print("=" * 70)

promedios = comparacion.groupby("escenario").mean(numeric_only=True)

for metrica in [
    "espera_promedio",
    "sistema_promedio",
    "porcentaje_espera_mayor_5"
]:

    original = promedios.loc["Modelo original", metrica]
    mejorado = promedios.loc["Asignación al cajero con menor carga", metrica]

    reduccion = ((original - mejorado) / original) * 100

    print(f"{metrica}: {reduccion:.2f} %")


# Guardar los resultados para utilizarlos en el informe
comparacion.to_csv(
    "resultados/comparacion_controlada_detallada.csv",
    index=False
)

resumen.to_csv(
    "resultados/comparacion_controlada_resumen.csv",
    index=False
)

print("\nComparación controlada finalizada correctamente.")
print("Los resultados se guardaron en la carpeta resultados.")

