# Project Structure

Use this file as a quick map of the project.

## 01 Data

```text
python/dataset/
```

Contains all image datasets.

- `game_maps/`: Pinterest game map images.
- `game_environment/`: Pinterest game environment images by biome.
- `game_ui/`: Pinterest game UI images by UI type.
- `source2_opengameart/`: OpenGameArt second-source dataset.
- `database1.ipynb`, `database2.ipynb`, `database3.ipynb`: original scraping notebooks.

## 02 Python Scripts

```text
python/scripts/
```

Main scripts:

- `download_opengameart_dataset.py`: downloads and indexes OpenGameArt assets.
- `build_game_map_workflow.py`: extracts features, runs KMeans/DBSCAN, generates plots and cluster design rules.
- `virtual_api_generate_map_rules.py`: creates virtual API map rules.
- `render_processing_effects.py`: renders Processing-style stills and GIF animation.
- `export_processing_maps_to_obj.py`: converts Processing PNGs into OBJ fragments.
- `export_combined_blender_scene_obj.py`: combines 20 OBJ fragments into one OBJ scene.
- `render_obj_scene_previews.py`: creates 3D render preview images from the OBJ scene.

## 03 Python Outputs

```text
python/outputs/
```

Important files:

- `cluster_results.csv`
- `cluster_design_rules.csv`
- `api_generated_map_rules.csv`
- `workflow_summary.json`
- `plots/`
- `processing_prework_report.md`
- `pre_processing_method_comparison.md`
- `PRE_PROCESSING_FILE_INDEX.md`

## 04 Processing

```text
processing/
```

Important folders:

- `VirtualGameMapGenerator/`: Processing sketch and input data.
- `outputs/stills/`: 20 map variation images.
- `outputs/animation_frames/`: 330 frames.
- `outputs/virtual_game_map_generation_60s.gif`: 66-second animation preview at 5 fps.
- `outputs/map_variations_contact_sheet.png`: all variations overview.

## 05 Blender

```text
blender/
```

Important files:

- `scripts/generate_3d_map_fragments.py`: Blender Python scene script.
- `outputs/models/`: 20 OBJ fragments and materials.
- `outputs/virtual_game_map_20_fragments_scene.obj`: combined scene.
- `outputs/renders/`: 3D render preview images.
- `README.md`: Blender workflow explanation.

## 06 Documentation

```text
docs/
```

Important files:

- `CODE_DOCUMENTATION.md`: full code explanation.
- `TWO_SOFTWARE_WORKFLOW.md`: Processing + Blender workflow.
- `Yijun_Processing_Game_Map_Project_Status.docx`: project-status/report draft.
- `FINAL_REPORT.pdf`: 18-page reference-style final report.
- `FINAL_REPORT_SIMPLE.pdf`: backup of the earlier short summary PDF.
- `FINAL_REPORT.md`: text version of the report content.
- `FINAL_DELIVERABLES_INDEX.md`: final submission file index.
- `PROJECT_COMPLETION_STATUS_ZH.md`: Chinese completion-status summary.
- `REFERENCES_AND_CREDITS.md`: dataset and asset source credits.
- `SUBMISSION_CHECKLIST.md`: checklist for manual upload and final submission.

Root-level docs:

- `README.md`: project overview and main commands.
- `PROJECT_STRUCTURE.md`: this folder guide.
