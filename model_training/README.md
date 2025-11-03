# 🧠 Model Training

Este módulo corresponde a la **segunda etapa** del sistema de detección de plazas de aparcamiento.  
Su objetivo es **entrenar el modelo YOLO** para reconocer y clasificar las plazas como **vacías, ocupadas o invadidas** a partir de las imágenes generadas en la fase de simulación.


## ⚙️ Descripción general

El modelo utilizado es **YOLO (You Only Look Once)**, una red neuronal convolucional de tipo *one-stage detector* que realiza detección de objetos en una sola pasada.  
YOLO permite identificar y clasificar múltiples objetos en tiempo real, siendo ideal para entornos dinámicos como el reconocimiento de plazas de aparcamiento.

En este proyecto, YOLO se ha configurado para detectar tres tipos de ocupación:

| ID | Clase     | Descripción |
|----|------------|-------------|
| 0  | **Empty**  | Plaza libre |
| 1  | **Occupied** | Plaza ocupada por un vehículo |
| 2  | **Invade** | Plaza invadida parcial o completamente por otro vehículo |


## 📘 Estructura del módulo

```bash
model_training/
├── data.yaml          # Configuración del dataset (rutas, clases y número de categorías)
├── detector.pt        # Pesos finales del modelo YOLO entrenado
├── yolo.ipynb         # Notebook principal de entrenamiento y evaluación
└── data/
    ├── images/        # Imágenes de entrenamiento y validación
    │   ├── train/
    │   └── valid/
    └── labels/        # Etiquetas YOLO correspondientes a cada imagen
        ├── train/
        └── valid/
```

## 🚀 Ejecución del entrenamiento

El entrenamiento se realiza ejecutando directamente el notebook [`yolo.ipynb`](./yolo.ipynb):

```bash
python3 yolo.ipynb
```

Este notebook entrena el modelo YOLO utilizando las imágenes generadas en Carla_Simulation y produce los pesos finales del detector (detector.pt).

## 📊 Resultados generados

Durante la ejecución del notebook se generan los siguientes resultados:

- **`detector.pt`** → modelo YOLO entrenado con las tres clases (*Empty*, *Occupied*, *Invade*).  
- **Métricas de rendimiento y gráficas de entrenamiento** → registradas directamente en el notebook.

## 🧩 Relación con el proyecto

`Model_Training` constituye la **segunda etapa del sistema completo**, encargada de entrenar el modelo de detección a partir de los datos simulados por [`Carla_Simulation`](../Carla_Simulation/).  
El modelo resultante **`detector.pt`** se utiliza en la etapa de [`Visualization`](../Visualization/) para realizar las inferencias sobre nuevas imágenes.
