from __future__ import annotations

import csv
import shutil
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from bs4 import BeautifulSoup
from PIL import Image


ROOT = Path("/Users/UCLDFPI/TERM2/Skill_python")
DATASET_DIR = ROOT / "python" / "dataset" / "source2_opengameart"
RAW_DIR = DATASET_DIR / "raw_downloads"
EXTRACT_DIR = DATASET_DIR / "extracted"
IMAGE_DIR = DATASET_DIR / "images"
METADATA_CSV = DATASET_DIR / "opengameart_metadata.csv"


ASSET_PAGES = [
    {
        "page_url": "https://opengameart.org/content/map-pack-180-assets",
        "asset_pack": "Map pack 180 assets",
        "author": "Kenney",
        "license": "CC0",
        "keyword": "game map overworld tiles level select landscape",
    },
    {
        "page_url": "https://opengameart.org/content/castle-dungeon",
        "asset_pack": "Castle Dungeon",
        "author": "Gary Shaw",
        "license": "CC-BY 4.0",
        "keyword": "castle dungeon top down rpg tilemap",
    },
    {
        "page_url": "https://opengameart.org/content/castle-dungeon-2",
        "asset_pack": "Castle Dungeon 2",
        "author": "Gary Shaw",
        "license": "CC-BY 4.0",
        "keyword": "castle dungeon fantasy rpg tilemap",
    },
    {
        "page_url": "https://opengameart.org/content/basic-map-tile-32x32",
        "asset_pack": "Basic map 32x32",
        "author": "Ivan Voirol",
        "license": "CC-BY 3.0 / GPL",
        "keyword": "basic map tile 32x32 rpg pixel art",
    },
]


def ensure_dirs() -> None:
    for path in [DATASET_DIR, RAW_DIR, EXTRACT_DIR, IMAGE_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def filename_from_url(url: str) -> str:
    return Path(unquote(urlparse(url).path)).name


def scrape_download_links(page_url: str) -> list[str]:
    response = requests.get(page_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        lower = href.lower()
        if "/sites/default/files/" in href and lower.endswith((".zip", ".png", ".jpg", ".jpeg")):
            if href.startswith("/"):
                href = "https://opengameart.org" + href
            links.append(href)
    return sorted(set(links))


def download_file(url: str) -> Path:
    local = RAW_DIR / filename_from_url(url)
    if local.exists() and local.stat().st_size > 0:
        return local
    with requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60, stream=True) as r:
        r.raise_for_status()
        with local.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 128):
                if chunk:
                    f.write(chunk)
    return local


def safe_extract_zip(zip_path: Path, target_dir: Path) -> None:
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.infolist():
            member_path = target_dir / member.filename
            if not str(member_path.resolve()).startswith(str(target_dir.resolve())):
                continue
            zf.extract(member, target_dir)


def collect_image_files(path: Path) -> list[Path]:
    if path.suffix.lower() == ".zip":
        target = EXTRACT_DIR / path.stem
        target.mkdir(parents=True, exist_ok=True)
        safe_extract_zip(path, target)
        return sorted(
            p
            for p in target.rglob("*")
            if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg"}
        )
    if path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        return [path]
    return []


def copy_valid_image(src: Path, image_id: str) -> tuple[Path, int, int] | None:
    try:
        with Image.open(src) as img:
            img = img.convert("RGBA") if img.mode in {"P", "LA"} else img.convert("RGB")
            width, height = img.size
            if width < 16 or height < 16:
                return None
            ext = ".png" if src.suffix.lower() == ".png" else ".jpg"
            dest = IMAGE_DIR / f"{image_id}{ext}"
            img.save(dest)
            return dest, width, height
    except Exception:
        return None


def main() -> None:
    ensure_dirs()
    rows = []
    seen_sources = set()
    counter = 0

    for asset in ASSET_PAGES:
        links = scrape_download_links(asset["page_url"])
        for link in links:
            downloaded = download_file(link)
            image_files = collect_image_files(downloaded)
            for src in image_files:
                source_key = str(src.resolve())
                if source_key in seen_sources:
                    continue
                seen_sources.add(source_key)
                image_id = f"oga_{counter:04d}"
                copied = copy_valid_image(src, image_id)
                if copied is None:
                    continue
                dest, width, height = copied
                rows.append(
                    {
                        "image_id": image_id,
                        "title": src.stem,
                        "keyword": asset["keyword"],
                        "type": "opengameart_game_map_assets",
                        "source": "OpenGameArt",
                        "source_page": asset["page_url"],
                        "file_url": link,
                        "asset_pack": asset["asset_pack"],
                        "author": asset["author"],
                        "license": asset["license"],
                        "width": width,
                        "height": height,
                        "local_path": str(dest),
                    }
                )
                counter += 1

    fieldnames = [
        "image_id",
        "title",
        "keyword",
        "type",
        "source",
        "source_page",
        "file_url",
        "asset_pack",
        "author",
        "license",
        "width",
        "height",
        "local_path",
    ]
    with METADATA_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Downloaded and indexed {len(rows)} OpenGameArt images")
    print(METADATA_CSV)


if __name__ == "__main__":
    main()
