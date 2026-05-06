from __future__ import annotations

import csv
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = ROOT / "python" / "outputs" / "api_generated_map_rules.csv"
OUT_DIR = ROOT / "processing" / "outputs"
FRAMES_DIR = OUT_DIR / "animation_frames"
STILLS_DIR = OUT_DIR / "stills"
ANIMATION_GIF = OUT_DIR / "virtual_game_map_generation_60s.gif"
CONTACT_SHEET = OUT_DIR / "map_variations_contact_sheet.png"

W, H = 1280, 720
PREVIEW_W, PREVIEW_H = 960, 540


def read_rules() -> list[dict[str, str]]:
    with RULES_PATH.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_color(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


def add_alpha(img: Image.Image, shape: Image.Image, alpha: int) -> None:
    if shape.mode != "RGBA":
        shape = shape.convert("RGBA")
    layer = Image.new("RGBA", img.size, (255, 255, 255, 0))
    layer.alpha_composite(shape)
    img.alpha_composite(layer)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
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


def rounded_rect(draw: ImageDraw.ImageDraw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def add_glow(draw: ImageDraw.ImageDraw, xy, color, radius: int, strength: int = 90, rings: int = 5) -> None:
    return


def draw_scanlines(draw: ImageDraw.ImageDraw, t: float) -> None:
    return


def draw_glitch_slices(draw: ImageDraw.ImageDraw, variation: int, t: float) -> None:
    return


def draw_background(img: Image.Image, biome: dict[str, str], t: float) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    c1 = hex_to_rgb(biome["palette_1"])
    c2 = hex_to_rgb(biome["palette_2"])
    c3 = hex_to_rgb(biome["palette_3"])

    for y in range(H):
        amt = y / max(1, H - 1)
        c = lerp_color(c1, c2, amt * 0.8)
        draw.line([(0, y), (W, y)], fill=(*c, 255))

    draw.rectangle((0, 0, W, H), fill=(5, 8, 12, 88))

    random.seed(70)
    for i in range(125):
        x = (math.sin(i * 13.37 + t * 0.17) * 0.5 + 0.5) * W
        y = (math.sin(i * 7.91 + t * 0.11 + 2) * 0.5 + 0.5) * H
        r = 5 + (math.sin(i * 1.3 + t * 0.8) * 0.5 + 0.5) * 24
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(*c3, 18))


def boundary_points(kind: str, cx: float, cy: float, map_w: float, map_h: float, t: float, seed: int):
    random.seed(seed)
    if kind == "grid":
        return [
            (cx - map_w * 0.48, cy - map_h * 0.42),
            (cx + map_w * 0.48, cy - map_h * 0.42),
            (cx + map_w * 0.48, cy + map_h * 0.42),
            (cx - map_w * 0.48, cy + map_h * 0.42),
        ]
    if kind == "corridor":
        return [
            (cx - map_w * 0.48, cy - map_h * 0.18),
            (cx + map_w * 0.48, cy - map_h * 0.18),
            (cx + map_w * 0.48, cy + map_h * 0.18),
            (cx - map_w * 0.48, cy + map_h * 0.18),
        ]

    count = 16 if kind in {"radial", "fragmented"} else 12
    pts = []
    for i in range(count):
        a = math.tau * i / count
        wobble = 0.78 + 0.28 * math.sin(i * 1.7 + seed + t * 0.18)
        if kind == "radial":
            wobble = 0.75 + 0.2 * math.sin(i * 3.0 + t * 0.25)
        if kind == "fragmented":
            wobble = 0.62 + 0.35 * random.random()
        x = cx + math.cos(a) * map_w * 0.42 * wobble
        y = cy + math.sin(a) * map_h * 0.40 * wobble
        pts.append((x, y))
    return pts


def draw_map(img: Image.Image, layout: dict[str, str], biome: dict[str, str], variation: int, t: float, stage: float) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    c1 = hex_to_rgb(biome["palette_1"])
    c2 = hex_to_rgb(biome["palette_2"])
    c3 = hex_to_rgb(biome["palette_3"])
    cx, cy = W * 0.5, H * 0.52
    map_w, map_h = W * 0.72, H * 0.68

    pts = boundary_points(layout["boundary_type"], cx, cy, map_w, map_h, t, variation)
    draw.polygon(pts, fill=(*c1, int(82 * stage)))
    draw.line(pts + [pts[0]], fill=(*c3, int(210 * stage)), width=4)

    cell = 36
    random.seed(variation * 100 + 4)
    for ix in range(int(cx - map_w * 0.43), int(cx + map_w * 0.43), cell):
        for iy in range(int(cy - map_h * 0.35), int(cy + map_h * 0.35), cell):
            d = math.dist((ix, iy), (cx, cy))
            mask = (math.sin(ix * 0.024 + iy * 0.018 + variation) + 1) * 0.5
            if d < map_w * 0.42 and mask > 0.22:
                amt = (mask + math.sin(t * 0.4 + ix * 0.01) * 0.12)
                col = lerp_color(c1, c2, max(0, min(1, amt)))
                size = int(cell * (0.52 + 0.32 * (1 - float(biome["obstacle_density"]))))
                draw.rounded_rectangle(
                    (ix - size // 2, iy - size // 2, ix + size // 2, iy + size // 2),
                    radius=4,
                    fill=(*col, int(120 * stage)),
                )

    path_stage = max(0, min(1, (stage - 0.2) / 0.5))
    paths = max(3, int(float(layout["path_density"]) * 12))
    for i in range(paths):
        y = lerp(cy - map_h * 0.28, cy + map_h * 0.28, i / max(1, paths - 1))
        points = []
        for j in range(8):
            x = lerp(cx - map_w * 0.34, cx + map_w * 0.34, j / 7)
            wobble = math.sin(i * 1.91 + j * 0.83 + variation + t * 0.2) * 34
            points.append((x, y + wobble + math.sin(t * float(layout["animation_speed"]) + i) * 12))
        visible = max(2, int(len(points) * path_stage))
        if visible > 1:
            draw.line(points[:visible], fill=(*c3, 220), width=6, joint="curve")
            draw.line(points[:visible], fill=(255, 255, 255, 70), width=2, joint="curve")

    node_stage = max(0, min(1, (stage - 0.42) / 0.45))
    nodes = min(int(layout["node_count"]), 30)
    for i in range(int(nodes * node_stage)):
        a = math.tau * i / max(1, nodes) + variation * 0.11
        r = 45 + ((math.sin(i * 2.7 + variation) + 1) * 0.5) * min(map_w, map_h) * 0.35
        x = cx + math.cos(a) * r + math.sin(t * 0.5 + i) * 8
        y = cy + math.sin(a) * r + math.cos(t * 0.4 + i) * 8
        size = 9 + ((math.sin(i + t) + 1) * 0.5) * 13
        draw.ellipse((x - size, y - size, x + size, y + size), fill=(*c3, 235))
        draw.ellipse((x - size * 0.42, y - size * 0.42, x + size * 0.42, y + size * 0.42), fill=(5, 8, 12, 130))

    obstacle_stage = max(0, min(1, (stage - 0.55) / 0.4))
    random.seed(variation * 1000 + 9)
    obstacle_count = int(28 + float(biome["obstacle_density"]) * 92)
    for _ in range(int(obstacle_count * obstacle_stage)):
        x = random.uniform(cx - map_w * 0.42, cx + map_w * 0.42)
        y = random.uniform(cy - map_h * 0.34, cy + map_h * 0.34)
        if math.dist((x, y), (cx, cy)) < map_w * 0.43:
            s = random.uniform(8, 24)
            draw.rounded_rectangle((x - s + 4, y - s + 4, x + s + 4, y + s + 4), radius=4, fill=(0, 0, 0, 90))
            draw.rounded_rectangle((x - s, y - s, x + s, y + s), radius=4, fill=(*c1, 215))


def draw_ui(img: Image.Image, ui: dict[str, str], layout: dict[str, str], biome: dict[str, str], variation: int, t: float, stage: float) -> None:
    if stage <= 0:
        return
    draw = ImageDraw.Draw(img, "RGBA")
    c2 = hex_to_rgb(ui["palette_2"])
    c3 = hex_to_rgb(ui["palette_3"])
    b2 = hex_to_rgb(biome["palette_2"])

    alpha = int(180 * stage)
    rounded_rect(draw, (26, 24, 278, 176), 9, (6, 10, 16, alpha), outline=(*c2, int(180 * stage)), width=2)
    rounded_rect(draw, (W - 332, 24, W - 26, 90), 9, (6, 10, 16, alpha), outline=(*c2, int(130 * stage)), width=1)

    draw.rounded_rectangle((44, 44, 156, 156), radius=6, outline=(*c2, int(230 * stage)), width=2)
    for i in range(9):
        x = 54 + (i % 3) * 32
        y = 54 + (i // 3) * 32
        draw.rounded_rectangle((x, y, x + 22, y + 22), radius=3, fill=(*b2, int(130 * stage)))

    px = 100 + math.cos(t * float(ui["animation_speed"])) * 34
    py = 100 + math.sin(t * float(ui["animation_speed"]) * 0.8) * 34
    draw.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(*c3, 235))

    f1 = font(16, True)
    f2 = font(14)
    draw.text((174, 48), f"overlay: {ui['overlay_type']}", fill=(245, 245, 245, int(255 * stage)), font=f2)
    draw.text((174, 73), f"nodes: {layout['node_count']}", fill=(220, 220, 220, int(255 * stage)), font=f2)
    draw.text((174, 98), f"path: {float(layout['path_density']):.2f}", fill=(220, 220, 220, int(255 * stage)), font=f2)
    draw.text((W - 308, 46), f"variation {variation + 1:02d} / 20", fill=(245, 245, 245, int(255 * stage)), font=f1)

    if ui["overlay_type"] == "alert_zone" or ui["dominant_ui"] == "warning":
        pulse = 18 * math.sin(t * 2.5)
        for w in range(4):
            draw.ellipse(
                (W * 0.5 - 275 - pulse - w * 6, H * 0.52 - 170 - pulse - w * 6, W * 0.5 + 275 + pulse + w * 6, H * 0.52 + 170 + pulse + w * 6),
                outline=(255, 55, 85, int((125 - w * 20) * stage)),
                width=3,
            )


def draw_caption(img: Image.Image, layout: dict[str, str], biome: dict[str, str], ui: dict[str, str], variation: int) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    rounded_rect(draw, (26, H - 92, W - 26, H - 28), 8, (6, 9, 14, 205))
    draw.text(
        (46, H - 76),
        f"Data-driven map fragment {variation + 1:02d} | layout cluster {layout['kmeans_cluster']} | biome {biome['dominant_biome']} | UI {ui['dominant_ui']}",
        fill=(248, 248, 248, 255),
        font=font(17, True),
    )
    draw.text(
        (46, H - 51),
        "Image features -> KMeans/DBSCAN -> virtual API rules -> procedural map boundaries, paths, terrain, obstacles, and overlays.",
        fill=(195, 205, 210, 255),
        font=font(13),
    )


def render_frame(rules: list[dict[str, str]], variation: int, frame: int, total_frames: int, size=(W, H)) -> Image.Image:
    layout_rules = [r for r in rules if r["design_role"] == "layout"]
    biome_rules = [r for r in rules if r["design_role"] == "biome"]
    ui_rules = [r for r in rules if r["design_role"] == "interface"]

    layout = layout_rules[variation % len(layout_rules)]
    biome = biome_rules[(variation * 2 + 1) % len(biome_rules)]
    ui = ui_rules[(variation * 3 + 2) % len(ui_rules)]

    t = frame / 10.0
    local = (frame % max(1, total_frames // 20)) / max(1, (total_frames // 20) - 1)
    stage = min(1.0, local * 1.4)
    ui_stage = max(0, min(1, (stage - 0.68) / 0.3))

    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    draw_background(img, biome, t)
    draw_map(img, layout, biome, variation, t, stage)
    draw_ui(img, ui, layout, biome, variation, t, ui_stage)
    draw_caption(img, layout, biome, ui, variation)

    if size != (W, H):
        img = img.resize(size, Image.Resampling.LANCZOS)
    return img.convert("RGB")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    STILLS_DIR.mkdir(parents=True, exist_ok=True)
    rules = read_rules()

    # Static stills: one polished frame per variation.
    for variation in range(20):
        img = render_frame(rules, variation, frame=variation * 16 + 15, total_frames=330)
        img.save(STILLS_DIR / f"map_variation_{variation + 1:02d}.png")

    thumbs = []
    for variation in range(20):
        img = Image.open(STILLS_DIR / f"map_variation_{variation + 1:02d}.png").resize((320, 180), Image.Resampling.LANCZOS)
        thumbs.append(img)
    sheet = Image.new("RGB", (320 * 4, 180 * 5), (8, 10, 14))
    for i, thumb in enumerate(thumbs):
        x = (i % 4) * 320
        y = (i // 4) * 180
        sheet.paste(thumb, (x, y))
    sheet.save(CONTACT_SHEET)

    # Longer-than-one-minute animated GIF: 5 fps * 66 seconds = 330 frames.
    frames = []
    total_frames = 330
    for frame in range(total_frames):
        variation = int(frame / (total_frames / 20)) % 20
        img = render_frame(rules, variation, frame=frame, total_frames=total_frames, size=(PREVIEW_W, PREVIEW_H))
        frame_path = FRAMES_DIR / f"frame_{frame + 1:04d}.png"
        img.save(frame_path)
        frames.append(img)

    frames[0].save(
        ANIMATION_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=200,
        loop=0,
        optimize=True,
    )

    print(f"stills: {STILLS_DIR}")
    print(f"frames: {FRAMES_DIR}")
    print(f"animation: {ANIMATION_GIF}")
    print(f"contact_sheet: {CONTACT_SHEET}")


if __name__ == "__main__":
    main()
