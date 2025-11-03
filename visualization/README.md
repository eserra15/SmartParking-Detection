# 🖼️ Visualization

Este módulo forma parte del sistema de detección de plazas de aparcamiento y corresponde a la **tercera etapa** del proyecto.  
Su objetivo es **visualizar los resultados del modelo YOLO** sobre las imágenes obtenidas durante las simulaciones, mostrando las detecciones de plazas **vacías, ocupadas e invadidas**.

## ⚙️ Entorno requerido

Para ejecutar la visualización se recomienda utilizar:

- **Sistema operativo:** Linux (Ubuntu 20.04 o superior)  
- **Python:** 3.8 o superior  
- **Bibliotecas principales:** PyTorch, Ultralytics YOLO, OpenCV, Matplotlib  

> 💡 Este módulo no define un entorno virtual específico.  
> Cada usuario puede instalar las dependencias según su configuración de Python y versión de YOLO.

## 📘 Estructura del módulo

```bash
visualization/
├── main.py                # Script principal de visualización
├── configs/
│   ├── detector.pt        # Modelo YOLO entrenado (desde Model_Training)
│   ├── detector.yaml      # Configuración del modelo YOLO
│   └── plazas_pixels.json # Coordenadas y mapeo de las plazas
└── simulations/
    ├── sim_01/
    │   ├── output.json    # Resultados de simulación (entrada)
    │   ├── cam_0004/      # Imágenes originales
    │   └── detection/     # Imágenes con las detecciones superpuestas
    ├── sim_02/
    ├── sim_03/
    └── sim_04/
```

## 🚀 Ejecución de la visualización
Para realizar la visualización, ejecuta el script principal main.py:

```bash
python3 main.py
```

El script utiliza el modelo YOLO entrenado (`detector.pt`) y los resultados generados por [`Carla_Simulation`](../Carla_Simulation/)  
para procesar las imágenes de cada simulación y generar las detecciones correspondientes.

Durante la ejecución, el sistema:

- Carga las imágenes de cada simulación desde `simulations/sim_xx/cam_XXXX/`.  
- Aplica el modelo YOLO configurado con los parámetros definidos en `configs/detector.yaml`.  
- Superpone las detecciones en las imágenes, indicando las plazas:
  - **Empty (0)** → libres  
  - **Occupied (1)** → ocupadas  
  - **Invade (2)** → invadidas  
- Guarda los resultados en la subcarpeta `detection/` correspondiente.

## 📊 Resultados generados

Al finalizar la ejecución, cada simulación contendrá:

- **`detection/`** → imágenes con las detecciones visualizadas y los *overlays* de colores.  
- **`output.json`** → actualizado con la información de detección y ocupación de cada plaza.  

Estas salidas permiten **verificar visualmente** el rendimiento del modelo y analizar si las predicciones coinciden con el estado real del entorno.

## 🧩 Relación con el proyecto

`Visualization` constituye la **tercera y última etapa del sistema completo**.  
Utiliza los resultados simulados de [`Carla_Simulation`](../Carla_Simulation/)  
y el modelo entrenado en [`Model_Training`](../Model_Training/)  
para generar visualizaciones que muestran gráficamente el desempeño del sistema de detección.
