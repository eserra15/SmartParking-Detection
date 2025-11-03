#src/plazas_loader.py

import json
from typing import Dict, Any

def load_plazas_by_cam(path: str, cam_id: str) -> Dict[str, Any]:
    """
    Carga las plazas desde plazas_pixels.json y devuelve solo las de la cámara indicada.
    Ejemplo de salida:
      {
        "space_A01": {"bbox": [...], "polygon": [...]},
        "space_A02": {"bbox": [...], "polygon": [...]},
        ...
      }
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "plazas" in data and isinstance(data["plazas"], list), "plazas_pixels.json inválido: falta 'plazas'"

    plazas_cam = {}
    for p in data["plazas"]:
        if cam_id in p["cams"]:
            plazas_cam[p["label"]] = p["cams"][cam_id]

    return plazas_cam

if __name__ == "__main__":
    # Ruta al JSON de plazas
    json_path = "configs/plazas_pixels.json"

    # Cámaras que quieres probar
    for cam_id in ["cam_0004", "cam_0005"]:
        plazas = load_plazas_by_cam(json_path, cam_id)
        print(f"[INFO] Cámara {cam_id}: {len(plazas)} plazas cargadas")
        # Mostrar las 3 primeras como ejemplo
        for label, info in list(plazas.items())[:3]:
            print(f"  {label}: {info}")

