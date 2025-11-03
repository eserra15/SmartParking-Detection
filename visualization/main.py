from pathlib import Path
import json

from src.plazas_loader import load_plazas_sim
from src.detector import YoloDetector
from src.rules_post import apply_rules  # asumimos que habrá función pública
from src.overlays import draw_overlay

def run_simulation(sim_path: Path):
    """
    Ejecuta todo el pipeline de overlays sobre una simulación concreta.
    sim_path: carpeta de la simulación (ej. simulations/sim_01)
    """
    # --- 1. Detectar cámara usada (ej. cam_0004 o cam_0005) ---
    cam_dirs = [d for d in sim_path.iterdir() if d.is_dir() and d.name.startswith("cam_")]
    if not cam_dirs:
        raise RuntimeError(f"No se encontró carpeta de cámara en {sim_path}")
    cam_dir = cam_dirs[0]   # asumimos una cámara por simulación
    cam_id = cam_dir.name   # ej. "cam_0004"

    # --- 2. Cargar definiciones de plazas ---
    plazas_cfg = load_plazas_sim("configs/plazas_pixels.json")

    # --- 3. Inicializar detector YOLO ---
    detector = YoloDetector({
        "weights": "configs/detector.pt",
        "yaml": "configs/detector.yaml",
        "conf_thres": 0.5
    })

    # --- 4. Leer output.json de la simulación ---
    output_path = sim_path / "output.json"
    with open(output_path, "r", encoding="utf-8") as f:
        output_data = json.load(f)

    # --- 5. Crear carpeta para overlays ---
    overlays_dir = sim_path / "overlays"
    overlays_dir.mkdir(exist_ok=True)

    # --- 6. Procesar cada imagen de la simulación ---
    for img_file in sorted(cam_dir.glob("*.png")):
        # 6.1 Inferencia YOLO: ocupado/libre
        detections = detector.infer(str(img_file))

        # 6.2 Aplicar reglas extra (mal aparcado, etc.)
        plazas_status = apply_rules(detections, output_data, cam_id)

        # 6.3 Dibujar overlays
        overlay_img = draw_overlay(
            str(img_file),
            plazas_cfg,
            plazas_status,
            {"cam_id": cam_id}
        )

        # 6.4 Guardar resultado
        out_file = overlays_dir / img_file.name
        overlay_img.save(str(out_file))   # suponiendo que draw_overlay devuelve objeto PIL
        print(f"[INFO] Guardado overlay: {out_file}")


if __name__ == "__main__":
    # Ejemplo de ejecución sobre sim_01
    sim_path = Path("simulations/sim_01")
    run_simulation(sim_path)
