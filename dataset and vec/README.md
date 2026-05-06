# Python Workflow

This folder contains the data collection, machine-learning analysis, rule generation, and preview rendering scripts.

## Subfolders

| Folder | Purpose |
|---|---|
| `dataset/` | Image datasets and scraping notebooks. |
| `clip/` | Earlier CLIP / feature clustering notebooks and PCA plots. |
| `scripts/` | Main reproducible Python scripts. |
| `outputs/` | Generated CSV, JSON, plots, and method documents. |

## Main Command Sequence

```bash
python3 python/scripts/download_opengameart_dataset.py
python3 python/scripts/build_game_map_workflow.py
python3 python/scripts/virtual_api_generate_map_rules.py
python3 python/scripts/render_processing_effects.py
python3 python/scripts/export_processing_maps_to_obj.py
python3 python/scripts/export_combined_blender_scene_obj.py
python3 python/scripts/render_obj_scene_previews.py
```

## Main Data Outputs

- `outputs/cluster_results.csv`
- `outputs/cluster_design_rules.csv`
- `outputs/api_generated_map_rules.csv`
- `outputs/plots/`

