# src/rules_post.py

from typing import Dict, Any, List
from shapely.geometry import Polygon
from pathlib import Path
import json

# --- Función principal ---
def assign_states(yolo_dets: List[Dict[str, Any]],
                  plazas: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """
    Asigna estados a cada plaza en base a detecciones YOLO (empty, occupied, invade).
    Usa el IoU entre detecciones y polígonos de plazas para decidir asignación.
    """

    # Inicializamos todas las plazas como "unknown"
    states = {lbl: {"estado": "unknown", "conf": 0.0} for lbl in plazas.keys()}

    plazas_polys = {
        lbl: Polygon(geom.get("polygon", []))
        for lbl, geom in plazas.items() if geom.get("polygon")
    }

    for det in yolo_dets:
        label = det["label"]      # "empty", "occupied" o "invade"
        conf = det["conf"]
        det_poly = Polygon(det["polygon"])

        best_match, best_iou = None, 0.0
        for lbl, poly in plazas_polys.items():
            inter_area = det_poly.intersection(poly).area
            union_area = det_poly.union(poly).area
            iou = inter_area / union_area if union_area > 0 else 0

            if iou > best_iou:
                best_iou = iou
                best_match = lbl

        if best_match:
            # Si esta predicción es más confiable, reemplazamos
            if conf > states[best_match]["conf"]:
                states[best_match] = {"estado": label, "conf": conf}

    # Ahora, cualquier plaza que no haya recibido detección queda como empty con conf=0
    for lbl, info in states.items():
        if info["estado"] == "unknown":
            states[lbl] = {"estado": "empty", "conf": 0.0}

    return states


# --- Bloque de prueba ---
if __name__ == "__main__":
    import sys
    sys.path.append(str(Path(__file__).resolve().parents[1]))

    from detector import YoloDetector
    from plazas_loader import load_plazas_by_cam

    cfg_path = "configs/detector.yaml"
    img_path = "simulations/sim_02/cam_0004/step00.png"
    plazas_path = "configs/plazas_pixels.json"

    print(f"[INFO] Probando assign_states con {img_path}")

    detector = YoloDetector(cfg_path)
    yolo_dets = detector.infer(img_path)

    plazas = load_plazas_by_cam(plazas_path, "cam_0004")

    final_states = assign_states(yolo_dets, plazas)

    counts = {"empty": 0, "occupied": 0, "invade": 0}
    for info in final_states.values():
        counts[info["estado"]] += 1

    print("\n--- Resumen final ---")
    print(f"Plazas totales: {len(final_states)}")
    for k, v in counts.items():
        print(f"{k}: {v}")

    print("\nEjemplos:")
    for lbl, info in list(final_states.items())[:20]:
        print(lbl, info)
