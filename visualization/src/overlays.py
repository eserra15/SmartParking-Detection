# src/overlays.py

import cv2
import os
import json
import numpy as np
from pathlib import Path
from typing import Dict, Any

from detector import YoloDetector
from rules_post import assign_states
from plazas_loader import load_plazas_by_cam


COLORS = {
    "empty": (0, 255, 0),      # Verde
    "occupied": (0, 0, 255),   # Rojo
    "invade": (0, 255, 255),   # Amarillo
    "unknown": (200, 200, 200) # Gris (fallback)
}


def draw_overlay(img, final_states, plazas_main, alpha: float = 0.4):
    """Dibuja overlay sobre una imagen (array OpenCV)."""
    overlay = img.copy()

    for lbl, geom in plazas_main.items():
        polygon = geom.get("polygon", [])
        if not polygon:
            continue

        pts = np.array(polygon, np.int32).reshape((-1, 1, 2))
        estado = final_states.get(lbl, {}).get("estado", "unknown")
        conf = final_states.get(lbl, {}).get("conf", 0.0)
        color = COLORS.get(estado, (255, 255, 255))

        # Relleno semitransparente
        cv2.fillPoly(overlay, [pts], color)
        # Contorno
        cv2.polylines(img, [pts], isClosed=True, color=color, thickness=2)

        # Texto con label + estado + confianza
        cx, cy = np.mean(pts[:, 0, 0]), np.mean(pts[:, 0, 1])
        text = f"{lbl} {estado} ({conf:.2f})"
        cv2.putText(img, text, (int(cx) - 40, int(cy)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (255, 255, 255), 1, cv2.LINE_AA)

    return cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)


def process_simulation(sim_path: str, cfg_path: str, plazas_path: str):
    """
    Procesa una simulación completa:
    - Lee cámara y output.json
    - Ejecuta detección YOLO y reglas
    - Genera overlays y los guarda en /Detection
    """
    sim_dir = Path(sim_path)
    output_json = sim_dir / "output.json"

    if not output_json.exists():
        raise FileNotFoundError(f"No se encontró {output_json}")

    # Detectar carpeta de cámara (ej: cam_0004)
    cam_dirs = [d for d in sim_dir.iterdir() if d.is_dir() and d.name.startswith("cam_")]
    if not cam_dirs:
        raise FileNotFoundError(f"No se encontró carpeta de cámara en {sim_path}")
    cam_dir = cam_dirs[0]  # asumimos solo una
    cam_id = cam_dir.name

    # Carpeta de salida
    detect_dir = sim_dir / "detection"
    detect_dir.mkdir(exist_ok=True)

    print(f"[INFO] Procesando {sim_dir.name} con cámara {cam_id}")

    # Inicializar detector
    detector = YoloDetector(cfg_path)
    plazas = load_plazas_by_cam(plazas_path, cam_id)

    # Cargar output.json para obtener los pasos
    with open(output_json, "r", encoding="utf-8") as f:
        output_data = json.load(f)

    for step in output_data.get("steps", []):
        step_id = step["step"]
        img_path = cam_dir / f"{step_id}.png"

        if not img_path.exists():
            print(f"[WARN] No se encontró {img_path}, se omite")
            continue

        # Inferencia YOLO
        yolo_dets = detector.infer(str(img_path))

        # Asignar estados con YOLO
        final_states = assign_states(yolo_dets, plazas)

        # Reglas extra: si JSON marca "tipo_incorrecto", forzar a invade
        for p in step.get("plazas", []):
            lbl = p["label"]
            if p.get("estado") == 2 and p.get("mal_reason") == "tipo_incorrecto":
                if lbl in final_states:
                    final_states[lbl]["estado"] = "invade"
                    final_states[lbl]["conf"] = 1.0  # fuerza máxima confianza

        # Dibujar overlay
        img = cv2.imread(str(img_path))
        overlayed = draw_overlay(img, final_states, plazas)

        # Guardar
        out_path = detect_dir / f"{step_id}_overlay.png"
        cv2.imwrite(str(out_path), overlayed)
        print(f"[INFO] Overlay guardado en {out_path}")



# --- Bloque de prueba ---
if __name__ == "__main__":
    sim_path = "simulations/sim_01"
    cfg_path = "configs/detector.yaml"
    plazas_path = "configs/plazas_pixels.json"

    process_simulation(sim_path, cfg_path, plazas_path)
