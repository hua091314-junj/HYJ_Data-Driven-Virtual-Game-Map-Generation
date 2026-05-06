from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "python" / "outputs"
PROCESSING_DATA_DIR = ROOT / "processing" / "VirtualGameMapGenerator" / "data"

INPUT = OUTPUT_DIR / "cluster_design_rules.csv"
CSV_OUT = OUTPUT_DIR / "api_generated_map_rules.csv"
JSON_OUT = OUTPUT_DIR / "api_generated_map_rules.json"
PROCESSING_COPY = PROCESSING_DATA_DIR / "api_generated_map_rules.csv"


LAYOUT_TEMPLATES = {
    "island": {
        "terrain_type": "contained island map",
        "path_rule": "Draw one main loop with smaller paths branching toward edge resources.",
        "object_rule": "Place obstacles along the outer ring and leave the centre readable.",
        "animation": "Reveal boundary first, then grow paths inward.",
    },
    "dungeon": {
        "terrain_type": "room-and-corridor dungeon",
        "path_rule": "Generate orthogonal corridors with compact rooms and locked branches.",
        "object_rule": "Cluster walls, gates, and reward nodes at corridor intersections.",
        "animation": "Build room blocks first, then connect them with corridors.",
    },
    "radial": {
        "terrain_type": "radial hub map",
        "path_rule": "Create a central hub with spoke paths expanding to outer zones.",
        "object_rule": "Place key landmarks near the hub and secondary nodes on spokes.",
        "animation": "Pulse outward from the centre and activate each spoke in sequence.",
    },
    "grid": {
        "terrain_type": "tactical grid map",
        "path_rule": "Use a regular grid with selective blocked cells and diagonal shortcuts.",
        "object_rule": "Distribute obstacles evenly to create tactical movement choices.",
        "animation": "Scan rows and columns into view like a minimap loading.",
    },
    "open": {
        "terrain_type": "open exploration field",
        "path_rule": "Use soft curved paths and large readable exploration zones.",
        "object_rule": "Scatter landmarks loosely and create low-density terrain noise.",
        "animation": "Fade in terrain regions before drawing optional trails.",
    },
    "corridor": {
        "terrain_type": "linear corridor level",
        "path_rule": "Generate one dominant route with narrow side branches.",
        "object_rule": "Use gates, warnings, and resources to pace movement along the route.",
        "animation": "Move camera or highlight along the main route from start to end.",
    },
    "layered": {
        "terrain_type": "layered multi-zone map",
        "path_rule": "Stack regions as bands and connect them with vertical transitions.",
        "object_rule": "Assign each band a different density and biome condition.",
        "animation": "Reveal layers from bottom to top with changing biome colours.",
    },
    "fragmented": {
        "terrain_type": "fragmented floating map",
        "path_rule": "Generate separated map islands connected by bridges or portals.",
        "object_rule": "Place UI markers at broken edges to guide navigation.",
        "animation": "Assemble fragments from scattered positions into a playable map.",
    },
}


BIOME_ATMOSPHERE = {
    "forest": "dense organic terrain, green palette, soft paths, hidden nodes",
    "desert": "dry open terrain, warm palette, exposed paths, sparse landmarks",
    "glacier": "cold reflective terrain, pale palette, fragile paths, smooth obstacles",
    "cave": "dark enclosed terrain, low brightness, narrow passages, high contrast",
    "cyberpunk": "neon urban terrain, strong contrast, signal overlays, vertical density",
    "ruins": "broken stone terrain, muted palette, fragmented paths, historical debris",
    "city": "urban grid terrain, grey palette, hard boundaries, dense intersections",
    "mixed": "hybrid terrain, mixed palette, adaptable path and object rules",
}


UI_BEHAVIOUR = {
    "hud": "frame the map with status panels and readable player information",
    "health_bar": "add status bars and risk indicators near dangerous regions",
    "inventory": "use item slots as collectible nodes or resource rooms",
    "skill_icon": "turn icons into ability markers placed at special nodes",
    "minimap": "draw a small overview map that echoes the generated layout",
    "button": "use button shapes as control points or interactive gates",
    "menu": "use menu panels as pause/selection overlays between variations",
    "warning": "add alert zones, red pulses, and hazard markers",
    "none": "use neutral navigation markers and simple node labels",
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fieldnames})


def virtual_api_response(row: dict[str, str]) -> dict[str, object]:
    boundary = row["boundary_type"]
    biome = row["dominant_biome"]
    ui = row["dominant_ui"]
    layout = LAYOUT_TEMPLATES.get(boundary, LAYOUT_TEMPLATES["open"])

    prompt = (
        f"Dataset type: {row['dataset_type']}. Cluster: {row['kmeans_cluster']}. "
        f"Design role: {row['design_role']}. Boundary type: {boundary}. "
        f"Dominant biome: {biome}. Dominant UI: {ui}. "
        f"Path density: {row['path_density']}. Node count: {row['node_count']}. "
        f"Obstacle density: {row['obstacle_density']}. "
        "Generate Processing map design rules."
    )

    return {
        "virtual_api_model": "mock-structured-design-agent-v1",
        "virtual_api_note": "Simulated API output for workflow prototyping; replace with a real API call before claiming live API use.",
        "api_prompt": prompt,
        "terrain_type": layout["terrain_type"],
        "path_generation_rule": layout["path_rule"],
        "object_placement_rule": layout["object_rule"],
        "biome_atmosphere_rule": BIOME_ATMOSPHERE.get(biome, BIOME_ATMOSPHERE["mixed"]),
        "ui_overlay_rule": UI_BEHAVIOUR.get(ui, UI_BEHAVIOUR["none"]),
        "animation_behavior": layout["animation"],
        "processing_instruction": (
            f"Use palette {row['palette_1']}, {row['palette_2']}, {row['palette_3']}; "
            f"draw {layout['terrain_type']} with path density {row['path_density']}, "
            f"{row['node_count']} navigation nodes, and obstacle density {row['obstacle_density']}."
        ),
    }


def main() -> None:
    rows = read_rows(INPUT)
    enriched = []
    for row in rows:
        enriched_row = dict(row)
        enriched_row.update(virtual_api_response(row))
        enriched.append(enriched_row)

    fieldnames = list(enriched[0].keys())
    write_csv(CSV_OUT, enriched, fieldnames)
    write_csv(PROCESSING_COPY, enriched, fieldnames)
    with JSON_OUT.open("w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2)

    print(
        json.dumps(
            {
                "rules_generated": len(enriched),
                "csv": str(CSV_OUT),
                "json": str(JSON_OUT),
                "processing_copy": str(PROCESSING_COPY),
                "note": "These are virtual/mock API outputs for prototyping.",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
