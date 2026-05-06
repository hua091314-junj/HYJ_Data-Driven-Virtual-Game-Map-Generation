from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT / "python" / "dataset"
OUTPUT_DIR = ROOT / "python" / "outputs"
PLOTS_DIR = OUTPUT_DIR / "plots"
PROCESSING_DATA_DIR = ROOT / "processing" / "VirtualGameMapGenerator" / "data"


DATASET_CONFIG = {
    "game_map": {
        "metadata": [DATASET_DIR / "game_maps" / "game_map_metadata.csv"],
        "image_dirs": [DATASET_DIR / "game_maps"],
        "k": 5,
    },
    "environment": {
        "metadata": sorted((DATASET_DIR / "game_environment").glob("*/*_metadata.csv")),
        "image_dirs": sorted((DATASET_DIR / "game_environment").glob("*/images")),
        "k": 7,
    },
    "game_ui": {
        "metadata": sorted((DATASET_DIR / "game_ui").glob("*/*_metadata.csv")),
        "image_dirs": sorted((DATASET_DIR / "game_ui").glob("*/images")),
        "k": 8,
    },
    "opengameart_asset": {
        "metadata": [DATASET_DIR / "source2_opengameart" / "opengameart_metadata.csv"],
        "image_dirs": [DATASET_DIR / "source2_opengameart" / "images"],
        "k": 6,
    },
}


BIOME_PALETTES = {
    "forest": ("#274C2E", "#6F9E59", "#D6C58A"),
    "desert": ("#8A6A35", "#D7A84F", "#F1DCA4"),
    "glacier": ("#355C7D", "#7FB3D5", "#E8F4F8"),
    "cave": ("#242126", "#5D4B3F", "#9A8873"),
    "cyberpunk": ("#111827", "#00D4FF", "#FF2E88"),
    "ruins": ("#4A4E3F", "#9A8F6A", "#C8B88A"),
    "city": ("#30343F", "#8D99AE", "#F2F2F2"),
    "mixed": ("#263238", "#80CBC4", "#F6BD60"),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def find_image_path(row: dict[str, str], image_dirs: list[Path]) -> Path | None:
    local_path = row.get("local_path", "")
    image_id = row.get("image_id", "")
    candidates = []

    if local_path:
        candidates.append(Path(local_path))
        candidates.append(Path(str(local_path).replace("\\", "/")).name)
    if image_id:
        for ext in (".jpg", ".jpeg", ".png"):
            candidates.append(f"{image_id}{ext}")

    for candidate in candidates:
        if isinstance(candidate, Path) and candidate.exists():
            return candidate
        name = candidate.name if isinstance(candidate, Path) else candidate
        for image_dir in image_dirs:
            possible = image_dir / name
            if possible.exists():
                return possible
    return None


def collect_records() -> list[dict[str, str]]:
    records = []
    for dataset_type, config in DATASET_CONFIG.items():
        for metadata_path in config["metadata"]:
            for row in read_csv(metadata_path):
                image_path = find_image_path(row, config["image_dirs"])
                if image_path is None:
                    continue
                biome_type = row.get("biome_type", "")
                ui_type = row.get("ui_type", "")
                if dataset_type == "environment" and not biome_type:
                    biome_type = metadata_path.parent.name
                if dataset_type == "game_ui" and not ui_type:
                    ui_type = metadata_path.parent.name
                records.append(
                    {
                        "image_id": row.get("image_id", image_path.stem),
                        "dataset_type": dataset_type,
                        "title": row.get("title", ""),
                        "keyword": row.get("keyword", ""),
                        "biome_type": biome_type,
                        "ui_type": ui_type,
                        "source": row.get("source", ""),
                        "image_url": row.get("image_url", ""),
                        "image_path": str(image_path),
                    }
                )
    return records


def image_features(path: str) -> np.ndarray:
    img = Image.open(path).convert("RGB").resize((64, 64))
    arr = np.asarray(img, dtype=np.float32) / 255.0

    mean_rgb = arr.mean(axis=(0, 1))
    std_rgb = arr.std(axis=(0, 1))
    brightness = np.array([arr.mean()], dtype=np.float32)

    hist_parts = []
    for channel in range(3):
        hist, _ = np.histogram(arr[:, :, channel], bins=8, range=(0, 1))
        hist_parts.append(hist.astype(np.float32))
    hist = np.concatenate(hist_parts)
    hist = hist / max(hist.sum(), 1)

    gray = arr.mean(axis=2)
    small = np.asarray(Image.fromarray((gray * 255).astype(np.uint8)).resize((8, 8)), dtype=np.float32) / 255.0

    grad_x = np.abs(np.diff(gray, axis=1)).mean()
    grad_y = np.abs(np.diff(gray, axis=0)).mean()
    contrast = gray.std()

    return np.concatenate(
        [
            mean_rgb,
            std_rgb,
            brightness,
            hist,
            small.flatten(),
            np.array([grad_x, grad_y, contrast], dtype=np.float32),
        ]
    )


def cluster_group(records: list[dict[str, str]], k: int) -> tuple[list[dict[str, str]], np.ndarray]:
    features = np.vstack([image_features(r["image_path"]) for r in records])
    scaled = StandardScaler().fit_transform(features)

    k = min(k, len(records))
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans_labels = kmeans.fit_predict(scaled)

    dbscan = DBSCAN(eps=6.5, min_samples=5)
    dbscan_labels = dbscan.fit_predict(scaled)

    pca = PCA(n_components=2, random_state=42)
    reduced = pca.fit_transform(scaled)

    for i, record in enumerate(records):
        record["kmeans_cluster"] = int(kmeans_labels[i])
        record["dbscan_cluster"] = int(dbscan_labels[i])
        record["pca_x"] = round(float(reduced[i, 0]), 5)
        record["pca_y"] = round(float(reduced[i, 1]), 5)
        record["brightness"] = round(float(features[i, 6]), 5)
        record["contrast"] = round(float(features[i, -1]), 5)
        record["mean_r"] = round(float(features[i, 0]), 5)
        record["mean_g"] = round(float(features[i, 1]), 5)
        record["mean_b"] = round(float(features[i, 2]), 5)
    return records, features


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fieldnames})


def rule_for_cluster(dataset_type: str, cluster_id: int, rows: list[dict[str, str]]) -> dict[str, object]:
    avg_brightness = float(np.mean([float(r["brightness"]) for r in rows]))
    avg_contrast = float(np.mean([float(r["contrast"]) for r in rows]))
    avg_r = float(np.mean([float(r["mean_r"]) for r in rows]))
    avg_g = float(np.mean([float(r["mean_g"]) for r in rows]))
    avg_b = float(np.mean([float(r["mean_b"]) for r in rows]))

    biome = Counter(r.get("biome_type", "") or "mixed" for r in rows).most_common(1)[0][0]
    ui = Counter(r.get("ui_type", "") or "none" for r in rows).most_common(1)[0][0]
    palette = BIOME_PALETTES.get(biome, BIOME_PALETTES["mixed"])

    path_density = min(0.9, max(0.15, 0.25 + avg_contrast * 1.8))
    node_count = int(5 + path_density * 20 + cluster_id)
    obstacle_density = min(0.8, max(0.1, 0.65 - avg_brightness * 0.55 + avg_contrast))
    animation_speed = round(0.45 + (cluster_id % 5) * 0.12 + avg_contrast, 3)

    boundary_types = ["island", "dungeon", "radial", "grid", "open", "corridor", "layered", "fragmented"]
    overlay_types = {
        "hud": "status_frame",
        "minimap": "corner_minimap",
        "warning": "alert_zone",
        "health_bar": "status_bar",
        "inventory": "item_grid",
        "button": "control_buttons",
        "menu": "menu_panel",
        "skill_icon": "ability_markers",
        "none": "navigation_markers",
    }

    if dataset_type == "game_map":
        role = "layout"
        fragment_rule = "Generate corridors, rooms, borders, and navigation nodes from the map cluster."
    elif dataset_type == "environment":
        role = "biome"
        fragment_rule = "Assign terrain palette, surface density, and atmosphere to generated map regions."
    elif dataset_type == "game_ui":
        role = "interface"
        fragment_rule = "Draw interactive overlays, warning markers, icons, and player-readable map signals."
    else:
        role = "asset_reference"
        fragment_rule = "Use OpenGameArt tiles and map assets as a second-source reference for terrain, tile, and object vocabulary."

    return {
        "rule_id": f"{dataset_type}_{cluster_id}",
        "dataset_type": dataset_type,
        "kmeans_cluster": cluster_id,
        "sample_count": len(rows),
        "dominant_biome": biome,
        "dominant_ui": ui,
        "design_role": role,
        "boundary_type": boundary_types[cluster_id % len(boundary_types)],
        "overlay_type": overlay_types.get(ui, "navigation_markers"),
        "path_density": round(path_density, 3),
        "node_count": node_count,
        "obstacle_density": round(obstacle_density, 3),
        "animation_speed": animation_speed,
        "palette_1": palette[0],
        "palette_2": palette[1],
        "palette_3": palette[2],
        "avg_brightness": round(avg_brightness, 3),
        "avg_contrast": round(avg_contrast, 3),
        "avg_rgb": f"{avg_r:.3f},{avg_g:.3f},{avg_b:.3f}",
        "processing_rule": fragment_rule,
    }


def build_design_rules(clustered: list[dict[str, str]]) -> list[dict[str, object]]:
    grouped = defaultdict(list)
    for row in clustered:
        grouped[(row["dataset_type"], int(row["kmeans_cluster"]))].append(row)
    return [
        rule_for_cluster(dataset_type, cluster_id, rows)
        for (dataset_type, cluster_id), rows in sorted(grouped.items())
    ]


def make_plots(clustered: list[dict[str, str]]) -> None:
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(clustered)
    df["kmeans_cluster"] = df["kmeans_cluster"].astype(int)
    df["brightness"] = df["brightness"].astype(float)
    df["contrast"] = df["contrast"].astype(float)

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(8, 4.8))
    sns.countplot(data=df, x="dataset_type", hue="dataset_type", palette="Set2", legend=False)
    plt.title("Dataset Size by Type")
    plt.xlabel("Dataset")
    plt.ylabel("Image count")
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "dataset_size_by_type.png", dpi=180)
    plt.close()

    grid = sns.FacetGrid(df, col="dataset_type", height=4, sharex=False, sharey=False)
    grid.map_dataframe(sns.countplot, x="kmeans_cluster", hue="kmeans_cluster", palette="viridis", legend=False)
    grid.set_axis_labels("KMeans cluster", "Count")
    grid.fig.suptitle("KMeans Cluster Distribution", y=1.05)
    grid.tight_layout()
    grid.savefig(PLOTS_DIR / "kmeans_cluster_distribution.png", dpi=180)
    plt.close("all")

    env = df[df["dataset_type"] == "environment"].copy()
    if not env.empty:
        pivot = pd.crosstab(env["biome_type"], env["kmeans_cluster"])
        plt.figure(figsize=(8, 5))
        sns.heatmap(pivot, annot=True, fmt="d", cmap="YlGnBu")
        plt.title("Environment Biome vs Cluster")
        plt.xlabel("KMeans cluster")
        plt.ylabel("Biome")
        plt.tight_layout()
        plt.savefig(PLOTS_DIR / "environment_biome_cluster_heatmap.png", dpi=180)
        plt.close()

    ui = df[df["dataset_type"] == "game_ui"].copy()
    if not ui.empty:
        pivot = pd.crosstab(ui["ui_type"], ui["kmeans_cluster"])
        plt.figure(figsize=(9, 5))
        sns.heatmap(pivot, annot=True, fmt="d", cmap="rocket_r")
        plt.title("UI Type vs Cluster")
        plt.xlabel("KMeans cluster")
        plt.ylabel("UI type")
        plt.tight_layout()
        plt.savefig(PLOTS_DIR / "ui_type_cluster_heatmap.png", dpi=180)
        plt.close()

    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="pca_x",
        y="pca_y",
        hue="dataset_type",
        style="dataset_type",
        alpha=0.7,
    )
    plt.title("Combined PCA Projection of Image Features")
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "combined_pca_projection.png", dpi=180)
    plt.close()


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSING_DATA_DIR.mkdir(parents=True, exist_ok=True)

    records = collect_records()
    all_clustered = []
    for dataset_type, config in DATASET_CONFIG.items():
        group = [r for r in records if r["dataset_type"] == dataset_type]
        clustered, _ = cluster_group(group, config["k"])
        all_clustered.extend(clustered)

    cluster_fields = [
        "image_id",
        "dataset_type",
        "title",
        "keyword",
        "biome_type",
        "ui_type",
        "source",
        "image_url",
        "image_path",
        "kmeans_cluster",
        "dbscan_cluster",
        "pca_x",
        "pca_y",
        "brightness",
        "contrast",
        "mean_r",
        "mean_g",
        "mean_b",
    ]
    write_csv(OUTPUT_DIR / "cluster_results.csv", all_clustered, cluster_fields)

    rules = build_design_rules(all_clustered)
    rule_fields = [
        "rule_id",
        "dataset_type",
        "kmeans_cluster",
        "sample_count",
        "dominant_biome",
        "dominant_ui",
        "design_role",
        "boundary_type",
        "overlay_type",
        "path_density",
        "node_count",
        "obstacle_density",
        "animation_speed",
        "palette_1",
        "palette_2",
        "palette_3",
        "avg_brightness",
        "avg_contrast",
        "avg_rgb",
        "processing_rule",
    ]
    write_csv(OUTPUT_DIR / "cluster_design_rules.csv", rules, rule_fields)
    write_csv(PROCESSING_DATA_DIR / "cluster_design_rules.csv", rules, rule_fields)
    with (OUTPUT_DIR / "cluster_design_rules.json").open("w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2)

    api_prompt = {
        "purpose": "Use an analytical/generative API to convert image clusters into Processing map-generation rules.",
        "input_file": "python/outputs/cluster_results.csv",
        "expected_output_file": "python/outputs/cluster_design_rules.csv",
        "prompt_template": (
            "Given this dataset type, cluster id, representative titles, dominant biome/UI type, "
            "average brightness, contrast, and RGB values, generate structured rules for a Processing "
            "virtual game map generator. Return JSON with terrain_type, path_density, node_count, "
            "obstacle_density, boundary_type, overlay_type, palette, and animation_behavior."
        ),
    }
    with (OUTPUT_DIR / "api_rule_generation_prompt.json").open("w", encoding="utf-8") as f:
        json.dump(api_prompt, f, indent=2)

    make_plots(all_clustered)

    summary = {
        "total_images": len(all_clustered),
        "by_dataset": dict(Counter(r["dataset_type"] for r in all_clustered)),
        "design_rules": len(rules),
        "outputs": [
            "python/outputs/cluster_results.csv",
            "python/outputs/cluster_design_rules.csv",
            "python/outputs/cluster_design_rules.json",
            "python/outputs/api_rule_generation_prompt.json",
            "python/outputs/plots/*.png",
            "processing/VirtualGameMapGenerator/data/cluster_design_rules.csv",
        ],
    }
    with (OUTPUT_DIR / "workflow_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
