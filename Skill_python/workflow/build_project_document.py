from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
OUT = ROOT / "Kaiying_Processing_Game_Map_Project_Status.docx"


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Arial"
    r.font.size = Pt(9.5)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_text(cell, h, True)
        shade_cell(cell, "D9EAF7")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], str(value))
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph()
    return table


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.name = "Arial"
        run.font.color.rgb = RGBColor(31, 78, 121)
    return p


def add_body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(item)
        r.font.name = "Arial"
        r.font.size = Pt(10)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        r = p.add_run(item)
        r.font.name = "Arial"
        r.font.size = Pt(10)


def add_image_if_exists(doc, rel_path, caption):
    path = ROOT / rel_path
    if path.exists():
        doc.add_picture(str(path), width=Inches(5.9))
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.font.name = "Arial"
            run.font.size = Pt(9)
            run.font.italic = True


def main():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("Project Status and Report Draft")
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(31, 78, 121)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = subtitle.add_run("Processing-Based Virtual Game Map Generation")
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(89, 89, 89)

    add_body(
        doc,
        "This document reorganises the current Skill_python folder into a coherent assignment narrative. "
        "The project direction is not a future game city, but a data-driven design workflow for generating "
        "virtual game maps in Processing. The structure is informed by the two reference reports: both cases "
        "build a clear chain from scraped datasets, to API/ML analysis, to a design tool and animation output.",
    )

    add_heading(doc, "1. Project Positioning", 1)
    add_body(
        doc,
        "Current project title: Data-Driven Virtual Game Map Generation in Processing. "
        "The project studies how existing game visual culture can become a procedural map design system. "
        "Game map images provide layout logic, game environment images provide biome and atmosphere logic, "
        "and game UI images provide navigational and informational overlays. Machine learning outputs such "
        "as embeddings and clusters are treated as design parameters rather than only analytical results.",
    )
    add_body(
        doc,
        "Revised goal: Transform machine learning outputs, including embeddings and clusters, into a "
        "Processing-based procedural system for virtual game map generation.",
    )

    add_heading(doc, "2. What the Reference Cases Suggest", 1)
    add_table(
        doc,
        ["Reference report strategy", "How it should be used in this project"],
        [
            [
                "Clear dataset narrative",
                "Explain why maps, environments, and UI are three different but connected layers of game-map design.",
            ],
            [
                "Each method produces a design input",
                "Do not stop at clustering graphs; translate clusters into map rules, biome rules, and interface rules.",
            ],
            [
                "Cross-platform workflow",
                "Use Python for data and ML, Processing for map generation, and Blender or Unreal for final 3D/animation if required.",
            ],
            [
                "Reflective comparison",
                "Compare CLIP embeddings with colour/layout features using examples from your own image datasets.",
            ],
        ],
        [2.4, 4.7],
    )

    add_heading(doc, "3. Existing Data Assets", 1)
    add_body(
        doc,
        "The current folder already contains a substantial image dataset. The strongest evidence is the set of "
        "metadata CSV files and the downloaded images in python/dataset. The current source is mainly Pinterest, "
        "so at least one additional website/domain should be added to satisfy the assignment requirement.",
    )
    add_table(
        doc,
        ["Dataset", "Current content", "Approx. elements", "Design role in Processing"],
        [
            [
                "Game maps",
                "Top-view RPG maps, dungeon layouts, terrain plans",
                "220 images",
                "Controls path networks, zones, boundaries, density, and node distribution.",
            ],
            [
                "Game environments",
                "Forest, desert, glacier, cave, cyberpunk, ruins, city",
                "256 images combined",
                "Controls biome identity, colour palette, atmosphere, terrain texture, and regional rules.",
            ],
            [
                "Game UI",
                "HUD, minimap, warning, inventory, buttons, menu, skill icons, health bar",
                "806 images combined",
                "Controls map overlay, navigation markers, alert systems, icons, interface frames, and player-readable information.",
            ],
        ],
        [1.4, 2.5, 1.0, 2.4],
    )

    add_heading(doc, "4. Current Folder Evidence", 1)
    add_table(
        doc,
        ["File or folder", "Current function"],
        [
            ["python/dataset/database1.ipynb", "Scrapes game map images and writes game_map_metadata.csv."],
            ["python/dataset/database2.ipynb", "Scrapes game environment images by biome category."],
            ["python/dataset/database3.ipynb", "Scrapes game UI images by UI type."],
            ["python/clip/gamemapclip.ipynb", "Uses CLIP ViT-B/32 embeddings, KMeans clustering, and PCA visualisation for game maps."],
            ["python/clip/game evironmentclip.ipynb", "Uses colour, brightness, histogram, and low-resolution layout features for environment clustering."],
            ["python/clip/game uiclip.ipynb", "Uses colour and layout features for UI clustering and cluster composition analysis."],
        ],
        [2.6, 4.5],
    )

    add_heading(doc, "5. Completed Work Against the Brief", 1)
    add_table(
        doc,
        ["Requirement", "Current status", "Evidence", "What still needs work"],
        [
            [
                "1.1 Web Scraping",
                "Partly complete",
                "Three visual datasets have been scraped and organised.",
                "Add at least one more website/domain and ensure each selected dataset reaches 200-300 elements.",
            ],
            [
                "1.2 Dataset Vectorisation",
                "Partly complete",
                "CLIP embeddings for game maps; colour/layout vectors for environments and UI.",
                "Run an explicit comparison, such as CLIP vs colour-histogram features, and write results from your own images.",
            ],
            [
                "1.3 API Interaction",
                "Missing",
                "No API script found in the current folder.",
                "Use an API to generate structured map-design rules from cluster outputs.",
            ],
            [
                "1.4 Machine Learning",
                "Partly complete",
                "KMeans clustering is implemented.",
                "Add a second method such as DBSCAN or SOM and compare it with KMeans.",
            ],
            [
                "1.5 Visualisation",
                "Partly complete",
                "PCA scatter plots exist in python/clip.",
                "Add Seaborn plots: cluster counts, feature heatmaps, and UI/biome vs cluster matrices.",
            ],
            [
                "Part 2 Design Tool",
                "Not yet visible",
                "No Processing, Blender, Unreal, TouchDesigner, OBJ, or animation files found.",
                "Create Processing generator, at least 20 map fragments/variations, and a >1 minute animation.",
            ],
        ],
        [1.35, 1.25, 1.75, 2.75],
    )

    add_heading(doc, "6. Part 1 Report Draft", 1)
    add_heading(doc, "1.1 Web Scraping and Data Collection", 2)
    add_body(
        doc,
        "The project collected three visual datasets related to virtual game map design. The first dataset contains "
        "top-view game maps and dungeon layouts, which provide references for spatial organisation. The second "
        "dataset contains game environment images across different biome types, including forest, desert, glacier, "
        "cave, cyberpunk, ruins, and city. The third dataset contains game UI images, including HUD, minimap, "
        "warning interfaces, inventory panels, buttons, menus, health bars, and skill icons. Together, these datasets "
        "allow the project to treat game maps not only as terrain layouts, but as layered systems of atmosphere, "
        "navigation, and player information.",
    )

    add_heading(doc, "1.2 Dataset Vectorisation", 2)
    add_body(
        doc,
        "Two vectorisation strategies are currently used. For game maps, CLIP ViT-B/32 is used because map images "
        "contain semantic and compositional cues that are difficult to capture through colour alone. CLIP can place "
        "images into a semantic embedding space, allowing visually different maps with similar layout logic to be "
        "clustered together. For environments and UI images, hand-crafted visual features are used, including mean "
        "RGB, RGB standard deviation, brightness, colour histograms, and a reduced 16x16 layout vector. These features "
        "are appropriate because the design translation in Processing depends on colour palette, visual density, "
        "contrast, and approximate layout structure.",
    )
    add_body(
        doc,
        "The next required comparison should use the same image subset with CLIP and colour/layout vectors. CLIP is "
        "expected to perform better for semantic categories such as cyberpunk, ruins, or dungeon map, while colour "
        "features are expected to perform better for atmosphere, brightness, and palette-driven map regions.",
    )

    add_heading(doc, "1.3 API Interaction", 2)
    add_body(
        doc,
        "The API stage should convert machine learning outputs into structured design rules. For each cluster, the "
        "script can send representative image titles, keywords, dominant colour values, and cluster labels to a "
        "generative or analytical API. The output should be a JSON or CSV table containing map-generation rules such "
        "as terrain type, path density, boundary behaviour, object frequency, UI overlay style, colour palette, and "
        "animation logic. This directly connects Part 1 analysis to the Processing design tool.",
    )

    add_heading(doc, "1.4 Machine Learning", 2)
    add_body(
        doc,
        "KMeans clustering has already been used to group the datasets. For the game maps, the CLIP embeddings are "
        "clustered into layout types. For the environment and UI datasets, colour and layout feature vectors are "
        "clustered to identify atmosphere and interface patterns. A second machine learning method should be added "
        "for comparison, such as DBSCAN or SOM. KMeans is useful because it produces a clear fixed number of map "
        "families, while DBSCAN can reveal dense groups and outliers without predefining the number of clusters.",
    )

    add_heading(doc, "1.5 Visualisation", 2)
    add_body(
        doc,
        "The current PCA scatter plots show how images distribute in reduced feature space. These should be expanded "
        "with Matplotlib and Seaborn charts: bar charts for dataset size, count plots for cluster distribution, "
        "heatmaps showing the relationship between biome type and cluster, and confusion-style matrices showing how "
        "UI categories distribute across clusters. These plots will make the dataset analysis legible in the final PDF.",
    )

    add_image_if_exists(doc, "python/clip/game map.png", "Existing PCA/KMeans visualisation for game map clustering.")
    add_image_if_exists(doc, "python/clip/cyberpunk.png", "Existing PCA/KMeans visualisation for cyberpunk environment clustering.")

    add_heading(doc, "7. Part 2 Design Tool Direction", 1)
    add_body(
        doc,
        "Part 2 should be framed around Processing as the main design tool. Processing is appropriate because it can "
        "translate numerical cluster outputs into procedural graphics, map tiles, animated paths, and interactive "
        "visual layers. Python remains the analysis environment for scraping, vectorisation, clustering, and CSV/JSON "
        "export. If the final submission requires 3D scenes, Blender or Unreal can be used as the second environment "
        "to extrude selected Processing map outputs into 3D terrain or to render the one-minute animation.",
    )

    add_heading(doc, "8. Three Integrated Workflows", 1)
    add_numbered(
        doc,
        [
            "Map cluster to layout generator: CLIP embeddings and KMeans labels from game maps define path networks, region boundaries, entrances, central nodes, and obstacle density in Processing.",
            "Environment cluster to biome generator: colour and atmosphere clusters from environment images define terrain palette, texture density, region softness, lighting mood, and biome-specific tile rules.",
            "UI cluster to information overlay: UI image clusters define minimap frames, warning zones, icons, health/status overlays, and navigational markers that sit above the generated map.",
        ],
    )

    add_heading(doc, "9. Processing System Proposal", 1)
    add_body(
        doc,
        "The Processing sketch should read a CSV or JSON file exported from Python. Each row can represent one map "
        "fragment or map region, with columns such as cluster_id, biome_type, palette, path_density, node_count, "
        "boundary_type, icon_type, and animation_speed. The sketch then generates a set of map fragments using "
        "rule-based drawing: paths are drawn as connected curves or grid corridors; regions are filled with biome "
        "colours; obstacles are placed according to cluster density; UI overlays are drawn as minimaps, markers, "
        "warnings, and status panels.",
    )

    add_table(
        doc,
        ["Data input", "Processing parameter", "Visual output"],
        [
            ["Map cluster", "path_density, node_count, boundary_type", "Dungeon, island, grid, radial, or open-field map structures."],
            ["Environment cluster", "palette, noise_scale, terrain_density", "Forest/desert/glacier/cave/cyberpunk/ruins/city regions."],
            ["UI cluster", "overlay_type, icon_frequency, alert_intensity", "Minimap, HUD markers, warning zones, buttons, and interaction signals."],
            ["API design rules", "fragment_rule, motion_rule, camera_rule", "More legible design logic and animation sequences."],
        ],
        [1.7, 1.8, 3.6],
    )

    add_heading(doc, "10. Minimum Final Outputs Still Needed", 1)
    add_bullets(
        doc,
        [
            "A second website/domain for scraping, so the dataset collection satisfies the brief.",
            "A cleaned CSV/JSON file that combines image paths, cluster labels, and generated design rules.",
            "A vectorisation comparison: CLIP vs colour/layout features.",
            "A machine learning comparison: KMeans vs DBSCAN or SOM.",
            "Seaborn visualisations for cluster distribution and dataset comparison.",
            "A Processing sketch that generates at least 20 virtual game map fragments or variations.",
            "A second software environment, preferably Blender or Unreal, if the final submission needs 3D scene evidence.",
            "A one-minute animation showing the map generation or reconfiguration process.",
        ],
    )

    add_heading(doc, "11. Suggested Report Narrative", 1)
    add_body(
        doc,
        "This project transforms scraped game visual datasets into a procedural map generation system. Instead of "
        "copying existing game maps, it analyses them as a visual language: maps reveal spatial organisation, "
        "environments reveal atmosphere and terrain identity, and UI elements reveal navigation and feedback systems. "
        "Through Python-based scraping, vectorisation, clustering, API rule generation, and Processing-based visual "
        "generation, the project constructs a continuous workflow from machine learning analysis to a playable-looking "
        "virtual game map system.",
    )

    add_heading(doc, "12. Immediate Checklist", 1)
    add_table(
        doc,
        ["Priority", "Task", "Reason"],
        [
            ["High", "Add another scraping source", "Current source is mainly Pinterest; the brief requires 2+ websites/domains."],
            ["High", "Export cluster labels into CSV/JSON", "Processing needs structured inputs."],
            ["High", "Build Processing prototype", "This is the main design tool for your confirmed project direction."],
            ["Medium", "Add API rule generation", "Connects ML analysis to design-driving rules."],
            ["Medium", "Add second ML method", "Required for comparison."],
            ["Medium", "Create final animation", "Required output is longer than one minute."],
        ],
        [0.8, 2.7, 3.6],
    )

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
