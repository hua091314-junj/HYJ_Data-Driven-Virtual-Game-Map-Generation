# Blender Workflow: Processing Maps to 3D Fragments

This folder contains the second software workflow for the project **Data-Driven Virtual Game Map Generation in Processing**.

## Why Blender

Processing is used to generate 2D virtual game maps from machine-learning rules. Blender extends this workflow by converting those 2D map outputs into 3D fragments and spatial scenes. This satisfies the assignment requirement for a multi-software workflow and shows how the same dataset-driven map logic can move from 2D procedural graphics into 3D spatial form.

## Workflow

```text
Python datasets and ML
  -> cluster_design_rules.csv
  -> Processing virtual map generator
  -> 20 PNG map variations
  -> Blender Python / OBJ export
  -> 20 3D terrain fragments
```

## Files

| File / Folder | Purpose |
|---|---|
| `scripts/generate_3d_map_fragments.py` | Blender Python script that creates a full 3D scene from Processing stills. |
| `outputs/models/map_fragment_01.obj` to `map_fragment_20.obj` | 20 OBJ map fragments generated from Processing outputs. |
| `outputs/models/*.mtl` | Materials for the OBJ files. |
| `outputs/previews/` | Source previews corresponding to each OBJ fragment. |
| `outputs/OBJ_EXPORT_SUMMARY.md` | List of generated OBJ model files. |

## Method

Each Processing map still is sampled as a grid. The script reads brightness and saturation values from the image:

| Image property | 3D effect |
|---|---|
| Brightness | Controls block height. Darker map regions become taller terrain or obstacle blocks. |
| Saturation | Controls material type and signal intensity. More saturated regions become stronger visual features. |
| Palette from cluster rules | Controls base, terrain, and signal materials. |
| Path density | Controls the number of raised path strips. |
| Node count | Controls navigation node objects in the Blender scene script. |

The result is not a manually modelled object. It is a rule-based 3D translation of the Processing map outputs.

## How to Use in Blender

Option 1: Import OBJ files manually.

1. Open Blender.
2. Go to `File > Import > Wavefront (.obj)`.
3. Import files from:

```text
blender/outputs/models/
```

4. Use the `.mtl` files for material information.
5. Arrange fragments, add lights/camera, and render views.

Option 2: Run the Blender scene script.

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python blender/scripts/generate_3d_map_fragments.py
```

Note: On this machine, Blender 5.1.1 crashes during background startup because of a Metal/GPU backend issue before the script begins. The script is still included for the formal Blender workflow, and OBJ files were generated separately so the fragments can be imported manually.

## Report Explanation

Suggested report paragraph:

> The second software stage uses Blender to translate the Processing outputs into 3D map fragments. The generated Processing maps are exported as PNG images. These images are sampled as grids, where brightness controls height and saturation controls material intensity. Darker regions become raised terrain or obstacle blocks, while high-saturation regions become signal or path features. This creates a continuous workflow from machine-learning clusters to Processing maps and then to Blender-based 3D spatial fragments.

## Current Limitation

Blender could not be run in background mode on this machine due to an application startup crash. Therefore, the workflow includes both a Blender Python script and generated OBJ assets. The OBJ files can be imported into Blender manually to complete renders or animation.

