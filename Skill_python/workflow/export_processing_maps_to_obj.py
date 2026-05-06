from __future__ import annotations

import csv
import math
from pathlib import Path

from PIL import Image


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
STILLS_DIR = ROOT / "processing" / "outputs" / "stills"
RULES_CSV = ROOT / "python" / "outputs" / "api_generated_map_rules.csv"
OUT_DIR = ROOT / "blender" / "outputs"
MODEL_DIR = OUT_DIR / "models"
PREVIEW_DIR = OUT_DIR / "previews"

GRID = 24
TILE = 0.42
MAX_HEIGHT = 2.0


def read_rules() -> list[dict[str, str]]:
    with RULES_CSV.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def hex_to_rgb255(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def rgb_to_mtl(rgb: tuple[int, int, int]) -> str:
    return f"{rgb[0] / 255:.4f} {rgb[1] / 255:.4f} {rgb[2] / 255:.4f}"


def cube_mesh(x: float, y: float, z: float, sx: float, sy: float, sz: float, start_index: int):
    x0, x1 = x - sx / 2, x + sx / 2
    y0, y1 = y - sy / 2, y + sy / 2
    z0, z1 = z, z + sz
    verts = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    faces = [
        (1, 2, 3, 4),
        (5, 8, 7, 6),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 8, 4),
        (4, 8, 5, 1),
    ]
    faces = [tuple(idx + start_index - 1 for idx in face) for face in faces]
    return verts, faces


def sample_grid(image_path: Path):
    img = Image.open(image_path).convert("RGB").resize((GRID, GRID))
    data = []
    for y in range(GRID):
        row = []
        for x in range(GRID):
            r, g, b = img.getpixel((x, y))
            brightness = (r + g + b) / (255 * 3)
            saturation = (max(r, g, b) - min(r, g, b)) / 255
            row.append((brightness, saturation, (r, g, b)))
        data.append(row)
    return data


def write_mtl(path: Path, rule: dict[str, str]) -> None:
    palette_1 = rgb_to_mtl(hex_to_rgb255(rule["palette_1"]))
    palette_2 = rgb_to_mtl(hex_to_rgb255(rule["palette_2"]))
    palette_3 = rgb_to_mtl(hex_to_rgb255(rule["palette_3"]))
    text = f"""newmtl base_palette
Kd {palette_1}
Ka 0.0200 0.0200 0.0200
Ks 0.1000 0.1000 0.1000

newmtl terrain_palette
Kd {palette_2}
Ka 0.0200 0.0200 0.0200
Ks 0.1500 0.1500 0.1500

newmtl signal_palette
Kd {palette_3}
Ka 0.0500 0.0500 0.0500
Ks 0.5000 0.5000 0.5000

newmtl dark_obstacle
Kd 0.0200 0.0220 0.0300
Ka 0.0100 0.0100 0.0100
Ks 0.2500 0.2500 0.2500
"""
    path.write_text(text, encoding="utf-8")


def export_obj(image_path: Path, rule: dict[str, str], index: int) -> Path:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    obj_path = MODEL_DIR / f"map_fragment_{index:02d}.obj"
    mtl_path = MODEL_DIR / f"map_fragment_{index:02d}.mtl"
    write_mtl(mtl_path, rule)

    samples = sample_grid(image_path)
    vertices = []
    faces_by_mat = {"base_palette": [], "terrain_palette": [], "signal_palette": [], "dark_obstacle": []}

    for gy, row in enumerate(samples):
        for gx, (brightness, saturation, rgb) in enumerate(row):
            if brightness < 0.055:
                continue
            x = (gx - GRID / 2) * TILE
            y = (GRID / 2 - gy) * TILE
            height = 0.08 + (1 - brightness) * MAX_HEIGHT + saturation * 0.85
            if brightness > 0.74:
                height = 0.10 + saturation * 0.25
            mat = "terrain_palette" if saturation > 0.18 else "base_palette"
            if brightness < 0.18:
                mat = "dark_obstacle"
            if saturation > 0.55 and brightness > 0.25:
                mat = "signal_palette"
            verts, faces = cube_mesh(x, y, 0, TILE * 0.82, TILE * 0.82, height, len(vertices) + 1)
            vertices.extend(verts)
            faces_by_mat[mat].extend(faces)

    # Add luminous paths as thin raised bars.
    path_count = max(3, int(float(rule["path_density"]) * 7))
    for i in range(path_count):
        y = (i - path_count / 2) * TILE * 1.45
        z = MAX_HEIGHT + 0.3 + 0.05 * math.sin(index + i)
        angle = math.sin(index * 0.7 + i) * 0.22
        length = GRID * TILE * 0.82
        sx, sy = length, 0.045
        # Simple unrotated line bars keep OBJ robust for import.
        verts, faces = cube_mesh(0, y, z, sx, sy, 0.06, len(vertices) + 1)
        vertices.extend(verts)
        faces_by_mat["signal_palette"].extend(faces)

    with obj_path.open("w", encoding="utf-8") as f:
        f.write(f"mtllib {mtl_path.name}\n")
        f.write(f"o map_fragment_{index:02d}\n")
        for v in vertices:
            f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
        for mat, faces in faces_by_mat.items():
            if not faces:
                continue
            f.write(f"usemtl {mat}\n")
            for face in faces:
                f.write("f " + " ".join(str(i) for i in face) + "\n")
    return obj_path


def create_preview(image_path: Path, obj_index: int) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.open(image_path).convert("RGB")
    img = img.resize((960, 540), Image.Resampling.LANCZOS)
    img.save(PREVIEW_DIR / f"map_fragment_{obj_index:02d}_source_preview.png")


def main() -> None:
    rules = read_rules()
    layout_rules = [r for r in rules if r["design_role"] == "layout"]
    biome_rules = [r for r in rules if r["design_role"] == "biome"]
    ui_rules = [r for r in rules if r["design_role"] == "interface"]
    stills = sorted(STILLS_DIR.glob("map_variation_*.png"))
    exported = []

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
        exported.append(export_obj(image_path, rule, i + 1))
        create_preview(image_path, i + 1)

    summary = OUT_DIR / "OBJ_EXPORT_SUMMARY.md"
    summary.write_text(
        "# OBJ Export Summary\n\n"
        "Twenty OBJ map fragments were generated from the Processing still images. "
        "Each OBJ uses image brightness and saturation to create extruded terrain blocks. "
        "The files are intended to be imported into Blender as the second software stage.\n\n"
        "## Files\n\n"
        + "\n".join(f"- `models/{path.name}`" for path in exported)
        + "\n",
        encoding="utf-8",
    )
    print(f"exported {len(exported)} OBJ files to {MODEL_DIR}")


if __name__ == "__main__":
    main()
