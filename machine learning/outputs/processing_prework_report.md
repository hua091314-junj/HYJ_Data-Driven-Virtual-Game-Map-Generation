# Processing 前期工作报告草稿

## Project Brief

本项目的方向是 **Data-Driven Virtual Game Map Generation in Processing**。项目不是设计未来游戏城市，而是通过收集、向量化和聚类游戏视觉数据，将机器学习结果转化为 Processing 中的虚拟游戏地图生成规则。

核心目标：

> Transform machine learning outputs, including embeddings and clusters, into a Processing-based procedural system for virtual game map generation.

中文说明：

> 将机器学习输出，包括图像嵌入、视觉特征和聚类结果，转化为一个基于 Processing 的程序化虚拟游戏地图生成系统。

## 1. Web Scraping and Dataset Collection

当前项目已经整理出三个主要图像数据集：

| Dataset | 内容 | 数量 | 在设计系统中的作用 |
|---|---:|---:|---|
| Game maps | RPG 地图、俯视地图、地下城布局、地图结构图 | 220 | 提供地图边界、路径结构、节点分布和空间组织逻辑 |
| Game environments | forest、desert、glacier、cave、cyberpunk、ruins、city | 256 | 提供 biome、色彩、氛围、地形密度和材质逻辑 |
| Game UI | HUD、minimap、warning、inventory、button、menu、skill icon、health bar | 806 | 提供界面层、导航层、警告标记、图标和 player feedback |

这些数据共同构成虚拟游戏地图的三个层级：

1. **Spatial layer**：由 game map 数据控制。
2. **Atmospheric layer**：由 game environment 数据控制。
3. **Interface layer**：由 game UI 数据控制。

## 2. Dataset Vectorisation

项目使用了两类向量化方法。

第一类是 CLIP embedding。原始 notebook `gamemapclip.ipynb` 使用 CLIP ViT-B/32 对 game map 图像进行向量化。CLIP 的优势在于它能捕捉图像的语义关系，因此适合分析不同地图图像之间的空间类型相似性。

第二类是 colour/layout vectorisation。新的统一脚本 `build_game_map_workflow.py` 从所有图像中提取以下特征：

- mean RGB
- RGB standard deviation
- brightness
- colour histogram
- low-resolution layout vector
- edge/contrast features

这些特征可以直接转化为 Processing 参数，例如 colour palette、path density、obstacle density 和 terrain texture。

## 3. Machine Learning

项目目前包含两种机器学习方法：

### KMeans

KMeans 是主要的设计驱动模型。它将三个数据集分别聚类：

- game map: 5 clusters
- environment: 7 clusters
- game UI: 8 clusters

每个 cluster 会被转化为一条设计规则。例如，某个 game map cluster 可以控制地图是 radial、grid、dungeon、island 或 corridor 类型。

### DBSCAN

DBSCAN 被用作对比模型。它不需要预先设定 cluster 数量，可以识别密集图像群和异常图像。虽然 DBSCAN 对生成固定数量的 Processing variation 不如 KMeans 稳定，但它可以帮助识别噪声图像和特殊样本。

### 方法对比

KMeans 更适合作为设计工具的输入，因为它能稳定输出固定数量的 cluster，方便生成 20 个 map variation。DBSCAN 更适合作为分析工具，用来检查数据中是否存在 outlier 或不适合进入设计系统的图像。

## 4. Visualisation

项目已经生成以下 Matplotlib / Seaborn 图表：

- `dataset_size_by_type.png`
- `kmeans_cluster_distribution.png`
- `environment_biome_cluster_heatmap.png`
- `ui_type_cluster_heatmap.png`
- `combined_pca_projection.png`

这些图表展示了数据数量、cluster 分布、环境类别与 cluster 的关系、UI 类别与 cluster 的关系，以及所有图像特征在 PCA 空间中的分布。

## 5. Virtual API Interaction

由于当前没有可用 API token，本项目先制作了一个 **virtual/mock API workflow**，用于模拟结构化 API 输出。

脚本：

`python/scripts/virtual_api_generate_map_rules.py`

输入：

`python/outputs/cluster_design_rules.csv`

输出：

- `python/outputs/api_generated_map_rules.csv`
- `python/outputs/api_generated_map_rules.json`

虚拟 API 为每个 cluster 生成：

- terrain type
- path generation rule
- object placement rule
- biome atmosphere rule
- UI overlay rule
- animation behaviour
- Processing instruction

注意：最终报告如果要写 “real API interaction”，需要之后用真实 API key 替换当前 mock script。当前版本可作为工作流原型和报告结构占位。

## 6. Cluster-to-Design Rule Translation

机器学习输出不是最终结果，而是被转译为地图生成参数：

| ML / Dataset Output | Design Parameter in Processing |
|---|---|
| map cluster | boundary type, path density, node count |
| environment cluster | biome, palette, terrain density, obstacle density |
| UI cluster | minimap, HUD, warning marker, overlay style |
| brightness | atmosphere intensity |
| contrast | path complexity and obstacle density |
| KMeans cluster id | map variation type |
| virtual API output | textual design instruction and animation behaviour |

## 7. Files Generated Before Processing

| File | Function |
|---|---|
| `python/scripts/build_game_map_workflow.py` | 统一读取数据、提取特征、运行 KMeans/DBSCAN、生成图表和设计规则 |
| `python/scripts/virtual_api_generate_map_rules.py` | 生成 virtual API 设计规则 |
| `python/outputs/cluster_results.csv` | 1282 张图片的统一机器学习结果 |
| `python/outputs/cluster_design_rules.csv` | cluster 到 Processing 参数的基础规则 |
| `python/outputs/api_generated_map_rules.csv` | virtual API 生成的地图规则 |
| `python/outputs/api_generated_map_rules.json` | JSON 格式 API 规则 |
| `python/outputs/plots/` | 图表输出文件夹 |

## 8. Transition to Processing

Processing 阶段将读取 `cluster_design_rules.csv` 或 `api_generated_map_rules.csv`，并将这些规则转化为可视化地图：

1. 根据 game map cluster 生成地图边界和路径网络。
2. 根据 environment cluster 生成 biome 色彩、地形密度和障碍物。
3. 根据 UI cluster 生成 minimap、warning zone、HUD overlay 和 icon markers。
4. 根据 API-generated animation behaviour 生成地图生长、重组或扫描动画。

这一流程形成了从数据到地图设计的连续链条：

```text
Scraped image datasets
→ Vectorisation
→ KMeans / DBSCAN clustering
→ Virtual API design rules
→ Processing procedural map generator
```

## 9. What Still Needs to Be Added Later

Processing 前的主要工作已经完成。但最终提交前仍建议补充：

- 第二个真实网站来源的数据，例如 OpenGameArt、itch.io 或 ArtStation。
- 真实 API key 调用版本，用于替换当前 virtual API。
- Processing 运行截图和 1 分钟动画。
- 将 Processing 输出整理进 PDF 报告。
