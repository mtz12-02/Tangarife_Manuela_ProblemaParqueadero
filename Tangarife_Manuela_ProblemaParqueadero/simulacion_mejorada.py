import numpy as np

# Mantener los mismos tipos y porcentajes del modelo original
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

# Conservar los mismos tiempos entre llegadas
tiempos_entre_llegadas = {
    "Rapido": 3,
    "Normal": 3,
    "Lento": 5,
    "Muy lento": 7
}

# Calcular el intervalo promedio global de llegada
intervalo_promedio_llegadas = sum(
    datos["porcentaje"] * tiempos_entre_llegadas[tipo]
    for tipo, datos in tipos_usuarios.items()
)

# Mantener los tres cajeros del escenario original
numero_cajeros = 3

# Duración de la simulación: 8 horas
tiempo_simulacion = 480


def simular_replicacion(tiempo_simulacion, semilla=None):

    # Crear el generador aleatorio para esta réplica
    generador = np.random.default_rng(semilla)

    # Registrar cuándo estará disponible cada cajero
    disponibilidad_cajeros = [0.0] * numero_cajeros

    # Guardar los usuarios asignados a cada fila
    usuarios_por_cajero = [[] for _ in range(numero_cajeros)]

    # Almacenar los resultados de todos los usuarios
    resultados = []

    # Preparar los tipos de usuarios y sus probabilidades
    nombres_tipos = list(tipos_usuarios.keys())
    probabilidades = [
        tipos_usuarios[tipo]["porcentaje"]
        for tipo in nombres_tipos
    ]

    tiempo_llegada = 0.0
    numero_usuario = 1

    while True:

        # Generar el tiempo hasta la siguiente llegada
        tiempo_llegada += generador.exponential(
            scale=intervalo_promedio_llegadas
        )

        # Detener las llegadas al cumplirse las ocho horas
        if tiempo_llegada > tiempo_simulacion:
            break

        # Identificar el tipo de usuario
        tipo_usuario = generador.choice(
            nombres_tipos,
            p=probabilidades
        )

        # Contar cuántas personas están esperando en cada fila
        personas_en_fila = []

        for cajero in range(numero_cajeros):

            # Contar solamente quienes ya llegaron y todavía no
            # han comenzado su atención en el momento de esta llegada
            cantidad_esperando = sum(
                usuario["llegada"] <= tiempo_llegada
                and usuario["inicio_atencion"] > tiempo_llegada
                for usuario in usuarios_por_cajero[cajero]
            )

            personas_en_fila.append(cantidad_esperando)

        # Buscar la menor cantidad de personas esperando
        menor_cola = min(personas_en_fila)

        # Identificar los cajeros que tienen esa cantidad de personas
        cajeros_disponibles = [
            cajero
            for cajero in range(numero_cajeros)
            if personas_en_fila[cajero] == menor_cola
        ]

        # Si hay empate, elegir aleatoriamente entre esas filas
        cajero = generador.choice(cajeros_disponibles)

        # Obtener el tiempo promedio de servicio según el usuario
        promedio_servicio = tipos_usuarios[tipo_usuario]["tiempo_servicio"]

        # Generar el tiempo de servicio con distribución exponencial
        tiempo_servicio = generador.exponential(
            scale=promedio_servicio
        )

        # Calcular cuándo comienza la atención
        inicio_atencion = max(
            tiempo_llegada,
            disponibilidad_cajeros[cajero]
        )

        # Calcular el tiempo que debe esperar el usuario
        tiempo_espera = inicio_atencion - tiempo_llegada

        # Calcular cuándo termina la atención
        fin_atencion = inicio_atencion + tiempo_servicio

        # Actualizar la disponibilidad del cajero
        disponibilidad_cajeros[cajero] = fin_atencion

        # Guardar los datos del usuario en su fila
        registro_usuario = {
            "usuario": numero_usuario,
            "llegada": tiempo_llegada,
            "tipo": tipo_usuario,
            "cajero": cajero + 1,
            "inicio_atencion": inicio_atencion,
            "fin_atencion": fin_atencion,
            "tiempo_servicio": tiempo_servicio,
            "tiempo_espera": tiempo_espera,
            "tiempo_sistema": fin_atencion - tiempo_llegada,
            "usuarios_en_cola": personas_en_fila[cajero]
        }

        usuarios_por_cajero[cajero].append(registro_usuario)
        resultados.append(registro_usuario)

        numero_usuario += 1

    # Devolver los resultados de la réplica
    return resultados
