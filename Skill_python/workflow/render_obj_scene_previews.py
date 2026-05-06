from __future__ import annotations

import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
OBJ_PATH = ROOT / "blender" / "outputs" / "virtual_game_map_20_fragments_scene.obj"
MTL_PATH = ROOT / "blender" / "outputs" / "virtual_game_map_20_fragments_scene.mtl"
RENDER_DIR = ROOT / "blender" / "outputs" / "renders"

W, H = 1800, 1100


def font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def read_mtl(path: Path) -> dict[str, tuple[int, int, int]]:
    colors: dict[str, tuple[int, int, int]] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("newmtl "):
            current = line.split(maxsplit=1)[1].strip()
        elif current and line.startswith("Kd "):
            _, r, g, b = line.split()[:4]
            colors[current] = (int(float(r) * 255), int(float(g) * 255), int(float(b) * 255))
    return colors


def read_obj(path: Path):
    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[str, list[int]]] = []
    current_mat = "base_palette"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            _, x, y, z = line.split()[:4]
            vertices.append((float(x), float(y), float(z)))
        elif line.startswith("usemtl "):
            current_mat = line.split(maxsplit=1)[1].strip()
        elif line.startswith("f "):
            idxs = [int(re.split(r"/", part)[0]) - 1 for part in line.split()[1:]]
            faces.append((current_mat, idxs))
    return vertices, faces


def rotate(v, rx: float, ry: float, rz: float):
    x, y, z = v
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    y, z = y * cx - z * sx, y * sx + z * cx
    x, z = x * cy + z * sy, -x * sy + z * cy
    x, y = x * cz - y * sz, x * sz + y * cz
    return (x, y, z)


def normal(points):
    if len(points) < 3:
        return (0, 0, 1)
    ax, ay, az = points[0]
    bx, by, bz = points[1]
    cx, cy, cz = points[2]
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
    return (nx / length, ny / length, nz / length)


def shade(color, n, light=(0.25, -0.45, 0.86)):
    lx, ly, lz = light
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    dot = max(0, n[0] * lx + n[1] * ly + n[2] * lz)
    amount = 0.38 + 0.72 * dot
    return tuple(max(0, min(255, int(c * amount))) for c in color)


def draw_background(draw: ImageDraw.ImageDraw, title: str):
    for y in range(H):
        t = y / H
        r = int(5 + 8 * t)
        g = int(8 + 14 * t)
        b = int(13 + 24 * t)
        draw.line((0, y, W, y), fill=(r, g, b))

    for x in range(0, W, 60):
        draw.line((x, 0, x, H), fill=(40, 70, 80, 26), width=1)
    for y in range(0, H, 60):
        draw.line((0, y, W, y), fill=(40, 70, 80, 26), width=1)

    draw.rounded_rectangle((38, 34, 650, 104), radius=10, fill=(5, 9, 14), outline=(122, 214, 210), width=2)
    draw.text((60, 52), title, fill=(245, 248, 250), font=font(25, True))


def render_view(name: str, rx: float, ry: float, rz: float, zoom: float, title: str):
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    mats = read_mtl(MTL_PATH)
    verts, faces = read_obj(OBJ_PATH)

    transformed = [rotate(v, rx, ry, rz) for v in verts]
    xs = [v[0] for v in transformed]
    ys = [v[1] for v in transformed]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    scale = min((W * 0.82) / (max_x - min_x), (H * 0.72) / (max_y - min_y)) * zoom
    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2

    img = Image.new("RGB", (W, H), (5, 8, 13))
    draw = ImageDraw.Draw(img, "RGBA")
    draw_background(draw, title)

    drawable = []
    for mat, face in faces:
        pts3 = [transformed[i] for i in face]
        avg_z = sum(p[2] for p in pts3) / len(pts3)
        n = normal(pts3)
        # Ignore some downward faces for a cleaner architectural render.
        if n[2] < -0.82:
            continue
        pts2 = [
            (W / 2 + (p[0] - cx) * scale, H * 0.58 - (p[1] - cy) * scale)
            for p in pts3
        ]
        color = mats.get(mat, (160, 150, 130))
        shaded = shade(color, n)
        drawable.append((avg_z, pts2, shaded, mat))

    drawable.sort(key=lambda item: item[0])
    for _, pts2, color, mat in drawable:
        alpha = 255
        if mat == "signal_palette":
            alpha = 235
        draw.polygon(pts2, fill=(*color, alpha))
        if mat == "signal_palette":
            draw.line(pts2 + [pts2[0]], fill=(245, 230, 190, 135), width=1)

    # Add a few framing labels.
    draw.rounded_rectangle((W - 440, H - 116, W - 38, H - 38), radius=10, fill=(5, 9, 14, 220), outline=(122, 214, 210, 185), width=1)
    draw.text((W - 418, H - 94), "Processing PNG -> OBJ fragments -> 3D scene", fill=(240, 244, 246), font=font(18, True))
    draw.text((W - 418, H - 68), "20 data-driven virtual game map fragments", fill=(192, 205, 210), font=font(14))

    out = RENDER_DIR / name
    img.save(out)
    print(out)


def main():
    render_view("render_overview_isometric.png", math.radians(58), 0, math.radians(-35), 1.0, "Blender Stage Render: 20 Map Fragments")
    render_view("render_low_angle.png", math.radians(68), math.radians(0), math.radians(-18), 1.12, "Low-Angle 3D Fragment Field")
    render_view("render_top_oblique.png", math.radians(48), 0, math.radians(-45), 0.92, "Oblique Top View: Procedural Map Terrain")


if __name__ == "__main__":
    main()
