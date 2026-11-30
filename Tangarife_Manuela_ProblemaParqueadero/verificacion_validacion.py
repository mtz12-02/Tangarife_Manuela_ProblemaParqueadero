import numpy as np
import pandas as pd

from simulacion import (
    simular_replicacion,
    tipos_usuarios,
    tiempos_entre_llegadas,
    intervalo_promedio_llegadas,
    numero_cajeros
)


# ============================================================
# 1. VERIFICACIÓN DE LOS PARÁMETROS DEL MODELO
# ============================================================

print("\nVERIFICACIÓN DE LOS PARÁMETROS")
print("=" * 65)

# Comprobar que los porcentajes de usuarios suman 100 %
suma_porcentajes = sum(
    datos["porcentaje"]
    for datos in tipos_usuarios.values()
)

assert np.isclose(suma_porcentajes, 1.0)

print("Correcto: los porcentajes de usuarios suman el 100 %.")

# Comprobar que existen tres cajeros
assert numero_cajeros == 3

print("Correcto: el modelo tiene tres cajeros.")

# Comprobar que los tiempos definidos son positivos
assert all(
    tiempo > 0
    for tiempo in tiempos_entre_llegadas.values()
)

assert all(
    datos["tiempo_servicio"] > 0
    for datos in tipos_usuarios.values()
)

print("Correcto: los tiempos de llegada y servicio son positivos.")

# Comprobar el intervalo promedio global
assert np.isclose(intervalo_promedio_llegadas, 4.65)

print(
    f"Correcto: intervalo promedio global = "
    f"{intervalo_promedio_llegadas:.2f} minutos."
)


# ============================================================
# 2. PRUEBAS DE LA LÓGICA DE LA SIMULACIÓN
# ============================================================

print("\nPRUEBAS DE FUNCIONAMIENTO")
print("=" * 65)

# Ejecutar una réplica de prueba con una semilla fija
tiempo_prueba = 480

resultados = simular_replicacion(
    tiempo_prueba,
    semilla=123
)

datos = pd.DataFrame(resultados)

# Comprobar que la simulación genera usuarios
assert len(datos) > 0

print(f"Correcto: se generaron {len(datos)} usuarios.")

# Comprobar que ningún usuario llega después del cierre
assert (datos["llegada"] <= tiempo_prueba).all()

print("Correcto: no existen llegadas posteriores al cierre.")

# Comprobar que solamente se utilizan los tres cajeros
assert datos["cajero"].isin([1, 2, 3]).all()

print("Correcto: todos los usuarios fueron asignados a un cajero válido.")

# Comprobar que los tipos de usuarios son válidos
assert datos["tipo"].isin(tipos_usuarios.keys()).all()

print("Correcto: todos los usuarios tienen una categoría válida.")

# Comprobar que la atención no comienza antes de la llegada
assert (
    datos["inicio_atencion"] >= datos["llegada"]
).all()

print("Correcto: ningún usuario comienza antes de llegar.")

# Comprobar que los tiempos de espera no son negativos
assert (datos["tiempo_espera"] >= 0).all()

print("Correcto: no existen tiempos de espera negativos.")

# Comprobar que los tiempos de servicio son positivos
assert (datos["tiempo_servicio"] > 0).all()

print("Correcto: todos los tiempos de servicio son positivos.")

# Comprobar que el tiempo de permanencia sea espera más servicio
assert np.allclose(
    datos["tiempo_sistema"],
    datos["tiempo_espera"] + datos["tiempo_servicio"]
)

print("Correcto: los tiempos de permanencia son consistentes.")

# Comprobar que la atención termina después de comenzar
assert (
    datos["fin_atencion"] >= datos["inicio_atencion"]
).all()

print("Correcto: todos los servicios terminan después de comenzar.")


# ============================================================
# 3. CÁLCULO DE LOS VALORES TEÓRICOS
# ============================================================

print("\nVALORES TEÓRICOS DE REFERENCIA")
print("=" * 65)

# Calcular el tiempo promedio de servicio ponderado
tiempo_servicio_promedio = sum(
    datos_tipo["porcentaje"] *
    datos_tipo["tiempo_servicio"]
    for datos_tipo in tipos_usuarios.values()
)

# Calcular el segundo momento del tiempo de servicio
segundo_momento_servicio = sum(
    datos_tipo["porcentaje"] *
    2 * (datos_tipo["tiempo_servicio"] ** 2)
    for datos_tipo in tipos_usuarios.values()
)

# Calcular la tasa global de llegada
tasa_llegada_global = 1 / intervalo_promedio_llegadas

# Distribuir las llegadas entre los tres cajeros
tasa_llegada_cajero = tasa_llegada_global / numero_cajeros

# Calcular la utilización teórica por cajero
utilizacion_teorica = (
    tasa_llegada_cajero * tiempo_servicio_promedio
)

# Calcular la espera teórica usando la fórmula M/G/1
espera_teorica = (
    tasa_llegada_cajero * segundo_momento_servicio
) / (
    2 * (1 - utilizacion_teorica)
)

# Calcular el tiempo teórico dentro del sistema
sistema_teorico = (
    espera_teorica + tiempo_servicio_promedio
)

print(
    f"Intervalo promedio entre llegadas: "
    f"{intervalo_promedio_llegadas:.3f} minutos"
)

print(
    f"Tiempo promedio de servicio: "
    f"{tiempo_servicio_promedio:.3f} minutos"
)

print(
    f"Tasa de llegada por cajero: "
    f"{tasa_llegada_cajero:.4f} usuarios/minuto"
)

print(
    f"Utilización teórica: "
    f"{utilizacion_teorica * 100:.2f} %"
)

print(
    f"Espera teórica (M/G/1): "
    f"{espera_teorica:.3f} minutos"
)

print(
    f"Tiempo teórico en el sistema: "
    f"{sistema_teorico:.3f} minutos"
)


# ============================================================
# 4. COMPARACIÓN CON LOS RESULTADOS SIMULADOS
# ============================================================

print("\nRESULTADOS DE LA RÉPLICA DE PRUEBA")
print("=" * 65)

# Calcular la utilización observada en cada cajero
for cajero in [1, 2, 3]:

    usuarios_cajero = datos[
        datos["cajero"] == cajero
    ]

    tiempo_ocupado = 0

    # Contar únicamente el tiempo de servicio dentro de las 8 horas
    for _, usuario in usuarios_cajero.iterrows():

        tiempo_superpuesto = max(
            0,
            min(usuario["fin_atencion"], tiempo_prueba) -
            max(usuario["inicio_atencion"], 0)
        )

        tiempo_ocupado += tiempo_superpuesto

    utilizacion_observada = (
        tiempo_ocupado / tiempo_prueba
    ) * 100

    print(
        f"Cajero {cajero}: "
        f"{utilizacion_observada:.2f} % de utilización"
    )


print(
    f"\nEspera promedio observada: "
    f"{datos['tiempo_espera'].mean():.3f} minutos"
)

print(
    f"Servicio promedio observado: "
    f"{datos['tiempo_servicio'].mean():.3f} minutos"
)

print(
    f"Tiempo promedio en el sistema observado: "
    f"{datos['tiempo_sistema'].mean():.3f} minutos"
)


# ============================================================
# 5. RESULTADO FINAL DE LAS PRUEBAS
# ============================================================

print("\nRESULTADO DE LA VERIFICACIÓN")
print("=" * 65)

print("Todas las pruebas de verificación finalizaron correctamente.")
print("La comparación teórica y simulada se encuentra disponible.")
