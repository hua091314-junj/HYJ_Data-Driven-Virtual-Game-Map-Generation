# Python Scripts

Run these scripts from the project root.

| Script | Purpose |
|---|---|
| `download_opengameart_dataset.py` | Downloads and indexes the OpenGameArt second-source dataset. |
| `build_game_map_workflow.py` | Reads all metadata, extracts image features, runs KMeans/DBSCAN, creates plots, and writes design rules. |
| `virtual_api_generate_map_rules.py` | Simulates structured API output for map-generation rules. |
| `render_processing_effects.py` | Generates 20 stills, animation frames, contact sheet, and 60-second GIF from the rules. |
| `export_processing_maps_to_obj.py` | Converts Processing stills into individual OBJ fragments. |
| `export_combined_blender_scene_obj.py` | Combines all 20 OBJ fragments into one OBJ scene. |
| `render_obj_scene_previews.py` | Renders 3D preview images from the combined OBJ scene. |

Recommended order:

```bash
python3 python/scripts/download_opengameart_dataset.py
python3 python/scripts/build_game_map_workflow.py
python3 python/scripts/virtual_api_generate_map_rules.py
python3 python/scripts/render_processing_effects.py
python3 python/scripts/export_processing_maps_to_obj.py
python3 python/scripts/export_combined_blender_scene_obj.py
python3 python/scripts/render_obj_scene_previews.py
```

