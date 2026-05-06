# Pre-Processing Method Comparison

Project title: **Data-Driven Virtual Game Map Generation in Processing**

This document explains the analysis steps completed before building the Processing visual system.

## Dataset Structure

The current project uses three visual datasets:

| Dataset | Elements | Role in the map generator |
|---|---:|---|
| Game maps | 220 | Layout, boundary type, path structure, node distribution |
| Game environments | 256 | Biome, atmosphere, palette, terrain density |
| Game UI | 806 | Minimap, HUD, warning markers, icons, overlay logic |

Together, these datasets create a layered reading of virtual game maps. The map dataset provides spatial organisation, the environment dataset provides atmospheric and material rules, and the UI dataset provides player-facing information systems.

## Vectorisation Comparison

### CLIP Embeddings

The original `gamemapclip.ipynb` uses CLIP ViT-B/32 to vectorise game map images. CLIP is useful because game maps often contain semantic layout cues that are not only based on colour. A dark dungeon map and a bright fantasy map may both share a similar room-and-corridor logic, and CLIP is better at capturing this type of semantic similarity.

Advantages:

- Good for semantic similarity across visually different images.
- Useful for matching images to text descriptions or design labels.
- Better suited to cross-domain translation, such as image cluster to map rule.

Limitations:

- Heavier to run and requires additional model dependencies.
- Less transparent than simple colour or geometry features.
- May cluster by image content that is not directly useful for Processing geometry.

### Colour and Layout Features

The new workflow script extracts mean RGB, RGB standard deviation, brightness, colour histograms, reduced layout pixels, edge direction, and contrast. These features are simpler than CLIP but directly useful for procedural generation.

Advantages:

- Easy to explain in the report.
- Directly connects to Processing parameters such as palette, obstacle density, path density, and terrain texture.
- Works consistently across maps, environments, and UI images.

Limitations:

- Less semantically aware than CLIP.
- May group visually similar images even when their gameplay function is different.
- Cannot understand high-level concepts such as dungeon, minimap, or cyberpunk without metadata support.

### Project Decision

The project uses both approaches conceptually. CLIP is retained as the semantic vectorisation method for game map layouts, while colour/layout features are used to produce stable numerical parameters for Processing. This combination supports both interpretation and generation: CLIP helps identify map families, while colour/layout features become direct procedural controls.

## Machine Learning Comparison

### KMeans

KMeans is used as the main clustering method. It groups images into a fixed number of clusters for each dataset type:

- Game maps: 5 clusters
- Environments: 7 clusters
- UI images: 8 clusters

KMeans is useful for this project because Processing needs a clear set of map-generation rules. Each cluster can become one design rule, such as a radial map, dungeon map, open map, warning overlay, or biome condition.

Advantages:

- Produces clear and stable cluster labels.
- Easy to turn into 20 map design rules.
- Works well for generating controlled variations.

Limitations:

- Requires the number of clusters to be chosen manually.
- Forces every image into a cluster, even if it is unusual.
- Cluster boundaries can be artificial.

### DBSCAN

DBSCAN is included as a second machine learning comparison. Unlike KMeans, it does not require a fixed number of clusters. It groups dense areas and marks unusual images as noise using label `-1`.

Advantages:

- Can detect outliers and unusual visual examples.
- Does not require a predefined number of clusters.
- Useful for identifying images that may not fit the main design system.

Limitations:

- Sensitive to parameter choices such as `eps` and `min_samples`.
- With mixed visual datasets, many images can become noise.
- Less convenient for generating a fixed set of Processing variations.

### Project Decision

KMeans is used as the main design-driving model because it creates a stable number of clusters that can be translated into Processing rules. DBSCAN is used as a comparative analytical model to identify outliers and test whether the visual datasets contain dense natural groups.

## Virtual API Interaction

Because no live API key is currently available, the project includes a virtual/mock API script:

`python/scripts/virtual_api_generate_map_rules.py`

This script simulates the structure of an analytical API response. It reads cluster design rules and generates structured outputs:

- terrain type
- path generation rule
- object placement rule
- biome atmosphere rule
- UI overlay rule
- animation behaviour
- Processing instruction

Important note: this is a simulated API workflow for prototyping. In the final submission, it should be replaced by a real API call if the report claims live API interaction.

## Outputs Produced Before Processing

| Output | Function |
|---|---|
| `cluster_results.csv` | Unified table for 1282 analysed images |
| `cluster_design_rules.csv` | Cluster-to-design rules used by Processing |
| `api_generated_map_rules.csv` | Virtual API-generated map rules |
| `api_generated_map_rules.json` | JSON version of virtual API output |
| `dataset_size_by_type.png` | Dataset count chart |
| `kmeans_cluster_distribution.png` | Cluster distribution chart |
| `environment_biome_cluster_heatmap.png` | Environment cluster heatmap |
| `ui_type_cluster_heatmap.png` | UI cluster heatmap |
| `combined_pca_projection.png` | PCA projection of extracted image features |

## Transition to Processing

The Processing sketch uses the generated design rules as input. Instead of manually designing every map, the sketch reads numerical and textual parameters from the CSV files. These parameters control:

- map boundary type
- path density
- node count
- obstacle density
- biome colour palette
- UI overlay behaviour
- animation speed

This creates a continuous workflow from scraped image datasets to machine learning outputs and finally to procedural virtual game map generation.
