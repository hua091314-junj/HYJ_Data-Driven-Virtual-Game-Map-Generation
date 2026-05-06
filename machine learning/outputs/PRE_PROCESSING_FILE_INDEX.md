# Pre-Processing File Index

This index lists the files prepared before the Processing visual generation stage.

## Core Scripts

| File | Purpose |
|---|---|
| `python/scripts/build_game_map_workflow.py` | Reads metadata, locates images, extracts visual features, runs KMeans/DBSCAN, generates charts and cluster design rules. |
| `python/scripts/virtual_api_generate_map_rules.py` | Creates virtual/mock API-generated design rules from cluster design rules. |

## Core Data Outputs

| File | Purpose |
|---|---|
| `python/outputs/cluster_results.csv` | Main ML output for all 1282 images. Includes dataset type, image path, KMeans cluster, DBSCAN cluster, PCA coordinates, brightness, contrast, and RGB values. |
| `python/outputs/cluster_design_rules.csv` | Converts clusters into design parameters for Processing. |
| `python/outputs/cluster_design_rules.json` | JSON version of the cluster design rules. |
| `python/outputs/api_generated_map_rules.csv` | Virtual API output. Adds terrain, path, object, biome, UI, and animation instructions. |
| `python/outputs/api_generated_map_rules.json` | JSON version of the virtual API output. |
| `python/outputs/api_rule_generation_prompt.json` | Prompt structure for replacing the virtual API with a real API later. |
| `python/outputs/workflow_summary.json` | Summary of dataset size and generated outputs. |

## Visualisation Outputs

| File | Purpose |
|---|---|
| `python/outputs/plots/dataset_size_by_type.png` | Shows image count across game map, environment, and UI datasets. |
| `python/outputs/plots/kmeans_cluster_distribution.png` | Shows the KMeans cluster distribution. |
| `python/outputs/plots/environment_biome_cluster_heatmap.png` | Shows how environment biome types distribute across clusters. |
| `python/outputs/plots/ui_type_cluster_heatmap.png` | Shows how UI types distribute across clusters. |
| `python/outputs/plots/combined_pca_projection.png` | Shows a combined PCA projection of the extracted image features. |

## Report Text Drafts

| File | Purpose |
|---|---|
| `python/outputs/pre_processing_method_comparison.md` | English method comparison: CLIP vs colour/layout features, KMeans vs DBSCAN, virtual API explanation. |
| `python/outputs/processing_prework_report.md` | Chinese/English report draft for the work completed before Processing. |
| `python/outputs/PRE_PROCESSING_FILE_INDEX.md` | This file. |

## Processing Data Copies

| File | Purpose |
|---|---|
| `processing/VirtualGameMapGenerator/data/cluster_design_rules.csv` | Processing-readable copy of design rules. |
| `processing/VirtualGameMapGenerator/data/api_generated_map_rules.csv` | Processing-readable copy of virtual API rules. |

## Short Workflow

```text
python/dataset
  -> python/scripts/build_game_map_workflow.py
  -> python/outputs/cluster_results.csv
  -> python/outputs/cluster_design_rules.csv
  -> python/scripts/virtual_api_generate_map_rules.py
  -> python/outputs/api_generated_map_rules.csv
  -> processing/VirtualGameMapGenerator
```

## Important Academic Note

The file `api_generated_map_rules.csv` is produced by a virtual/mock API script. It is useful for prototyping the workflow, but the final report should not describe it as a live API call unless it is later replaced by a real API request using an API key.
