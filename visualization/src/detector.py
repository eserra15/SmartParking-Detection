# src/detector.py

import yaml
import torch
from ultralytics import YOLO
from PIL import Image
from typing import List, Dict, Any


class YoloDetector:
    def __init__(self, cfg_path: str):
        # Leer config YAML
        with open(cfg_path, "r", encoding="utf-8") as f:
            full_cfg = yaml.safe_load(f)

        cfg = full_cfg["detector"]

        # Cargar modelo YOLO
        self.model = YOLO(cfg["weights"])

        # Selección robusta de device
        requested_device = cfg.get("device", "cpu")
        if requested_device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = requested_device

        self.conf_thres = cfg.get("conf_thresh", 0.25)
        self.iou_nms = cfg.get("iou_nms", 0.45)

        # Mapeo de etiquetas desde YAML (directo: índice → nombre)
        # {0: "empty", 1: "occupied", 2: "invade"}
        self.label_map = cfg["labels"]

    def infer(self, image) -> List[Dict[str, Any]]:
        """
        Devuelve detecciones en formato estándar:
        [{"label": "empty"/"occupied"/"invade", "conf": 0.87, "polygon": [(x,y),...]}, ...]
        """
        # Si image es ruta, cargar con PIL
        if isinstance(image, str):
            img = Image.open(image)
        else:
            img = image

        results = self.model.predict(
            img,
            conf=self.conf_thres,
            iou=self.iou_nms,
            device=self.device,
            verbose=False
        )

        detections = []
        for r in results:
            for box in r.boxes:
                label_idx = int(box.cls)
                label = self.label_map.get(label_idx, "unknown")
                conf = float(box.conf)

                # BBox como polígono rectangular
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                polygon = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]

                detections.append({
                    "label": label,
                    "conf": conf,
                    "polygon": polygon
                })

        # Mostrar número total de detecciones encontradas
        print(f"[INFO] Número de detecciones: {len(detections)}")

        return detections


# --- Bloque de prueba ---
if __name__ == "__main__":
    cfg_path = "configs/detector.yaml"
    test_img = "simulations/sim_01/cam_0004/step00.png"

    print(f"[INFO] Cargando detector con config: {cfg_path}")
    detector = YoloDetector(cfg_path)
    print(f"[INFO] Ejecutando en device: {detector.device}")

    results = detector.infer(test_img)

    print("\n--- Resultados ---")
    for det in results:
        print(det)
