from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"


IMAGES = {
    "dataset": ROOT / "python/outputs/plots/dataset_size_by_type.png",
    "kmeans": ROOT / "python/outputs/plots/kmeans_cluster_distribution.png",
    "pca": ROOT / "python/outputs/plots/combined_pca_projection.png",
    "env_heatmap": ROOT / "python/outputs/plots/environment_biome_cluster_heatmap.png",
    "ui_heatmap": ROOT / "python/outputs/plots/ui_type_cluster_heatmap.png",
    "contact": ROOT / "processing/outputs/map_variations_contact_sheet.png",
    "map01": ROOT / "processing/outputs/stills/map_variation_01.png",
    "map07": ROOT / "processing/outputs/stills/map_variation_07.png",
    "frame001": ROOT / "processing/outputs/animation_frames/frame_0001.png",
    "frame120": ROOT / "processing/outputs/animation_frames/frame_0120.png",
    "frame240": ROOT / "processing/outputs/animation_frames/frame_0240.png",
    "render_iso": ROOT / "blender/outputs/renders/render_overview_isometric.png",
    "render_low": ROOT / "blender/outputs/renders/render_low_angle.png",
    "render_top": ROOT / "blender/outputs/renders/render_top_oblique.png",
}


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, size=9):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(size)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    return p


def set_run_font(run, font_name):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_paragraph_font(paragraph, font_name):
    for run in paragraph.runs:
        set_run_font(run, font_name)


def add_caption(doc, text, lang):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(90, 90, 90)
    set_run_font(r, "Arial" if lang == "en" else "STHeiti")


def add_image(doc, key, width_cm=15.5, caption=None, lang="en"):
    path = IMAGES[key]
    if path.exists():
        doc.add_picture(str(path), width=Cm(width_cm))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            add_caption(doc, caption, lang)
    else:
        doc.add_paragraph(f"[Missing image: {path}]")


def add_two_images(doc, left_key, right_key, left_caption, right_caption, lang="en"):
    table = doc.add_table(rows=2, cols=2)
    table.autofit = True
    for idx, key in enumerate([left_key, right_key]):
        cell = table.cell(0, idx)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        if IMAGES[key].exists():
            run.add_picture(str(IMAGES[key]), width=Cm(7.6))
    for idx, cap in enumerate([left_caption, right_caption]):
        cell = table.cell(1, idx)
        p = set_cell_text(cell, cap, size=8)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_text(hdr[i], h, bold=True, size=9)
        set_cell_shading(hdr[i], "EDEDED")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = set_cell_text(cells[i], value, size=8.5)
            if i in (1, 2) and len(str(value)) < 12:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return table


def bullet(doc, text):
    doc.add_paragraph(text, style="List Bullet")


def number(doc, text):
    doc.add_paragraph(text, style="List Number")


def setup_doc(lang="en"):
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    font = "Arial" if lang == "en" else "STHeiti"
    styles = doc.styles
    styles["Normal"].font.name = font
    styles["Normal"].font.size = Pt(10.5)
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    styles["Title"].font.name = font
    styles["Title"].font.size = Pt(24)
    styles["Title"].font.bold = True
    styles["Heading 1"].font.name = font
    styles["Heading 1"].font.size = Pt(16)
    styles["Heading 1"].font.bold = True
    styles["Heading 2"].font.name = font
    styles["Heading 2"].font.size = Pt(13)
    styles["Heading 2"].font.bold = True

    header = sec.header.paragraphs[0]
    header.text = "RC11 Digital Skills Report / Data-Driven Virtual Game Map Generation"
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.color.rgb = RGBColor(100, 100, 100)
    set_run_font(header.runs[0], font)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.text = "Editable Word version"
    footer.runs[0].font.size = Pt(8)
    footer.runs[0].font.color.rgb = RGBColor(100, 100, 100)
    set_run_font(footer.runs[0], font)
    return doc


def page_break(doc):
    doc.add_page_break()


def build_english():
    doc = setup_doc("en")

    title = doc.add_paragraph(style="Title")
    title.add_run("RC11 Digital Skills Report\nData-Driven Virtual Game Map Generation in Processing")
    doc.add_paragraph("Final Assignment Report", style="Heading 1")
    doc.add_paragraph(
        "Projecting between Domains / Design Tool Integration\n"
        "Theme: virtual game map design through datasets, machine-learning clusters, virtual API rules, Processing and Blender."
    )
    add_two_images(doc, "map01", "render_iso", "Processing map output", "OBJ / Blender scene preview", "en")
    doc.add_paragraph("Student: Yijun Hu")
    doc.add_paragraph("Main software: Python, Processing, Blender / OBJ")
    doc.add_paragraph("Note: public OneDrive and GitHub links should be inserted after manual upload.")

    page_break(doc)
    doc.add_heading("Content", level=1)
    for item in [
        "1. Project Brief and Workflow Position",
        "2. Dataset Collection across Web Domains",
        "3. Vectorisation and Machine Learning",
        "4. Virtual API Structured Rule Generation",
        "5. Processing Design Tool Integration",
        "6. Blender / OBJ 3D Fragment Workflow",
        "7. Final Outputs and Submission Checklist",
    ]:
        bullet(doc, item)

    page_break(doc)
    doc.add_heading("1. Project Brief", level=1)
    doc.add_paragraph(
        "The project transforms machine-learning outputs into design-driving systems for spatial generation. "
        "The chosen topic is virtual game map generation in Processing, not future city design. "
        "The workflow converts collected game-map, game-environment, game-UI and OpenGameArt asset images into feature vectors, clusters, rules, 2D maps, OBJ fragments and 3D scene previews."
    )
    add_table(
        doc,
        ["Stage", "Input", "Output"],
        [
            ["Dataset collection", "Pinterest + OpenGameArt images", "2,156 local image records"],
            ["Python analysis", "metadata + images", "feature vectors, clusters and plots"],
            ["Virtual API", "cluster design rules", "structured map-generation instructions"],
            ["Processing", "CSV rules", "20 procedural map variations and 66-second GIF"],
            ["Blender / OBJ", "Processing PNG outputs", "20 OBJ fragments and one combined scene"],
        ],
    )

    doc.add_heading("2. Dataset Collection", level=1)
    add_table(
        doc,
        ["Dataset", "Source/domain", "Elements", "Design role"],
        [
            ["Game maps", "Pinterest", "220", "Layout, boundary, route, node and path logic"],
            ["Game environments", "Pinterest", "256", "Biome palette, atmosphere and obstacle density"],
            ["Game UI", "Pinterest", "806", "HUD, minimap, warning, icon and overlay logic"],
            ["Game assets", "OpenGameArt", "874", "Tile, dungeon, castle and asset references"],
        ],
    )
    doc.add_paragraph(
        "The assignment asks for at least three datasets from two or more websites/domains, with each dataset containing approximately 200-300 elements. "
        "This project uses three Pinterest datasets and adds OpenGameArt as a second website/domain. The current workflow contains 2,156 image records."
    )
    add_two_images(doc, "dataset", "kmeans", "Dataset size by type", "KMeans cluster distribution", "en")

    page_break(doc)
    doc.add_heading("3. Vectorisation and Machine Learning", level=1)
    doc.add_paragraph(
        "The final feature vector is deliberately explainable. Each image is transformed into values that can be reused by the design tool: mean RGB, RGB standard deviation, brightness, colour histograms, 8 x 8 grayscale layout, gradient values and contrast."
    )
    add_table(
        doc,
        ["Extracted feature", "Design use"],
        [
            ["Brightness", "Atmosphere intensity and map openness"],
            ["Contrast", "Path complexity and obstacle density"],
            ["Mean RGB", "Colour palette and biome mood"],
            ["8 x 8 layout", "Rough spatial composition"],
            ["Gradient values", "Texture and visual complexity"],
        ],
    )
    doc.add_heading("Vectorisation comparison", level=2)
    add_table(
        doc,
        ["Method", "Strength", "Weakness", "Project decision"],
        [
            ["CLIP embeddings", "Captures semantic image similarity", "Harder to translate into direct Processing parameters", "Used as exploratory comparison"],
            ["Colour/layout vectors", "Directly controls colour, density and geometry", "Less semantically rich than CLIP", "Used for the final workflow"],
        ],
    )
    doc.add_heading("Machine-learning comparison", level=2)
    add_table(
        doc,
        ["Model", "Role", "Result"],
        [
            ["KMeans", "Main design-driving model", "Stable clusters mapped to Processing rules"],
            ["DBSCAN", "Comparative model", "Identifies dense groups and possible outliers"],
        ],
    )
    add_two_images(doc, "pca", "env_heatmap", "PCA projection", "Environment cluster heatmap", "en")
    add_image(doc, "ui_heatmap", 10.5, "UI cluster heatmap", "en")

    page_break(doc)
    doc.add_heading("4. Virtual API Structured Rule Generation", level=1)
    doc.add_paragraph(
        "Because no live API token is available, the project uses a virtual/mock API workflow. "
        "The script simulates the structure of an analytical API response. It reads cluster design rules and outputs terrain, path, object, UI, biome and animation instructions."
    )
    add_table(
        doc,
        ["API field", "Design interpretation"],
        [
            ["terrain_type", "dungeon, island, corridor, radial or fragmented map"],
            ["path_generation_rule", "Path network behaviour"],
            ["object_placement_rule", "Obstacle, gates, nodes and resources"],
            ["biome_atmosphere_rule", "Environmental mood and palette"],
            ["ui_overlay_rule", "HUD, minimap and warning overlay"],
            ["animation_behavior", "How the map reveals over time"],
        ],
    )
    doc.add_paragraph(
        "Important submission wording: this should be described as an API prototype using mock structured responses, not as a live external API call."
    )

    doc.add_heading("5. Processing Design Tool", level=1)
    doc.add_paragraph(
        "Processing is the first design software environment. The sketch reads CSV rules and generates procedural virtual game maps through rule-based iteration. "
        "Each variation combines layout, biome and interface rules."
    )
    add_table(
        doc,
        ["Control / output", "Description"],
        [
            ["SPACE", "Move to the next map variation"],
            ["S", "Save current frame"],
            ["R", "Toggle frame export for animation stills"],
            ["Outputs", "20 stills, 330 frames, approximately 66 seconds at 5 fps"],
        ],
    )
    add_two_images(doc, "map01", "map07", "Processing variation 01", "Processing variation 07", "en")

    page_break(doc)
    doc.add_heading("Processing Variation Gallery", level=1)
    add_image(doc, "contact", 16.0, "Contact sheet of 20 rule-based Processing map variations", "en")
    doc.add_paragraph(
        "The variations demonstrate iterative reconfiguration: boundary type, terrain-cell rhythm, path density, node count, obstacle density, colour palette and overlay type change according to dataset-derived rules."
    )
    doc.add_heading("Animation logic", level=2)
    for stage in [
        "Boundary appears",
        "Terrain cells appear",
        "Paths grow through the map",
        "Navigation nodes activate",
        "Objects and obstacles appear",
        "Minimap and HUD overlays lock in",
    ]:
        number(doc, stage)
    add_two_images(doc, "frame001", "frame120", "Animation frame 0001", "Animation frame 0120", "en")
    add_image(doc, "frame240", 8.0, "Animation frame 0240", "en")

    page_break(doc)
    doc.add_heading("6. Blender / OBJ 3D Fragment Workflow", level=1)
    doc.add_paragraph(
        "The second design software environment is Blender / OBJ. Processing PNG outputs are translated into 3D fragments. "
        "Image brightness and map geometry become terrain height, raised path structures and material areas."
    )
    add_table(
        doc,
        ["3D output", "Prepared file/folder"],
        [
            ["20 OBJ fragments", "blender/outputs/models/"],
            ["Combined scene", "blender/outputs/virtual_game_map_20_fragments_scene.obj"],
            ["Material file", "blender/outputs/virtual_game_map_20_fragments_scene.mtl"],
            ["Render previews", "blender/outputs/renders/"],
        ],
    )
    add_two_images(doc, "render_iso", "render_low", "Overview isometric render preview", "Low-angle render preview", "en")
    add_image(doc, "render_top", 13.0, "Top oblique render preview", "en")
    doc.add_paragraph(
        "Blender command-line background rendering crashes locally because of a Mac Metal/GPU backend issue. Stable OBJ files and offline render previews are included. The combined OBJ can be opened in Blender GUI for manual high-resolution rendering."
    )

    page_break(doc)
    doc.add_heading("7. Requirement Check and Remaining Tasks", level=1)
    add_table(
        doc,
        ["Brief item", "Status", "Evidence"],
        [
            ["3+ datasets", "Complete", "4 datasets / 2,156 image records"],
            ["2+ domains", "Complete", "Pinterest + OpenGameArt"],
            ["Vectorisation", "Complete", "CLIP comparison + colour/layout vectors"],
            ["API interaction", "Mock complete", "Virtual structured API script"],
            ["Two ML methods", "Complete", "KMeans + DBSCAN"],
            ["Matplotlib / Seaborn", "Complete", "5 plot outputs"],
            ["Two software environments", "Complete", "Processing + Blender/OBJ"],
            ["20+ fragments", "Complete", "20 OBJ fragments"],
            [">1 minute animation", "Complete", "330 frames / 66-second GIF"],
        ],
    )
    doc.add_heading("Manual submission tasks", level=2)
    for item in [
        "Upload the animation/GIF or exported video to OneDrive and set it to public.",
        "Upload or link large datasets if required by the course submission platform.",
        "Insert public OneDrive/GitHub links into the final submission PDF.",
        "Optional: open the combined OBJ in Blender GUI and render extra high-resolution views.",
    ]:
        bullet(doc, item)

    out = DOCS / "FINAL_REPORT_EN_EDITABLE.docx"
    doc.save(out)
    return out


def build_chinese():
    doc = setup_doc("zh")

    title = doc.add_paragraph(style="Title")
    title.add_run("RC11 Digital Skills Report\n基于 Processing 的数据驱动虚拟游戏地图生成")
    doc.add_paragraph("最终作业报告 / 可编辑中文版", style="Heading 1")
    doc.add_paragraph(
        "主题：通过数据集、机器学习聚类、虚拟 API 规则、Processing 与 Blender，将图像数据转化为虚拟游戏地图与 3D 片段。"
    )
    add_two_images(doc, "map01", "render_iso", "Processing 地图输出", "OBJ / Blender 场景预览", "zh")
    doc.add_paragraph("学生：Yijun Hu")
    doc.add_paragraph("主要软件：Python、Processing、Blender / OBJ")
    doc.add_paragraph("说明：OneDrive 与 GitHub 公开链接需要在手动上传后补充。")

    page_break(doc)
    doc.add_heading("目录", level=1)
    for item in [
        "1. 项目简介与工作流定位",
        "2. 跨网站数据集收集",
        "3. 向量化与机器学习",
        "4. 虚拟 API 结构化规则生成",
        "5. Processing 设计工具整合",
        "6. Blender / OBJ 三维片段工作流",
        "7. 最终成果与提交检查",
    ]:
        bullet(doc, item)

    page_break(doc)
    doc.add_heading("1. 项目简介", level=1)
    doc.add_paragraph(
        "本项目的目标是把机器学习输出转化为空间生成的设计驱动系统。项目主题是通过 Processing 生成虚拟游戏地图，而不是未来城市设计。工作流将游戏地图、游戏环境、游戏 UI 与 OpenGameArt 素材图像转化为特征向量、聚类、设计规则、二维地图、OBJ 片段和三维场景预览。"
    )
    add_table(
        doc,
        ["阶段", "输入", "输出"],
        [
            ["数据集收集", "Pinterest + OpenGameArt 图像", "2,156 条本地图像记录"],
            ["Python 分析", "metadata + images", "特征向量、聚类和图表"],
            ["虚拟 API", "cluster design rules", "结构化地图生成指令"],
            ["Processing", "CSV rules", "20 个程序化地图变体和 66 秒 GIF"],
            ["Blender / OBJ", "Processing PNG 输出", "20 个 OBJ 片段和一个组合场景"],
        ],
    )

    doc.add_heading("2. 数据集收集", level=1)
    add_table(
        doc,
        ["数据集", "来源/网站", "数量", "设计作用"],
        [
            ["游戏地图", "Pinterest", "220", "地图布局、边界、路径、节点逻辑"],
            ["游戏环境", "Pinterest", "256", "生物群系、色彩氛围、障碍物密度"],
            ["游戏 UI", "Pinterest", "806", "HUD、minimap、warning、icon、overlay"],
            ["游戏素材", "OpenGameArt", "874", "tile、dungeon、castle、asset 参考"],
        ],
    )
    doc.add_paragraph(
        "作业要求至少 3 个数据集，并来自 2 个或以上网站/领域，每个数据集至少约 200-300 个元素。本项目保留三个 Pinterest 数据集，并加入 OpenGameArt 作为第二个真实网站来源。目前工作流包含 2,156 条图像记录。"
    )
    add_two_images(doc, "dataset", "kmeans", "数据集数量图", "KMeans 聚类分布", "zh")

    page_break(doc)
    doc.add_heading("3. 向量化与机器学习", level=1)
    doc.add_paragraph(
        "最终向量化方法使用可解释的图像特征。每张图像被转化为可以直接输入设计工具的数值，例如 mean RGB、RGB 标准差、brightness、colour histogram、8 x 8 灰度布局、gradient 与 contrast。"
    )
    add_table(
        doc,
        ["提取特征", "设计用途"],
        [
            ["Brightness", "控制地图开放程度和氛围强度"],
            ["Contrast", "控制路径复杂度和障碍物密度"],
            ["Mean RGB", "生成色彩 palette 和 biome mood"],
            ["8 x 8 layout", "读取粗略空间构图"],
            ["Gradient values", "控制纹理和视觉复杂度"],
        ],
    )
    doc.add_heading("向量化方法对比", level=2)
    add_table(
        doc,
        ["方法", "优点", "缺点", "项目中的选择"],
        [
            ["CLIP embedding", "能捕捉语义相似性", "难以直接转化为 Processing 参数", "作为探索和对比方法"],
            ["Colour/layout vector", "能直接控制颜色、密度、几何规则", "语义能力弱于 CLIP", "作为最终工作流方法"],
        ],
    )
    doc.add_heading("机器学习方法对比", level=2)
    add_table(
        doc,
        ["模型", "作用", "结果"],
        [
            ["KMeans", "主要设计驱动模型", "生成稳定 cluster，可映射到 Processing 规则"],
            ["DBSCAN", "对比模型", "识别密集群组和异常点"],
        ],
    )
    add_two_images(doc, "pca", "env_heatmap", "PCA 投影", "环境 cluster heatmap", "zh")
    add_image(doc, "ui_heatmap", 10.5, "UI cluster heatmap", "zh")

    page_break(doc)
    doc.add_heading("4. 虚拟 API 结构化规则生成", level=1)
    doc.add_paragraph(
        "由于没有真实 API token，本项目使用 virtual/mock API 工作流。脚本模拟分析型 API 的结构化输出形式，读取 cluster design rules，并输出 terrain、path、object、UI、biome 和 animation 指令。"
    )
    add_table(
        doc,
        ["API 字段", "设计解释"],
        [
            ["terrain_type", "dungeon、island、corridor、radial 或 fragmented map"],
            ["path_generation_rule", "路径网络生成逻辑"],
            ["object_placement_rule", "障碍物、门、节点、资源布置"],
            ["biome_atmosphere_rule", "环境氛围和色彩 mood"],
            ["ui_overlay_rule", "HUD、minimap、warning overlay"],
            ["animation_behavior", "地图随时间出现和变化的方式"],
        ],
    )
    doc.add_paragraph("提交时需要注意：这里应写作 mock structured API / API prototype，不要写成真实在线 API 调用。")

    doc.add_heading("5. Processing 设计工具", level=1)
    doc.add_paragraph(
        "Processing 是第一个设计软件环境。Sketch 读取 CSV 规则，并通过 rule-based iteration 生成程序化虚拟游戏地图。每个 variation 会组合 layout、biome 和 interface 三组规则。"
    )
    add_table(
        doc,
        ["控制 / 输出", "说明"],
        [
            ["SPACE", "切换到下一个地图变体"],
            ["S", "保存当前帧"],
            ["R", "打开/关闭动画帧导出"],
            ["Outputs", "20 张 stills、330 帧、约 66 秒 GIF"],
        ],
    )
    add_two_images(doc, "map01", "map07", "Processing variation 01", "Processing variation 07", "zh")

    page_break(doc)
    doc.add_heading("Processing 地图变体展示", level=1)
    add_image(doc, "contact", 16.0, "20 个 rule-based Processing 地图变体 contact sheet", "zh")
    doc.add_paragraph(
        "这些变体展示了迭代重构：boundary type、terrain cell rhythm、path density、node count、obstacle density、palette 和 overlay type 都会根据数据集规则变化。"
    )
    doc.add_heading("动画逻辑", level=2)
    for stage in [
        "边界出现",
        "地形 cell 出现",
        "路径在地图中生长",
        "导航节点被激活",
        "物体和障碍物出现",
        "minimap 与 HUD overlay 锁定",
    ]:
        number(doc, stage)
    add_two_images(doc, "frame001", "frame120", "动画帧 0001", "动画帧 0120", "zh")
    add_image(doc, "frame240", 8.0, "动画帧 0240", "zh")

    page_break(doc)
    doc.add_heading("6. Blender / OBJ 三维片段工作流", level=1)
    doc.add_paragraph(
        "第二个软件环境是 Blender / OBJ。Processing PNG 输出被转化为 3D fragments。图像 brightness 与地图几何会转化为地形高度、凸起路径结构和材质区域。"
    )
    add_table(
        doc,
        ["3D 输出", "已准备文件/文件夹"],
        [
            ["20 个 OBJ fragments", "blender/outputs/models/"],
            ["组合场景", "blender/outputs/virtual_game_map_20_fragments_scene.obj"],
            ["材质文件", "blender/outputs/virtual_game_map_20_fragments_scene.mtl"],
            ["渲染预览", "blender/outputs/renders/"],
        ],
    )
    add_two_images(doc, "render_iso", "render_low", "Overview isometric render preview", "Low-angle render preview", "zh")
    add_image(doc, "render_top", 13.0, "Top oblique render preview", "zh")
    doc.add_paragraph(
        "本机 Blender command-line background rendering 会因为 Mac Metal/GPU backend 问题崩溃，因此项目中包含稳定的 OBJ 文件与离线 render previews。组合 OBJ 可以在 Blender GUI 中打开并手动渲染高清图。"
    )

    page_break(doc)
    doc.add_heading("7. 作业要求检查与剩余任务", level=1)
    add_table(
        doc,
        ["作业要求", "状态", "证据"],
        [
            ["3+ datasets", "已完成", "4 个数据集 / 2,156 条图像记录"],
            ["2+ domains", "已完成", "Pinterest + OpenGameArt"],
            ["Vectorisation", "已完成", "CLIP 对比 + colour/layout vectors"],
            ["API interaction", "mock 已完成", "virtual structured API script"],
            ["Two ML methods", "已完成", "KMeans + DBSCAN"],
            ["Matplotlib / Seaborn", "已完成", "5 个 plot outputs"],
            ["Two software environments", "已完成", "Processing + Blender/OBJ"],
            ["20+ fragments", "已完成", "20 个 OBJ fragments"],
            [">1 minute animation", "已完成", "330 帧 / 66 秒 GIF"],
        ],
    )
    doc.add_heading("仍需手动提交的任务", level=2)
    for item in [
        "将 GIF 或导出视频上传到 OneDrive，并设置为 public/shareable。",
        "如果课程平台要求公开数据集链接，需要上传或链接大数据文件夹。",
        "把 OneDrive/GitHub 公开链接填入最终提交 PDF。",
        "可选：在 Blender GUI 中打开 combined OBJ，手动渲染更多高清视角。",
    ]:
        bullet(doc, item)

    out = DOCS / "FINAL_REPORT_ZH_EDITABLE.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    en = build_english()
    zh = build_chinese()
    print(en)
    print(zh)
