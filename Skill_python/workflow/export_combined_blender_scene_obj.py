from __future__ import annotations

import re
from pathlib import Path


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
MODEL_DIR = ROOT / "blender" / "outputs" / "models"
OUT_OBJ = ROOT / "blender" / "outputs" / "virtual_game_map_20_fragments_scene.obj"
OUT_MTL = ROOT / "blender" / "outputs" / "virtual_game_map_20_fragments_scene.mtl"


GRID_COLS = 5
SPACING_X = 12.0
SPACING_Y = 12.0


def parse_obj(path: Path):
    verts = []
    faces_by_mat = []
    current_mat = "base_palette"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            _, x, y, z = line.split()[:4]
            verts.append((float(x), float(y), float(z)))
        elif line.startswith("usemtl "):
            current_mat = line.split(maxsplit=1)[1].strip()
        elif line.startswith("f "):
            idxs = [int(re.split(r"/", part)[0]) for part in line.split()[1:]]
            faces_by_mat.append((current_mat, idxs))
    return verts, faces_by_mat


def read_first_mtl() -> str:
    first = MODEL_DIR / "map_fragment_01.mtl"
    return first.read_text(encoding="utf-8")


def main() -> None:
    obj_files = sorted(MODEL_DIR.glob("map_fragment_*.obj"))
    if not obj_files:
        raise SystemExit("No fragment OBJ files found. Run export_processing_maps_to_obj.py first.")

    OUT_MTL.write_text(read_first_mtl(), encoding="utf-8")

    all_verts = []
    all_faces = []
    offset = 0
    for i, obj_path in enumerate(obj_files[:20]):
        verts, faces = parse_obj(obj_path)
        col = i % GRID_COLS
        row = i // GRID_COLS
        tx = (col - (GRID_COLS - 1) / 2) * SPACING_X
        ty = ((20 // GRID_COLS - 1) / 2 - row) * SPACING_Y
        transformed = [(x + tx, y + ty, z) for x, y, z in verts]
        all_verts.extend(transformed)
        for mat, face in faces:
            all_faces.append((mat, [idx + offset for idx in face]))
        offset += len(verts)

    with OUT_OBJ.open("w", encoding="utf-8") as f:
        f.write(f"mtllib {OUT_MTL.name}\n")
        f.write("o virtual_game_map_20_fragments_scene\n")
        for x, y, z in all_verts:
            f.write(f"v {x:.4f} {y:.4f} {z:.4f}\n")

        last_mat = None
        for mat, face in all_faces:
            if mat != last_mat:
                f.write(f"usemtl {mat}\n")
                last_mat = mat
            f.write("f " + " ".join(str(idx) for idx in face) + "\n")

    print(OUT_OBJ)


if __name__ == "__main__":
    main()
