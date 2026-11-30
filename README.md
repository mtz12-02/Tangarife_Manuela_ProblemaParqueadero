# Simulación de un sistema de atención en un parqueadero

## Manuela Tangarife Zapata 

## Descripción

En este proyecto desarrollé una simulación de eventos discretos de un sistema de atención en un parqueadero, utilizando Python. El propósito es analizar el comportamiento de los usuarios en las filas de pago y evaluar diferentes estrategias para asignarlos a los cajeros disponibles.

El sistema cuenta con tres cajeros, cada uno con una fila independiente, y contempla cuatro categorías de usuarios: rápidos, normales, lentos y muy lentos. Cada categoría tiene una proporción de llegada y un tiempo promedio de servicio diferente, lo que permite representar distintos comportamientos durante el proceso de atención.

A partir de la simulación, realicé análisis estadísticos para estudiar los tiempos de espera, los tiempos de servicio, la utilización de los cajeros y el comportamiento de las filas. También comparé el escenario de asignación aleatoria con una estrategia que asigna cada usuario al cajero que tiene menos usuarios en su sistema.

## Objetivos

- Representar mediante una simulación de eventos discretos el funcionamiento de un sistema de atención en un parqueadero.
- Analizar el comportamiento de las filas y los tiempos de espera de los usuarios.
- Identificar y retirar el periodo transitorio para realizar el análisis del estado estable.
- Verificar el funcionamiento del modelo y contrastar sus resultados con valores teóricos de referencia.
- Comparar dos estrategias de asignación de usuarios a los cajeros.
- Evaluar los resultados mediante estadísticas descriptivas, intervalos de confianza y pruebas de hipótesis.

## Metodología

Para desarrollar el proyecto utilicé una simulación de eventos discretos, en la que cada usuario llega al sistema, es asignado a uno de los tres cajeros y recibe atención de acuerdo con su categoría.

El modelo contempla las siguientes características:

- **Cajeros:** tres cajeros con filas independientes.
- **Categorías de usuarios:** rápido, normal, lento y muy lento.
- **Llegadas:** se generan mediante una distribución exponencial, con un tiempo promedio entre llegadas de 4,65 minutos.
- **Clasificación:** cada usuario se asigna a una categoría de acuerdo con las proporciones establecidas.
- **Tiempos de servicio:** se generan mediante distribuciones exponenciales con una media diferente para cada categoría.
- **Asignación inicial:** los usuarios se distribuyen aleatoriamente entre los tres cajeros.

Se realizaron diez réplicas de 4.800 minutos cada una. Posteriormente, se analizó el periodo transitorio para establecer el momento a partir del cual se podían estudiar los resultados del sistema en estado estable. Para el análisis principal se excluyeron los primeros 1.200 minutos de cada réplica.

## Desarrollo del proyecto

### Modelo de simulación

Se implementó el funcionamiento del sistema mediante Python, utilizando una estructura de eventos para representar las llegadas de los usuarios, la asignación a los cajeros y el inicio y finalización de los servicios.

Cada usuario conserva su categoría y sus tiempos asociados durante el proceso, lo que permite analizar posteriormente su comportamiento dentro del sistema.

### Verificación y validación

Se realizaron pruebas para comprobar que los parámetros del modelo, las categorías de usuarios, los tiempos de servicio y la asignación a los cajeros funcionaran correctamente.

También se calcularon valores teóricos de referencia y se compararon con los resultados obtenidos mediante la simulación, con el fin de evaluar la coherencia del modelo.

### Análisis del periodo transitorio

Se realizaron análisis de convergencia y por bloques para observar el comportamiento de los tiempos de espera durante las réplicas. A partir de estos resultados se estableció un periodo inicial de 1.200 minutos como tiempo de calentamiento, que se excluyó del análisis principal.

### Análisis del estado estable

Se calcularon estadísticas para estudiar el comportamiento del sistema después del periodo transitorio. Entre las medidas analizadas se encuentran:

- Cantidad de usuarios atendidos.
- Tiempo promedio de espera.
- Tiempo promedio de servicio.
- Tiempo promedio dentro del sistema.
- Porcentaje de usuarios con esperas superiores a cinco minutos.
- Utilización de cada cajero.
- Longitud promedio de las filas.
- Comportamiento de las diferentes categorías de usuarios.

### Comparación de escenarios

Se compararon dos estrategias de asignación:

- **Escenario original:** cada usuario se asigna aleatoriamente a uno de los tres cajeros.
- **Escenario mejorado:** cada usuario se asigna al cajero que tiene la menor cantidad de usuarios en su sistema, considerando tanto los que esperan como los que están siendo atendidos.

Para que la comparación fuera más consistente, ambos escenarios utilizaron las mismas secuencias de llegadas, categorías y tiempos de servicio en cada réplica.

### Análisis estadístico

Se calcularon promedios, desviaciones estándar e intervalos de confianza del 95 %. Además, se aplicaron pruebas estadísticas para evaluar las diferencias entre los escenarios y determinar si las mejoras observadas eran significativas.

## Herramientas utilizadas

- **Python:** desarrollo de la simulación y los análisis.
- **NumPy:** generación de valores aleatorios y operaciones numéricas.
- **Pandas:** organización y procesamiento de los datos.
- **Matplotlib:** elaboración de gráficas.
- **SciPy:** cálculos estadísticos y pruebas de hipótesis.
- **Visual Studio Code:** entorno de desarrollo.
- **Mermaid Live Editor:** elaboración del diagrama del procedimiento de verificación y validación.

## Resultados

La comparación de los escenarios mostró que la estrategia de asignar los usuarios al cajero con menos personas en su sistema mejoró el comportamiento de las filas.

En promedio, los resultados fueron los siguientes:

| Indicador | Asignación aleatoria | Asignación mejorada |
|---|---:|---:|
| Tiempo promedio de espera | 1,437 min | 0,204 min |
| Tiempo promedio en el sistema | 4,991 min | 3,758 min |
| Usuarios con espera superior a 5 minutos | 10,109 % | 1,431 % |
| Utilización promedio de los cajeros | 25,299 % | 25,303 % |

La estrategia mejorada permitió reducir aproximadamente un 85,80 % el tiempo promedio de espera y un 85,84 % el porcentaje de usuarios que esperaron más de cinco minutos.

Las pruebas estadísticas también mostraron diferencias significativas en los tiempos de espera y en el tiempo dentro del sistema. Por otra parte, no se identificaron diferencias estadísticamente significativas en la utilización de los cajeros.

Estos resultados muestran que una distribución más equilibrada de los usuarios puede mejorar la atención sin necesidad de aumentar la cantidad de cajeros disponibles.

## Estructura del proyecto

```text
Tangarife_Manuela_ProblemaParqueadero/
│
├── main.py
├── simulacion.py
├── simulacion_mejorada.py
├── estadisticas.py
├── graficas.py
├── diagnostico_transitorio.py
├── analisis_convergencia.py
├── analisis_bloques.py
├── analisis_estado_estable.py
├── estadisticas_estado_estable.py
├── graficar_tiempos_tipos.py
├── graficar_tipos_estado_estable.py
├── grafica_periodo_transitorio.py
├── comparar_escenarios.py
├── graficas_comparacion.py
├── verificacion_validacion.py
├── requirements.txt
│
└── resultados/
    ├── Gráficas de la simulación
    ├── Gráficas del periodo transitorio
    ├── Gráficas de comparación de escenarios
    ├── Archivos CSV con resultados y estadísticas
    └── diagrama_verificacion.html
```
## **Instalación y ejecución**

### **1. Clonar el repositorio**

```bash
git clone URL_DEL_REPOSITORIO
```

Ingresar a la carpeta del proyecto:

```bash
cd Tangarife_Manuela_ProblemaParqueadero
```

### **2. Crear un entorno virtual**

```bash
python -m venv venv
```

Activar el entorno virtual en Windows:

```bash
venv\Scripts\activate
```

### **3. Instalar las dependencias**

```bash
python -m pip install -r requirements.txt
```

### **4. Ejecutar la simulación**

Para iniciar la simulación principal:

```bash
python main.py
```

Los demás archivos Python permiten ejecutar los análisis complementarios, la generación de gráficas, la verificación del modelo y la comparación de escenarios.

Los resultados generados se almacenan en la carpeta `resultados/`.

**Nota:** Los resultados corresponden a las condiciones y los parámetros definidos para este modelo de simulación. Por lo tanto, representan el comportamiento del sistema bajo los supuestos establecidos y no necesariamente el comportamiento real de cualquier parqueadero.
