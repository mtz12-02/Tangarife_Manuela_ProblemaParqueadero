import numpy as np


# Datos de los cuatro tipos de usuarios
tipos_usuarios = {
    "Rapido": {
        "porcentaje": 0.25,
        "tiempo_servicio": 1
    },
    "Normal": {
        "porcentaje": 0.20,
        "tiempo_servicio": 3
    },
    "Lento": {
        "porcentaje": 0.275,
        "tiempo_servicio": 4
    },
    "Muy lento": {
        "porcentaje": 0.275,
        "tiempo_servicio": 6
    }
}


# Tiempo promedio entre llegadas de cada tipo de usuario
tiempos_entre_llegadas = {
    "Rapido": 3,
    "Normal": 3,
    "Lento": 5,
    "Muy lento": 7
}


# Calcular el intervalo promedio global usando los porcentajes
intervalo_promedio_llegadas = sum(
    datos["porcentaje"] * tiempos_entre_llegadas[tipo]
    for tipo, datos in tipos_usuarios.items()
)


# Cantidad de cajeros disponibles
numero_cajeros = 3


# Tiempo total de funcionamiento del parqueadero (8 horas)
tiempo_simulacion = 480


def simular_replicacion(tiempo_simulacion, semilla=None):
    # Crear el generador aleatorio para controlar los resultados de cada réplica
    generador = np.random.default_rng(semilla)

    # Guardar el momento en que cada cajero estará disponible
    disponibilidad_cajeros = [0.0] * numero_cajeros

    # Registrar los inicios de atención para calcular cuántas personas esperan
    inicios_atencion = [[] for _ in range(numero_cajeros)]

    # Aquí guardaremos la información de todos los usuarios atendidos
    resultados = []

    # Preparar los tipos de usuarios y sus probabilidades
    nombres_tipos = list(tipos_usuarios.keys())
    probabilidades = [
        tipos_usuarios[tipo]["porcentaje"]
        for tipo in nombres_tipos
    ]

    # Generar la primera llegada y continuar hasta completar las 8 horas
    tiempo_llegada = 0.0
    numero_usuario = 1

    while True:
        # Calcular cuánto tiempo pasa hasta la siguiente llegada
        tiempo_llegada += generador.exponential(
            scale=intervalo_promedio_llegadas
        )

        # No registrar usuarios que lleguen después del cierre de la simulación
        if tiempo_llegada > tiempo_simulacion:
            break

        # Elegir el tipo de usuario respetando los porcentajes establecidos
        tipo_usuario = generador.choice(
            nombres_tipos,
            p=probabilidades
        )

        # Asignar aleatoriamente uno de los tres cajeros
        cajero = generador.integers(0, numero_cajeros)

        # Consultar el tiempo promedio de atención según el tipo de usuario
        promedio_servicio = tipos_usuarios[tipo_usuario]["tiempo_servicio"]

        # Generar el tiempo de servicio mediante una distribución exponencial
        tiempo_servicio = generador.exponential(
            scale=promedio_servicio
        )

        # Si el cajero está ocupado, el usuario tendrá que esperar
        inicio_atencion = max(
            tiempo_llegada,
            disponibilidad_cajeros[cajero]
        )

        # Contar cuántos usuarios anteriores siguen esperando en esa fila
        usuarios_en_cola = sum(
            inicio > tiempo_llegada
            for inicio in inicios_atencion[cajero]
        )

        # Calcular la espera antes de comenzar la atención
        tiempo_espera = inicio_atencion - tiempo_llegada

        # Calcular cuándo termina el servicio
        fin_atencion = inicio_atencion + tiempo_servicio

        # Actualizar la disponibilidad del cajero
        disponibilidad_cajeros[cajero] = fin_atencion

        # Guardar el inicio de atención para los cálculos de la fila
        inicios_atencion[cajero].append(inicio_atencion)

        # Guardar los datos del usuario para analizarlos posteriormente
        resultados.append({
            "usuario": numero_usuario,
            "llegada": tiempo_llegada,
            "tipo": tipo_usuario,
            "cajero": cajero + 1,
            "inicio_atencion": inicio_atencion,
            "fin_atencion": fin_atencion,
            "tiempo_servicio": tiempo_servicio,
            "tiempo_espera": tiempo_espera,
            "tiempo_sistema": fin_atencion - tiempo_llegada,
            "usuarios_en_cola": usuarios_en_cola
        })

        numero_usuario += 1

    # Entregar todos los registros de esta réplica
    return resultados

