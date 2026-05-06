# Processing Stage

This folder contains the Processing design tool and its generated outputs.

## Main Sketch

```text
processing/VirtualGameMapGenerator/VirtualGameMapGenerator.pde
```

The sketch reads cluster design rules and generates procedural virtual game maps.

## Input Data

```text
processing/VirtualGameMapGenerator/data/cluster_design_rules.csv
processing/VirtualGameMapGenerator/data/api_generated_map_rules.csv
```

## Outputs

| Path | Purpose |
|---|---|
| `outputs/stills/` | 20 map variation stills. |
| `outputs/animation_frames/` | 330 animation frames. |
| `outputs/map_variations_contact_sheet.png` | Overview of all 20 variations. |
| `outputs/virtual_game_map_generation_60s.gif` | 66-second animation preview at 5 fps. |

## Role in Two-Software Workflow

Processing is software environment 1. It transforms machine-learning rules into procedural 2D game maps. These outputs are then used by Blender as the second software stage.
