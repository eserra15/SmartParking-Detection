# 🚗 Carla Simulation

Este módulo forma parte del sistema de detección de plazas de aparcamiento y se encarga de la **generación automática de datos** mediante el simulador **CARLA**.  
Permite crear entornos urbanos virtuales, generar tráfico simulado y capturar imágenes desde cámaras instaladas en el escenario.  
Todo el proceso está completamente automatizado: no es necesario iniciar el servidor CARLA ni configurar el entorno manualmente.


## ⚙️ Entorno requerido

Para ejecutar las simulaciones se recomienda utilizar:

- **Sistema operativo:** Linux (Ubuntu 20.04 o superior)  
- **Simulador:** [CARLA 0.9.14+](https://carla.org/) instalado y accesible desde el entorno de Python  
- **Python:** 3.8 o superior  

> 💡 Este módulo no define un entorno virtual específico.  
> Cada usuario puede gestionar las dependencias según su instalación de CARLA y versión de Python.


## 🚀 Ejecución de simulaciones

Cada simulación se encuentra dentro de la carpeta [`simulations/`](./simulations/).  
Cada una incluye un archivo `run.py`, que es el **único script que debe ejecutarse** para generar los datos de esa simulación.

### Ejemplo de ejecución

Para ejecutar la simulación `sim_01`:

```bash
cd simulations/sim_01
python3 run.py
```

Este script se encarga de:

- Invocar automáticamente al **orquestador principal** (`orchestrator.py`).  
- Inicializar el mundo y los parámetros por defecto mediante `carla_setup.py`.  
- Generar y controlar los actores del entorno a través de `actor_spawner.py`.  
- Capturar las imágenes y datos del escenario mediante `capture.py`.  

No es necesario realizar ninguna configuración adicional ni iniciar manualmente el servidor **CARLA**.


## 🧩 Flujo interno del sistema

1. `run.py` (en cada simulación) llama a `orchestrator.py`.  
2. El **orquestador** inicializa el entorno, genera los actores y lanza la captura.  
3. Los datos generados (imágenes y archivos JSON) se guardan automáticamente dentro de la carpeta de la simulación correspondiente.  


## 📊 Archivos de entrada y resultados generados

### 🧾 Archivos de entrada

Cada simulación requiere la existencia de los siguientes archivos base dentro de su carpeta:

- **`steps.json`** → Define la secuencia de pasos o acciones que seguirá la simulación.  
  Incluye eventos como añadir o retirar vehículos, y sirve como **guía fija** del flujo de ejecución.  
  Este archivo **no cambia durante la simulación**.

- **`plazas_sim.json`** → Contiene la definición inicial de las plazas de aparcamiento.  
  Incluye dos tipos:
  - `plazas_estaticas`: plazas fijas que no cambian durante la simulación.  
  - `plazas_dinamicas`: plazas cuyo estado puede variar (libre, ocupada, invadida, etc.).  

  Este archivo actúa como **base de referencia** para el estado del sistema.  
  A partir de él, el orquestador gestiona internamente las actualizaciones dinámicas del estado de cada plaza.


### 📸 Resultados generados

Durante la ejecución, el orquestador genera automáticamente los siguientes resultados dentro de la misma carpeta de simulación:

- **`images/`** → Capturas obtenidas desde las cámaras virtuales del entorno.  
- **`output.json`** → Archivo que almacena los resultados completos de la simulación, incluyendo:  
  - El estado final de cada plaza.  
  - Los pasos ejecutados (`steps`).  
  - Las modificaciones dinámicas registradas durante la simulación.  

Estos archivos representan la **salida principal del sistema de simulación**.



## 📚 Carpetas internas

- [`configs/`](./configs/)  
  Contiene los archivos de configuración general y parámetros por defecto.  

- [`src/`](./src/)  
  Incluye los scripts que gestionan la conexión con **CARLA**, la generación de actores y la captura de imágenes.  

- [`simulations/`](./simulations/)  
  Alberga las distintas simulaciones (`sim_01`, `sim_02`, etc.), cada una con su propio `run.py`.  

> Cada subcarpeta dispone de su propio README con información más detallada.


## 🧠 Relación con el proyecto

`Carla_Simulation` constituye la **primera etapa del sistema completo**, encargada de generar los datos de simulación que se utilizarán posteriormente en el módulo [`Model_Training`](../Model_Training/) para entrenar el modelo de detección.
