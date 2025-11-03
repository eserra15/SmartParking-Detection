import carla
import json
import random
from pathlib import Path


def _load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(path: Path, data: dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _find_plaza(plazas_world: dict, plaza_label: str):
    return next((p for p in plazas_world["plazas"] if p["label"] == plaza_label), None)


def _select_blueprint(vehicles: dict, vehiculo_label: str, blueprint_library):
    blueprints = vehicles["blueprints"].get(vehiculo_label)
    if not blueprints:
        raise ValueError(f"Vehiculo {vehiculo_label} no definido en vehicles_catalog.json")

    mode = vehicles.get("selection", {}).get("mode", "first")
    seed = vehicles.get("selection", {}).get("random_seed", None)

    if mode == "random":
        if seed is not None:
            random.seed(seed)
        bp_id = random.choice(blueprints)
    else:
        bp_id = blueprints[0]

    return blueprint_library.find(bp_id)


def spawn_vehicle(world, plaza_label, vehiculo_label,
                  configs_dir="configs", sim_dir=None,
                  invade: bool=False, invade_dir=None):
    plazas_world = _load_json(Path(configs_dir) / "plazas_world.json")
    vehicles = _load_json(Path(configs_dir) / "vehicles_catalog.json")

    plaza = _find_plaza(plazas_world, plaza_label)
    if plaza is None:
        raise ValueError(f"Plaza {plaza_label} no encontrada en plazas_world.json")

    center = plaza["center"]
    yaw = plaza["yaw"]

    # --- logica de invasion ---
    if invade and invade_dir:
        if isinstance(invade_dir, str):
            invade_dir = [invade_dir]

        fila = plaza_label[6]
        num = int(plaza_label[7:])
        fila_opuesta = {"A": "B", "B": "A", "C": "D", "D": "C", "E": "F", "F": "E"}[fila]

        lateral_target = None
        recto_target = None

        for d in invade_dir:
            if d in ["right", "left"]:
                if fila in ["A", "C", "E"]:
                    if d == "right":
                        lateral_target = f"space_{fila}{num+1:02d}"
                    elif d == "left":
                        lateral_target = f"space_{fila}{num-1:02d}"
                elif fila in ["B", "D", "F"]:
                    if d == "right":
                        lateral_target = f"space_{fila}{num-1:02d}"
                    elif d == "left":
                        lateral_target = f"space_{fila}{num+1:02d}"
            elif d == "straight":
                recto_target = f"space_{fila_opuesta}{num:02d}"

        if lateral_target and recto_target:
            lateral_plaza = _find_plaza(plazas_world, lateral_target)
            recto_plaza = _find_plaza(plazas_world, recto_target)
            if lateral_plaza and recto_plaza:
                center = {
                    "x": 0.65*center["x"] + 0.35*recto_plaza["center"]["x"],
                    "y": 0.5*center["y"] + 0.5*lateral_plaza["center"]["y"],
                    "z": center["z"]
                }
        elif lateral_target:
            target = _find_plaza(plazas_world, lateral_target)
            if target:
                center = {
                    "x": 0.5*(center["x"] + target["center"]["x"]),
                    "y": 0.5*(center["y"] + target["center"]["y"]),
                    "z": 0.5*(center["z"] + target["center"]["z"])
                }
        elif recto_target:
            target = _find_plaza(plazas_world, recto_target)
            if target:
                center = {
                    "x": 0.65*center["x"] + 0.35*target["center"]["x"],
                    "y": 0.65*center["y"] + 0.35*target["center"]["y"],
                    "z": 0.65*center["z"] + 0.35*target["center"]["z"]
                }

    # --- blueprint y spawn ---
    blueprint_library = world.get_blueprint_library()
    vehicle_bp = _select_blueprint(vehicles, vehiculo_label, blueprint_library)

    if vehicle_bp.has_attribute("color"):
        vehicle_bp.set_attribute(
            "color",
            random.choice(vehicle_bp.get_attribute("color").recommended_values)
        )

    map_ref = world.get_map()
    ground_z = map_ref.get_spawn_points()[0].location.z

    spawn_point = carla.Transform(
        carla.Location(x=center["x"], y=center["y"], z=ground_z + 0.2),
        carla.Rotation(yaw=yaw)
    )
    vehicle = world.try_spawn_actor(vehicle_bp, spawn_point)

    if vehicle is None:
        raise RuntimeError(f"No se pudo spawnear vehiculo en plaza {plaza_label}")

    return vehicle


def remove_vehicle(world, plaza_label, configs_dir="configs", sim_dir=None, radius=2.5):
    """
    Elimina el vehiculo mas cercano al centro de la plaza indicada.
    Si la distancia es mayor al radio normal (2.5), elimina igualmente
    el mas cercano (esto cubre casos de invasion).
    """
    plazas_world = _load_json(Path(configs_dir) / "plazas_world.json")
    plaza = _find_plaza(plazas_world, plaza_label)
    if plaza is None:
        raise ValueError(f"Plaza {plaza_label} no encontrada en plazas_world.json")

    center = plaza["center"]
    center_loc = carla.Location(x=center["x"], y=center["y"], z=center["z"])

    vehicles = world.get_actors().filter("vehicle.*")
    if not vehicles:
        return False

    # Buscar el mas cercano
    closest_v = min(vehicles, key=lambda v: v.get_location().distance(center_loc))
    dist = closest_v.get_location().distance(center_loc)

    if dist <= radius or True:  # siempre elimina el mas cercano
        closest_v.destroy()
        world.tick()
        return True

    return False

