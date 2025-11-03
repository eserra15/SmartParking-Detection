# src/capture.py

import carla
from pathlib import Path
import time
from collections import defaultdict


def setup_cameras(world, output_dir):
    """
    Spawnea las cámaras fijas al inicio y prepara un buffer de imágenes.
    Devuelve (cameras, image_buffers).
    """
    bp_lib = world.get_blueprint_library()
    cam_bp = bp_lib.find("sensor.camera.rgb")
    cam_bp.set_attribute("image_size_x", "1280")
    cam_bp.set_attribute("image_size_y", "720")
    cam_bp.set_attribute("fov", "90")

    cams_cfg = {
        "cam_0004": carla.Transform(
            carla.Location(x=-38.0, y=-10.0, z=25.0),
            carla.Rotation(pitch=-45.0, yaw=-30.0, roll=0.0)
        ),
        "cam_0005": carla.Transform(
            carla.Location(x=18.0, y=-10.0, z=25.0),
            carla.Rotation(pitch=-45.0, yaw=222.0, roll=0.0)
        ),
    }

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    cameras = {}
    image_buffers = defaultdict(list)

    for cam_id, transform in cams_cfg.items():
        cam = world.spawn_actor(cam_bp, transform)

        # cada cámara guarda frames en su buffer
        def _make_callback(cid):
            return lambda image: image_buffers[cid].append(image)

        cam.listen(_make_callback(cam_id))
        cameras[cam_id] = cam

    return cameras, image_buffers


def capture_step(world, cameras, image_buffers, step_name, output_dir, ticks_per_capture=5):
    """
    Avanza ticks y guarda el último frame de cada cámara en disco.
    Las imágenes se guardan en subcarpetas por cámara:
        images/cam_0004/step00.png
        images/cam_0005/step00.png
    """
    output_dir = Path(output_dir)
    images = {}

    # avanzar ticks para que lleguen frames
    for _ in range(ticks_per_capture):
        world.tick()
        time.sleep(0.05)

    for cam_id in cameras.keys():
        if image_buffers[cam_id]:
            img = image_buffers[cam_id].pop(-1)  # último frame disponible

            # carpeta propia de cada cámara
            cam_dir = output_dir / cam_id
            cam_dir.mkdir(parents=True, exist_ok=True)

            # archivo nombrado solo por step
            img_path = cam_dir / f"{step_name}.png"
            img.save_to_disk(str(img_path))
            images[cam_id] = str(img_path)
        else:
            print(f"[WARN] No se recibió frame de {cam_id}")

    return images


def destroy_cameras(cameras):
    """Destruye todas las cámaras al final de la simulación."""
    for cam in cameras.values():
        try:
            cam.stop()
            cam.destroy()
        except RuntimeError:
            pass
