# 🚗 Intelligent Parking Detection System using CARLA and YOLO

Este proyecto implementa un **sistema de detección automática de plazas de aparcamiento** basado en visión por computador.  
Combina el simulador **CARLA** para la generación de datos sintéticos y el modelo **YOLO** para el entrenamiento y detección en tiempo real de plazas **libres, ocupadas o invadidas**.

El sistema está dividido en tres módulos principales:

1. [`Carla_Simulation`](./Carla_Simulation/) → Generación de datos simulados.  
2. [`Model_Training`](./Model_Training/) → Entrenamiento del modelo YOLO.  
3. [`Visualization`](./Visualization/) → Visualización de resultados y detecciones.


## 🧩 Arquitectura general

```bash
project_root/
├── Carla_Simulation/     # Generación automática de datos mediante CARLA
├── Model_Training/       # Entrenamiento del modelo YOLO
├── Visualization/        # Inferencia y visualización de resultados
└── README.md             # Documentación principal del proyecto
```

Cada módulo cuenta con su propio `README.md`, que detalla su estructura y forma de ejecución.

## ⚙️ Requisitos generales

- **Sistema operativo:** Linux (Ubuntu 20.04 o superior)  
- **Python:** 3.8 o superior  
- **Bibliotecas principales:**  
  - PyTorch  
  - Ultralytics YOLO  
  - OpenCV  
  - NumPy  
  - Matplotlib  
  - CARLA API  

> 💡 Se recomienda ejecutar el proyecto en un entorno Linux con una instalación funcional de CARLA y soporte GPU para acelerar el entrenamiento.


## 🚀 Flujo de ejecución del sistema

El flujo completo del sistema se divide en tres fases principales:

1. **Generación de datos (`Carla_Simulation`)**  
   - Se crean entornos urbanos simulados en CARLA.  
   - Se capturan imágenes y anotaciones de plazas de aparcamiento.  
   - Los resultados se almacenan en carpetas independientes (`sim_01`, `sim_02`, etc.).  

2. **Entrenamiento del modelo (`Model_Training`)**  
   - Se entrena un modelo YOLO utilizando los datos simulados.  
   - El modelo aprende a identificar plazas libres, ocupadas e invadidas.  
   - El resultado es un modelo entrenado (`detector.pt`).  

3. **Visualización y validación (`Visualization`)**  
   - Se aplica el modelo YOLO a nuevas imágenes de simulación.  
   - Se generan visualizaciones con detecciones superpuestas.  
   - Los resultados se guardan en carpetas `detection/` para cada simulación.  

---

## 📊 Clases detectadas

El sistema distingue tres tipos de plazas de aparcamiento:

| ID | Clase      | Descripción |
|----|-------------|-------------|
| 0  | **Empty**   | Plaza libre |
| 1  | **Occupied**| Plaza ocupada |
| 2  | **Invade**  | Plaza invadida parcial o completamente |


## 📦 Salidas finales del sistema

Tras completar las tres etapas, se obtienen:

- Un **modelo YOLO entrenado** (`detector.pt`).  
- Un conjunto de **imágenes procesadas** con las detecciones visuales.  
- Archivos **`output.json`** con el estado de cada plaza por simulación.  

Estos resultados permiten **evaluar el rendimiento del sistema** y analizar la **precisión del detector**.


## 🧠 Objetivo académico

Este proyecto ha sido desarrollado como parte del  
**Trabajo Fin de Grado (TFG)** en la *Universidad Carlos III de Madrid (UC3M)*,  
dentro del área de **visión por computador y sistemas inteligentes**.
