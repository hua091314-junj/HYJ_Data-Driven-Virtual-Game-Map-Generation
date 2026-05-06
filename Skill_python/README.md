# Data-Driven Virtual Game Map Generation in Processing

This project transforms scraped game visual datasets into procedural virtual game maps. The workflow connects image datasets, Python machine-learning analysis, virtual API rule generation, Processing map generation, and Blender 3D fragment translation.

## Project Pipeline

```text
1. Dataset collection
   Pinterest + OpenGameArt image datasets

2. Python analysis
   feature extraction -> KMeans / DBSCAN -> PCA / Seaborn plots

3. Rule generation
   cluster_results.csv -> cluster_design_rules.csv -> virtual API map rules

4. Processing
   procedural 2D virtual game maps, 20 variations, 66-second animation

5. Blender
   Processing map PNGs -> OBJ terrain fragments -> 3D scene previews
```

## Main Folders

| Folder | Purpose |
|---|---|
| `python/dataset/` | Raw and cleaned datasets, including Pinterest datasets and OpenGameArt second-source dataset. |
| `python/scripts/` | Python scripts for downloading, analysis, virtual API generation, rendering, and OBJ export. |
| `python/outputs/` | CSV, JSON, plots, and report notes generated from the Python workflow. |
| `processing/VirtualGameMapGenerator/` | Processing sketch and data files for the procedural game map generator. |
| `processing/outputs/` | 20 map variation stills, 330 animation frames, contact sheet, and 66-second GIF preview. |
| `blender/` | Blender workflow scripts, OBJ fragments, combined OBJ scene, and 3D render previews. |
| `docs/` | Code documentation, project-status document, and two-software workflow explanation. |

## Key Outputs

| Output | Path |
|---|---|
| Unified ML result table | `python/outputs/cluster_results.csv` |
| Cluster-to-design rules | `python/outputs/cluster_design_rules.csv` |
| Virtual API map rules | `python/outputs/api_generated_map_rules.csv` |
| Seaborn / Matplotlib plots | `python/outputs/plots/` |
| 20 Processing map variations | `processing/outputs/stills/` |
| 66-second animation preview | `processing/outputs/virtual_game_map_generation_60s.gif` |
| 20 Blender/OBJ fragments | `blender/outputs/models/` |
| Combined OBJ scene | `blender/outputs/virtual_game_map_20_fragments_scene.obj` |
| 3D render previews | `blender/outputs/renders/` |
| Final report PDF | `docs/FINAL_REPORT.pdf` |
| Editable English Word report | `docs/FINAL_REPORT_EN_EDITABLE.docx` |
| Editable Chinese Word report | `docs/FINAL_REPORT_ZH_EDITABLE.docx` |
| Final deliverables index | `docs/FINAL_DELIVERABLES_INDEX.md` |

## Reproduce the Workflow

Run from the project root:

```bash
python3 python/scripts/download_opengameart_dataset.py
python3 python/scripts/build_game_map_workflow.py
python3 python/scripts/virtual_api_generate_map_rules.py
python3 python/scripts/render_processing_effects.py
python3 python/scripts/export_processing_maps_to_obj.py
python3 python/scripts/export_combined_blender_scene_obj.py
python3 python/scripts/render_obj_scene_previews.py
```

Open the Processing sketch:

```text
processing/VirtualGameMapGenerator/VirtualGameMapGenerator.pde
```

Open/import the Blender OBJ scene:

```text
blender/outputs/virtual_game_map_20_fragments_scene.obj
```

## Important Notes

- OpenGameArt has been added as the second real web/domain source.
- `api_generated_map_rules.csv` is currently produced by a virtual/mock API script, not a live API call.
- Blender command-line background mode crashes on this machine, so OBJ files and offline 3D render previews are included as stable outputs.
