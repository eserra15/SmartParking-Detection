Este módulo contiene los componentes esenciales para **generar los datos de simulación** utilizados en el sistema de detección de plazas de aparcamiento. Se basa en el simulador **CARLA**, que permite recrear entornos urbanos realistas y obtener imágenes con anotaciones para entrenar modelos de visión por computador.

---

## 📁 Estructura del módulo

### `actor_spawner.py`
Controla la creación y comportamiento de los **actores del entorno** (vehículos, peatones, etc.).  
- Permite generar tráfico aleatorio o controlado.  
- Configura trayectorias, velocidades y comportamientos.

### `capture.py`
Gestiona la **captura de imágenes y datos** desde las cámaras virtuales instaladas en el entorno CARLA.  
- Configura la cámara RGB y la posición del punto de vista.  
- Guarda las imágenes obtenidas junto a la información de la escena.

### `carla_setup.py`
Inicializa y configura la conexión con el servidor **CARLA**.  
- Establece el mundo, mapa y condiciones ambientales.  
- Gestiona los parámetros de simulación (tiempo, tráfico, renderizado).  
