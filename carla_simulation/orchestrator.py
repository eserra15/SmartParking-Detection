# orchestrator.py
import carla
import json
import time
from pathlib import Path

from src import carla_setup, capture
from src.actor_spawner import spawn_vehicle, remove_vehicle


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def run_sim(sim_dir: str, configs_dir: str = "configs"):
    sim_path = Path(sim_dir)
    steps_path = sim_path / "steps.json"
    plazas_path = sim_path / "plazas_sim.json"
    output_path = sim_path / "output.json"
    images_dir = sim_path / "images"

    # cargar configuraciones
    steps_cfg = load_json(steps_path)
    plazas_cfg = load_json(plazas_path)
    steps = steps_cfg["steps"]

    # inicializar siempre output.json
    output = {
        "simulation_id": steps_cfg["simulation_id"],
        "plazas_estaticas": plazas_cfg.get("plazas_estaticas", []),
        "steps": []
    }
    save_json(output_path, output)

    # crear carpeta images
    images_dir.mkdir(exist_ok=True)

    # inicializar CARLA
    print("[INFO] Cargando mapa Town05_Opt ...")
    world = carla_setup.init_world(Path(configs_dir) / "sim_defaults.yaml")

    # preparar camaras y buffers
    cameras, image_buffers = capture.setup_cameras(world, images_dir)

    # mantener estado dinamico en memoria
    plazas_dinamicas = {p["label"]: p for p in plazas_cfg.get("plazas_dinamicas", [])}

    # ejecutar pasos
    for step in steps:
        step_name = step["step"]
        action = step["action"]
        print(f"[INFO] Ejecutando {step_name}: {action}")

        desc = ""
        plazas_afectadas = []

        if action["type"] == "add":
            plaza_label = action["space"]
            veh_label = action["vehiculo"]
            invade = action.get("invade", False)
            invade_dir = action.get("invade_dir", None)

            # lanzar spawner en CARLA
            spawn_vehicle(world, plaza_label, veh_label,
                          configs_dir, sim_dir,
                          invade=invade, invade_dir=invade_dir)

            # recuperar vehiculo esperado de la plaza origen
            plaza_cfg = next((p for p in plazas_cfg.get("plazas_dinamicas", []) if p["label"] == plaza_label), None)
            expected_origen = plaza_cfg.get("vehiculo") if plaza_cfg else None

            # --- logica de estado ---
            if invade:
                # invasiones (sim 3 y 4)
                dirs = invade_dir if isinstance(invade_dir, list) else [invade_dir]
                affected = {plaza_label}

                num = int(plaza_label[-2:])
                fila = plaza_label.split("_")[1][0]
                fila_opuesta = {"A": "B", "B": "A", "C": "D", "D": "C", "E": "F", "F": "E"}[fila]

                # aplicar regla de orientación correcta
                if "right" in dirs:
                    if fila in ["A", "C", "E"]:
                        affected.add(plaza_label[:-2] + f"{num+1:02d}")
                    else:  # B, D, F
                        affected.add(plaza_label[:-2] + f"{num-1:02d}")

                if "left" in dirs:
                    if fila in ["A", "C", "E"]:
                        affected.add(plaza_label[:-2] + f"{num-1:02d}")
                    else:  # B, D, F
                        affected.add(plaza_label[:-2] + f"{num+1:02d}")

                if "straight" in dirs:
                    affected.add(f"space_{fila_opuesta}{num:02d}")
                    if "right" in dirs:
                        if fila in ["A", "C", "E"]:
                            affected.add(f"space_{fila_opuesta}{num+1:02d}")
                        else:
                            affected.add(f"space_{fila_opuesta}{num-1:02d}")
                    if "left" in dirs:
                        if fila in ["A", "C", "E"]:
                            affected.add(f"space_{fila_opuesta}{num-1:02d}")
                        else:
                            affected.add(f"space_{fila_opuesta}{num+1:02d}")

                # actualizar estado dinámico
                for lbl in sorted(affected):
                    plaza_cfg_lbl = next((p for p in plazas_cfg.get("plazas_dinamicas", []) if p["label"] == lbl), None)
                    expected_lbl = plaza_cfg_lbl.get("vehiculo") if plaza_cfg_lbl else expected_origen

                    plaza = plazas_dinamicas.setdefault(lbl, {"label": lbl})
                    plaza["vehiculo"] = expected_lbl
                    plaza["estado"] = 2
                    plaza["mal_reason"] = "invade" if lbl == plaza_label else plaza_label
                    plazas_afectadas.append(dict(plaza))  # snapshot del estado actual

            else:
                # tipo correcto o incorrecto (sim 1 y 2)
                plaza = plazas_dinamicas.setdefault(plaza_label, {"label": plaza_label})
                plaza["vehiculo"] = expected_origen

                if expected_origen is not None and expected_origen != veh_label:
                    plaza["estado"] = 2
                    plaza["mal_reason"] = "tipo_incorrecto"
                else:
                    plaza["estado"] = 1
                    plaza["mal_reason"] = None

                plazas_afectadas.append(dict(plaza))

            desc = f"Añadir {veh_label} en {plaza_label}"

        elif action["type"] == "remove":
            plaza_label = action["space"]

            remove_vehicle(world, plaza_label, configs_dir, sim_dir)

            # liberar principal
            plaza = plazas_dinamicas.setdefault(plaza_label, {"label": plaza_label})
            plaza["estado"] = 0
            plaza["mal_reason"] = None
            plazas_afectadas.append(dict(plaza))

            # liberar invadidas asociadas
            for lbl, p in plazas_dinamicas.items():
                if p.get("mal_reason") == plaza_label:
                    p["estado"] = 0
                    p["mal_reason"] = None
                    plazas_afectadas.append(dict(p))

            desc = f"Retirar vehiculo en {plaza_label}"

        # guardar output
        output["steps"].append({
            "step": step_name,
            "desc": desc,
            "plazas": plazas_afectadas
        })
        save_json(output_path, output)

        # capturar imagenes
        imgs = capture.capture_step(world, cameras, image_buffers, step_name, images_dir)
        print(f"[INFO] Capturadas imagenes: {imgs}")

        for _ in range(5):
            world.tick()
            time.sleep(0.05)

    capture.destroy_cameras(cameras)
    print("[INFO] Simulacion finalizada.")

