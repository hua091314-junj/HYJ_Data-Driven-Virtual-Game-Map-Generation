"""
Generate 3D virtual game map fragments from Processing outputs.

Workflow:
  Processing still PNGs -> Blender Python -> extruded 3D terrain fragments

Run with Blender:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python blender/scripts/generate_3d_map_fragments.py
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
PROCESSING_STILLS = ROOT / "processing" / "outputs" / "stills"
RULES_CSV = ROOT / "python" / "outputs" / "api_generated_map_rules.csv"
OUT_DIR = ROOT / "blender" / "outputs"
RENDER_DIR = OUT_DIR / "renders"
MODEL_DIR = OUT_DIR / "models"
BLEND_PATH = OUT_DIR / "virtual_game_map_fragments.blend"


GRID = 18
TILE = 0.42
MAX_HEIGHT = 1.7


def ensure_dirs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)


def read_rules() -> list[dict[str, str]]:
    with RULES_CSV.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def hex_to_rgb(value: str) -> tuple[float, float, float, float]:
    value = value.strip().lstrip("#")
    r, g, b = (int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b, 1.0)


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def make_material(name: str, color, emission: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.58
        bsdf.inputs["Metallic"].default_value = 0.08
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = color
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def sample_image_pixels(image_path: Path, grid: int = GRID):
    img = bpy.data.images.load(str(image_path), check_existing=True)
    width, height = img.size
    pixels = list(img.pixels)
    samples = []
    for gy in range(grid):
        row = []
        for gx in range(grid):
            px = int((gx + 0.5) / grid * width)
            py = int((gy + 0.5) / grid * height)
            idx = (py * width + px) * 4
            r, g, b, a = pixels[idx : idx + 4]
            brightness = (r + g + b) / 3.0
            saturation = max(r, g, b) - min(r, g, b)
            row.append((brightness, saturation, r, g, b))
        samples.append(row)
    return samples


def cube_at(name: str, location, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


def cylinder_at(name: str, location, radius: float, depth: float, mat, vertices: int = 32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def create_fragment(index: int, image_path: Path, rule: dict[str, str], x_offset: float, y_offset: float):
    palette_1 = make_material(f"fragment_{index:02d}_base", hex_to_rgb(rule["palette_1"]), 0.0)
    palette_2 = make_material(f"fragment_{index:02d}_terrain", hex_to_rgb(rule["palette_2"]), 0.05)
    palette_3 = make_material(f"fragment_{index:02d}_signal", hex_to_rgb(rule["palette_3"]), 0.9)
    dark = make_material(f"fragment_{index:02d}_dark_obstacle", (0.025, 0.028, 0.035, 1), 0.0)

    samples = sample_image_pixels(image_path)
    collection = bpy.data.collections.new(f"Map_Fragment_{index:02d}")
    bpy.context.scene.collection.children.link(collection)

    objects = []
    for gy, row in enumerate(samples):
        for gx, (brightness, saturation, r, g, b) in enumerate(row):
            if brightness < 0.08:
                continue
            height = 0.08 + (1.0 - brightness) * MAX_HEIGHT + saturation * 0.8
            if brightness > 0.72:
                height = 0.10 + saturation * 0.2
            mat = palette_2 if saturation > 0.18 else palette_1
            if brightness < 0.18:
                mat = dark

            x = x_offset + (gx - GRID / 2) * TILE
            y = y_offset + (gy - GRID / 2) * TILE
            z = height / 2
            obj = cube_at(
                f"frag_{index:02d}_tile_{gx:02d}_{gy:02d}",
                (x, y, z),
                (TILE * 0.82, TILE * 0.82, height),
                mat,
            )
            objects.append(obj)
            collection.objects.link(obj)
            bpy.context.collection.objects.unlink(obj)

    # Add route/path strokes as raised luminous lines.
    path_count = max(3, int(float(rule["path_density"]) * 7))
    for i in range(path_count):
        y = y_offset + (i - path_count / 2) * TILE * 1.4
        x_start = x_offset - GRID * TILE * 0.42
        x_end = x_offset + GRID * TILE * 0.42
        z = 1.9 + 0.05 * math.sin(index + i)
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x_start + x_end) / 2, y, z))
        line = bpy.context.object
        line.name = f"frag_{index:02d}_luminous_path_{i:02d}"
        line.dimensions = (x_end - x_start, 0.035, 0.035)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        line.rotation_euler[2] = math.sin(index * 0.7 + i) * 0.22
        line.data.materials.append(palette_3)
        collection.objects.link(line)
        bpy.context.collection.objects.unlink(line)

    # Add navigation nodes from rule node_count.
    node_count = min(12, int(rule["node_count"]))
    for i in range(node_count):
        angle = math.tau * i / max(1, node_count)
        radius = TILE * (2.0 + (i % 4) * 0.7)
        x = x_offset + math.cos(angle) * radius
        y = y_offset + math.sin(angle) * radius
        z = 2.05 + 0.08 * (i % 3)
        node = cylinder_at(f"frag_{index:02d}_node_{i:02d}", (x, y, z), 0.09, 0.12, palette_3, 24)
        collection.objects.link(node)
        bpy.context.collection.objects.unlink(node)

    # Fragment label plane represented by a thin base plate.
    base_mat = make_material(f"fragment_{index:02d}_base_plate", (0.01, 0.012, 0.016, 1), 0.0)
    plate = cube_at(
        f"frag_{index:02d}_base_plate",
        (x_offset, y_offset, -0.035),
        (GRID * TILE * 0.95, GRID * TILE * 0.95, 0.05),
        base_mat,
    )
    collection.objects.link(plate)
    bpy.context.collection.objects.unlink(plate)

    return collection


def create_scene() -> None:
    ensure_dirs()
    clear_scene()

    rules = read_rules()
    layout_rules = [r for r in rules if r["design_role"] == "layout"]
    biome_rules = [r for r in rules if r["design_role"] == "biome"]
    ui_rules = [r for r in rules if r["design_role"] == "interface"]
    stills = sorted(PROCESSING_STILLS.glob("map_variation_*.png"))

    # World setup.
    bpy.context.scene.world = bpy.data.worlds.new("Dark_Data_World") if not bpy.context.scene.world else bpy.context.scene.world
    bpy.context.scene.world.color = (0.005, 0.007, 0.011)

    for i, image_path in enumerate(stills[:20]):
        variation = i
        layout = layout_rules[variation % len(layout_rules)]
        biome = biome_rules[(variation * 2 + 1) % len(biome_rules)]
        ui = ui_rules[(variation * 3 + 2) % len(ui_rules)]
        rule = dict(layout)
        rule.update(
            {
                "palette_1": biome["palette_1"],
                "palette_2": biome["palette_2"],
                "palette_3": ui["palette_3"],
                "path_density": layout["path_density"],
                "node_count": layout["node_count"],
            }
        )

        row = i // 5
        col = i % 5
        x_offset = (col - 2) * 9.0
        y_offset = (1.5 - row) * 9.0
        create_fragment(i + 1, image_path, rule, x_offset, y_offset)

    # Lighting.
    bpy.ops.object.light_add(type="AREA", location=(0, -12, 16))
    key = bpy.context.object
    key.name = "Large softbox over map fragments"
    key.data.energy = 850
    key.data.size = 12

    bpy.ops.object.light_add(type="POINT", location=(-12, 8, 7))
    point = bpy.context.object
    point.name = "signal accent light"
    point.data.energy = 260
    point.data.color = (0.2, 0.9, 1.0)

    # Camera and animation.
    bpy.ops.object.camera_add(location=(0, -31, 24), rotation=(math.radians(58), 0, 0))
    camera = bpy.context.object
    bpy.context.scene.camera = camera
    camera.data.lens = 24

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 360
    for frame, loc, rot_z in [
        (1, (0, -31, 24), 0),
        (120, (18, -25, 20), math.radians(20)),
        (240, (-18, -25, 20), math.radians(-20)),
        (360, (0, -31, 24), 0),
    ]:
        bpy.context.scene.frame_set(frame)
        camera.location = loc
        camera.rotation_euler = (math.radians(58), 0, rot_z)
        camera.keyframe_insert(data_path="location")
        camera.keyframe_insert(data_path="rotation_euler")

    # Render setup.
    bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT"
    bpy.context.scene.eevee.taa_render_samples = 64
    bpy.context.scene.render.resolution_x = 1600
    bpy.context.scene.render.resolution_y = 900
    bpy.context.scene.view_settings.view_transform = "Filmic"
    bpy.context.scene.view_settings.look = "Medium High Contrast"
    bpy.context.scene.render.fps = 24

    # Save scene and render stills.
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))

    for frame, name in [(1, "overview_01.png"), (120, "angle_02.png"), (240, "angle_03.png")]:
        bpy.context.scene.frame_set(frame)
        bpy.context.scene.render.filepath = str(RENDER_DIR / name)
        bpy.ops.render.render(write_still=True)

    # Export a representative OBJ collection as a model evidence file.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if obj.name.startswith("frag_01_"):
            obj.select_set(True)
    bpy.context.view_layer.objects.active = next((obj for obj in bpy.data.objects if obj.select_get()), None)
    if bpy.context.view_layer.objects.active:
        bpy.ops.wm.obj_export(filepath=str(MODEL_DIR / "map_fragment_01.obj"), export_selected_objects=True)


if __name__ == "__main__":
    create_scene()

