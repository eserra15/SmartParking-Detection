# README — Simulaciones

Este directorio contiene las **simulaciones unitarias** para validar el sistema de detección de plazas de aparcamiento.

---

## 📂 Estructura de cada simulación `sim_XX/`

- **`plazas_sim.json`**  
  - Define el estado inicial de la simulación.  
  - Separa entre:  
    - `plazas_estaticas`: plazas que siempre permanecen ocupadas correctamente (`estado=1`, `vehiculo=null`).  
    - `plazas_dinamicas`: plazas que pueden cambiar durante la simulación (empiezan libres y se llenan con los pasos definidos en `steps.json`).  

- **`steps.json`**  
  - Define el **guion de acciones** de la simulación, con un identificador de paso (`step00`, `step01`, …).  
  - Solo existen **dos acciones**:  
    - `"add"` → añadir un vehículo en una plaza.  
      - Atributos:  
        - `"space"` → plaza objetivo.  
        - `"vehiculo"` → tipo de vehículo (ej. taxi, turismo).  
        - `"invade": true/false` → indica si la acción implica invasión. Por defecto, invade será false.
    - `"remove"` → retirar un vehículo de una plaza.  

📖 **Ejemplo**  
  ```json
  {
    "simulation_id": "sim_01",
    "steps": [
      {"step": "step00", "action": {"type": "add", "space": "space_A04", "vehiculo": "taxi"}},
      {"step": "step01", "action": {"type": "remove", "space": "space_A04"}}
    ]
  }
  ```

- **`output.json`**  
  - Se genera tras la ejecución.  
  - Contiene:  
    - `simulation_id`.  
    - Copia de las `plazas_estaticas`.  
    - Evolución de la simulación paso a paso (`steps`), con:  
      - identificador (`stepXX`),  
      - descripción (`desc`),  
      - estado de plazas dinámicas (incluyendo `estado`, `vehiculo`, `mal_reason` cuando aplica).  

📖 **Ejemplo**  
  ```json
  {
    "simulation_id": "sim_01",
    "plazas_estaticas": [
        {"label": "space_A02", "estado": 1, "vehiculo": null},
        {"label": "space_A03", "estado": 1, "vehiculo": null}
        // ... resto de plazas estáticas
    ],
    "steps": [
        {
        "step": "step00",
        "desc": "Añadir taxi en A04",
        "plazas": [
            {"label": "space_A04", "estado": 1, "vehiculo": "taxi", "mal_reason": null}
        ]
        },
        {
        "step": "step01",
        "desc": "Retirar taxi en A04",
        "plazas": []
        }
    ]
  }
  ```

- **`images/`**  
  - Contiene una carpeta por cada cámara usada en la simulación (ej. `cam_0004`, `cam_0005`).  
  - Dentro de cada carpeta se almacenan las imágenes originales y sus overlays:  
    - `step00.png` → imagen original del paso 0.  
    - `step00_overlay.png` → imagen con overlay correspondiente.  
    - `step01.png`, `step01_overlay.png`, …  

- **`run.py`**  
  - Orquestador de la simulación.  
  - Lee `plazas_sim.json` y `steps.json`.  
  - Genera `output.json` e imágenes con overlays en `images/`.  

---

## 🎬 Simulaciones disponibles

- **sim_01**  
  - Aparcar un **taxi en una plaza permitida** (A04).  
  - Luego retirarlo.  
  - Secuencia: `step00` (add, invade=false) → `step01` (remove).  

- **sim_02**  
  - Aparcar un **taxi en una plaza NO permitida** (A05 reservada PMR).  
  - Luego retirarlo.  
  - Secuencia: `step00` (add, invade=false, mal_reason=tipo_incorrecto) → `step01` (remove).  

- **sim_03**  
  - Comprobación de **invasiones simples** en filas enfrentadas E y F:  
    - Taxi en **E05** invadiendo derecha (E06), izquierda (E04), y frente (F05).  
    - Taxi en **F05** invadiendo derecha (F04), izquierda (F06), y frente (E05).  
  - Cada invasión seguida de su retirada.  
  - Secuencia total: **12 pasos** (`step00` a `step11`).  

