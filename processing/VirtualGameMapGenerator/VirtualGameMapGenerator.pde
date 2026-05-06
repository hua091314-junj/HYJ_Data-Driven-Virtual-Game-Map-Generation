/*
  Data-Driven Virtual Game Map Generator
  ------------------------------------------------------------
  Input:
    data/cluster_design_rules.csv

  Workflow:
    Python image datasets -> feature vectors -> KMeans/DBSCAN clusters
    -> design rules -> Processing procedural game maps.

  Controls:
    SPACE  next variation
    S      save current frame
    R      toggle frame export for animation stills
*/

ArrayList<DesignRule> layoutRules = new ArrayList<DesignRule>();
ArrayList<DesignRule> biomeRules = new ArrayList<DesignRule>();
ArrayList<DesignRule> interfaceRules = new ArrayList<DesignRule>();

String absoluteRulePath = "/Users/UCLDFPI/TERM2/Skill_python/processing/VirtualGameMapGenerator/data/cluster_design_rules.csv";
int variationIndex = 0;
int totalVariations = 20;
boolean recording = false;
PFont uiFont;

void setup() {
  size(1280, 720, P2D);
  smooth(8);
  frameRate(30);
  uiFont = createFont("Arial", 14);
  textFont(uiFont);
  loadRules();
}

void draw() {
  if (layoutRules.size() == 0 || biomeRules.size() == 0 || interfaceRules.size() == 0) {
    background(18);
    fill(255);
    text("Missing cluster_design_rules.csv in the data folder.", 40, 40);
    return;
  }

  float t = frameCount / 30.0;
  int sequenceIndex = (frameCount / 180) % totalVariations;
  int currentVariation = (variationIndex + sequenceIndex) % totalVariations;

  DesignRule layout = layoutRules.get(currentVariation % layoutRules.size());
  DesignRule biome = biomeRules.get((currentVariation * 2 + 1) % biomeRules.size());
  DesignRule ui = interfaceRules.get((currentVariation * 3 + 2) % interfaceRules.size());

  randomSeed(1000 + currentVariation * 41);
  noiseSeed(2000 + currentVariation * 17);

  drawBackground(biome, t);
  drawMapField(layout, biome, currentVariation, t);
  drawInterface(ui, layout, biome, currentVariation, t);
  drawCaption(layout, biome, ui, currentVariation);

  if (recording) {
    saveFrame("frames/map_generation_####.png");
  }
}

void loadRules() {
  Table table = loadTable("cluster_design_rules.csv", "header");
  if (table == null) {
    table = loadTable("data/cluster_design_rules.csv", "header");
  }
  if (table == null) {
    table = loadTable(absoluteRulePath, "header");
  }
  if (table == null) {
    return;
  }

  for (TableRow row : table.rows()) {
    DesignRule rule = new DesignRule(row);
    if (rule.designRole.equals("layout")) {
      layoutRules.add(rule);
    } else if (rule.designRole.equals("biome")) {
      biomeRules.add(rule);
    } else if (rule.designRole.equals("interface")) {
      interfaceRules.add(rule);
    }
  }
}

void drawBackground(DesignRule biome, float t) {
  color c1 = biome.palette1;
  color c2 = biome.palette2;
  for (int y = 0; y < height; y += 2) {
    float amt = map(y, 0, height, 0, 1);
    color c = lerpColor(c1, c2, amt * 0.75);
    stroke(c);
    line(0, y, width, y);
  }

  noStroke();
  fill(0, 70);
  rect(0, 0, width, height);

  float pulse = 20 + sin(t * biome.animationSpeed) * 10;
  for (int i = 0; i < 130; i++) {
    float x = noise(i * 0.12, t * 0.04) * width;
    float y = noise(i * 0.21 + 9.0, t * 0.04) * height;
    float r = map(noise(i * 0.33, t * 0.08), 0, 1, 3, pulse);
    fill(red(biome.palette3), green(biome.palette3), blue(biome.palette3), 16);
    ellipse(x, y, r, r);
  }
}

void drawScanlines(float t) {
  return;
}

void drawGlitch(int variation, float t) {
  return;
}

void glowPoint(float x, float y, color c, float radius, float strength) {
  return;
}

void drawMapField(DesignRule layout, DesignRule biome, int variation, float t) {
  pushMatrix();
  translate(width * 0.5, height * 0.52);

  float mapW = width * 0.72;
  float mapH = height * 0.68;
  float cell = 34;

  drawBoundary(layout, biome, mapW, mapH, t);
  drawTerrainCells(layout, biome, mapW, mapH, cell, t);
  drawPathNetwork(layout, biome, mapW, mapH, variation, t);
  drawNodes(layout, biome, mapW, mapH, variation, t);
  drawObstacles(layout, biome, mapW, mapH, cell, variation, t);

  popMatrix();
}

void drawBoundary(DesignRule layout, DesignRule biome, float mapW, float mapH, float t) {
  noFill();
  strokeWeight(3);
  stroke(red(biome.palette3), green(biome.palette3), blue(biome.palette3), 190);

  if (layout.boundaryType.equals("radial")) {
    beginShape();
    for (int i = 0; i < 160; i++) {
      float a = TWO_PI * i / 160.0;
      float n = noise(cos(a) * 1.4 + 4, sin(a) * 1.4 + 4, t * 0.05);
      float rx = mapW * (0.34 + n * 0.13);
      float ry = mapH * (0.34 + n * 0.13);
      vertex(cos(a) * rx, sin(a) * ry);
    }
    endShape(CLOSE);
  } else if (layout.boundaryType.equals("grid")) {
    rectMode(CENTER);
    rect(0, 0, mapW, mapH, 10);
  } else if (layout.boundaryType.equals("corridor")) {
    rectMode(CENTER);
    rect(0, 0, mapW * 0.95, mapH * 0.38, 18);
  } else {
    beginShape();
    for (int i = 0; i < 12; i++) {
      float a = TWO_PI * i / 12.0;
      float n = noise(i * 0.5, t * 0.03);
      float rx = mapW * (0.32 + n * 0.22);
      float ry = mapH * (0.28 + n * 0.2);
      vertex(cos(a) * rx, sin(a) * ry);
    }
    endShape(CLOSE);
  }
}

void drawTerrainCells(DesignRule layout, DesignRule biome, float mapW, float mapH, float cell, float t) {
  rectMode(CENTER);
  noStroke();

  int cols = int(mapW / cell);
  int rows = int(mapH / cell);
  for (int ix = -cols / 2; ix <= cols / 2; ix++) {
    for (int iy = -rows / 2; iy <= rows / 2; iy++) {
      float x = ix * cell;
      float y = iy * cell;
      float d = dist(x, y, 0, 0);
      float mask = noise(ix * 0.18 + 10, iy * 0.18 + 10, t * 0.035);
      if (d < mapW * 0.43 && mask > 0.22) {
        color c = lerpColor(biome.palette1, biome.palette2, mask);
      fill(red(c), green(c), blue(c), 115);
      float s = cell * map(1.0 - biome.obstacleDensity, 0, 1, 0.55, 0.95);
      rect(x, y, s, s, 4);
      }
    }
  }
}

void drawPathNetwork(DesignRule layout, DesignRule biome, float mapW, float mapH, int variation, float t) {
  int paths = max(3, int(layout.pathDensity * 12));
  strokeWeight(5);
  stroke(red(biome.palette3), green(biome.palette3), blue(biome.palette3), 210);
  noFill();

  for (int i = 0; i < paths; i++) {
    float y = map(i, 0, max(1, paths - 1), -mapH * 0.28, mapH * 0.28);
    float offset = sin(t * layout.animationSpeed + i) * 16;
    beginShape();
    for (int j = 0; j < 8; j++) {
      float x = map(j, 0, 7, -mapW * 0.34, mapW * 0.34);
      float wobble = noise(i * 0.3, j * 0.3, variation * 0.2) * 80 - 40;
      curveVertex(x, y + wobble + offset);
    }
    endShape();
  }

  strokeWeight(2);
  stroke(255, 90);
  for (int i = 0; i < paths - 1; i += 2) {
    float x = map(i, 0, paths, -mapW * 0.3, mapW * 0.3);
    line(x, -mapH * 0.28, x + sin(t + i) * 22, mapH * 0.28);
  }
}

void drawNodes(DesignRule layout, DesignRule biome, float mapW, float mapH, int variation, float t) {
  int nodes = min(layout.nodeCount, 30);
  noStroke();
  for (int i = 0; i < nodes; i++) {
    float a = TWO_PI * i / nodes + variation * 0.11;
    float r = map(noise(i * 0.21, variation), 0, 1, 45, min(mapW, mapH) * 0.42);
    float x = cos(a) * r + sin(t * 0.5 + i) * 8;
    float y = sin(a) * r + cos(t * 0.4 + i) * 8;
    float size = map(noise(i * 0.13, t * 0.2), 0, 1, 8, 22);

    fill(red(biome.palette3), green(biome.palette3), blue(biome.palette3), 230);
    ellipse(x, y, size, size);
    fill(0, 120);
    ellipse(x, y, size * 0.45, size * 0.45);
  }
}

void drawObstacles(DesignRule layout, DesignRule biome, float mapW, float mapH, float cell, int variation, float t) {
  int count = int(30 + biome.obstacleDensity * 90);
  rectMode(CENTER);
  noStroke();

  for (int i = 0; i < count; i++) {
    float x = random(-mapW * 0.42, mapW * 0.42);
    float y = random(-mapH * 0.34, mapH * 0.34);
    float n = noise(x * 0.006, y * 0.006, t * 0.04);
    if (n < biome.obstacleDensity * 0.75) {
      float s = random(6, cell * 0.55);
      fill(0, 90);
      rect(x + 4, y + 5, s, s, 3);
      fill(red(biome.palette1), green(biome.palette1), blue(biome.palette1), 210);
      rect(x, y, s, s, 3);
    }
  }
}

void drawInterface(DesignRule ui, DesignRule layout, DesignRule biome, int variation, float t) {
  noStroke();
  fill(10, 14, 20, 165);
  rectMode(CORNER);
  rect(26, 24, 250, 150, 8);
  rect(width - 312, 24, 286, 58, 8);

  stroke(red(ui.palette2), green(ui.palette2), blue(ui.palette2), 220);
  strokeWeight(2);
  noFill();
  rect(42, 42, 112, 112, 6);

  for (int i = 0; i < 9; i++) {
    float x = 52 + (i % 3) * 32;
    float y = 52 + (i / 3) * 32;
    fill(red(biome.palette2), green(biome.palette2), blue(biome.palette2), 130);
    rect(x, y, 22, 22, 3);
  }

  fill(red(ui.palette3), green(ui.palette3), blue(ui.palette3), 230);
  float px = 98 + cos(t * ui.animationSpeed) * 34;
  float py = 98 + sin(t * ui.animationSpeed * 0.8) * 34;
  ellipse(px, py, 10, 10);

  fill(240);
  textAlign(LEFT, TOP);
  text("overlay: " + ui.overlayType, 172, 48);
  text("nodes: " + layout.nodeCount, 172, 72);
  text("path density: " + nf(layout.pathDensity, 1, 2), 172, 96);
  text("variation " + nf(variation + 1, 2) + " / " + totalVariations, width - 292, 44);

  if (ui.overlayType.equals("alert_zone")) {
    noFill();
    stroke(255, 60, 80, 170 + sin(t * 5) * 50);
    strokeWeight(4);
    ellipse(width * 0.5, height * 0.52, 520 + sin(t * 2) * 20, 320 + sin(t * 2) * 20);
  }
}

void drawCaption(DesignRule layout, DesignRule biome, DesignRule ui, int variation) {
  fill(8, 10, 14, 190);
  noStroke();
  rect(26, height - 88, width - 52, 58, 8);

  fill(245);
  textAlign(LEFT, TOP);
  text(
    "Data-driven map fragment " + (variation + 1) +
    " | layout cluster " + layout.clusterId +
    " | biome " + biome.dominantBiome +
    " | UI " + ui.dominantUi,
    46,
    height - 72
  );
  fill(190);
  text("Python clusters become Processing rules: boundaries, paths, terrain cells, obstacles, and overlay behaviour.", 46, height - 50);
}

void keyPressed() {
  if (key == ' ') {
    variationIndex = (variationIndex + 1) % totalVariations;
  } else if (key == 's' || key == 'S') {
    saveFrame("map_fragment_##.png");
  } else if (key == 'r' || key == 'R') {
    recording = !recording;
  }
}

color parseHexColor(String hex) {
  String cleaned = trim(hex);
  if (cleaned.startsWith("#")) {
    cleaned = cleaned.substring(1);
  }
  return unhex("FF" + cleaned);
}

class DesignRule {
  String ruleId;
  String datasetType;
  int clusterId;
  int sampleCount;
  String dominantBiome;
  String dominantUi;
  String designRole;
  String boundaryType;
  String overlayType;
  float pathDensity;
  int nodeCount;
  float obstacleDensity;
  float animationSpeed;
  color palette1;
  color palette2;
  color palette3;

  DesignRule(TableRow row) {
    ruleId = row.getString("rule_id");
    datasetType = row.getString("dataset_type");
    clusterId = row.getInt("kmeans_cluster");
    sampleCount = row.getInt("sample_count");
    dominantBiome = row.getString("dominant_biome");
    dominantUi = row.getString("dominant_ui");
    designRole = row.getString("design_role");
    boundaryType = row.getString("boundary_type");
    overlayType = row.getString("overlay_type");
    pathDensity = row.getFloat("path_density");
    nodeCount = row.getInt("node_count");
    obstacleDensity = row.getFloat("obstacle_density");
    animationSpeed = row.getFloat("animation_speed");
    palette1 = parseHexColor(row.getString("palette_1"));
    palette2 = parseHexColor(row.getString("palette_2"));
    palette3 = parseHexColor(row.getString("palette_3"));
  }
}
