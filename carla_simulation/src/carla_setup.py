# src/carla_setup.py
import carla
import yaml

def init_world(config_file):
    """
    Inicializa el mundo de CARLA a partir de un archivo de configuración YAML.
    Devuelve directamente el objeto `carla.World`.
    """
    with open(config_file, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    host = cfg.get("host", "127.0.0.1")
    port = cfg.get("port", 2000)
    synchronous = cfg.get("synchronous", True)
    delta_seconds = cfg.get("delta_seconds", 0.05)

    client = carla.Client(host, port)
    client.set_timeout(10.0)

    # cargar mapa por defecto
    world = client.load_world("Town05_Opt")

    settings = world.get_settings()
    settings.synchronous_mode = synchronous
    settings.fixed_delta_seconds = delta_seconds
    world.apply_settings(settings)

    # eliminar actores existentes (vehículos, peatones)
    for actor in world.get_actors():
        if "vehicle." in actor.type_id or "walker." in actor.type_id:
            actor.destroy()

    return world

