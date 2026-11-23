#!/usr/bin/env python3
"""Download Iran OSM extract, clip provinces (roads only), write versions.json."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROVINCES_FILE = ROOT / "provinces.json"
VERSIONS_FILE = ROOT / "versions.json"
IRAN_PBF = ROOT / "iran-latest.osm.pbf"
GEOFABRIK_URL = "https://download.geofabrik.de/asia/iran-latest.osm.pbf"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)


def ensure_osmium() -> None:
    try:
        subprocess.check_call(["osmium", "--version"], stdout=subprocess.DEVNULL)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("osmium not found", file=sys.stderr)
        sys.exit(1)


def download_iran() -> None:
    if IRAN_PBF.exists() and IRAN_PBF.stat().st_size > 50_000_000:
        print(f"Using existing {IRAN_PBF} ({IRAN_PBF.stat().st_size // 1_000_000} MB)")
        return
    run(["curl", "-L", "--fail", "--retry", "3", "-o", str(IRAN_PBF), GEOFABRIK_URL])


def extract_province(pid: str, bbox: list[float]) -> Path:
    """bbox = [min_lon, min_lat, max_lon, max_lat]"""
    DATA.mkdir(parents=True, exist_ok=True)
    out = DATA / f"{pid}-roads.osm.pbf"
    # left,bottom,right,top for osmium = min_lon,min_lat,max_lon,max_lat
    bbox_str = ",".join(str(x) for x in bbox)
    tmp = DATA / f"{pid}-clip.osm.pbf"
    run(
        [
            "osmium",
            "extract",
            "--bbox",
            bbox_str,
            "--strategy",
            "complete_ways",
            "-o",
            str(tmp),
            "-O",
            str(IRAN_PBF),
        ]
    )
    # Keep only highway ways (and their nodes via complete_ways already done)
    run(
        [
            "osmium",
            "tags-filter",
            str(tmp),
            "w/highway",
            "-o",
            str(out),
            "-O",
        ]
    )
    tmp.unlink(missing_ok=True)
    return out


def main() -> None:
    ensure_osmium()
    download_iran()

    provinces = json.loads(PROVINCES_FILE.read_text(encoding="utf-8"))["provinces"]
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    version_tag = datetime.now(timezone.utc).strftime("%Y%m%d")

    repo = os.environ.get("GITHUB_REPOSITORY", "riazilab/Hud2-Offline-Data")
    result: dict = {
        "generated_at": generated_at,
        "source": GEOFABRIK_URL,
        "version_tag": version_tag,
        "provinces": {},
    }

    for p in provinces:
        pid = p["id"]
        print(f"=== {pid} ({p.get('name_fa', '')}) ===", flush=True)
        out = extract_province(pid, p["bbox"])
        size_mb = round(out.stat().st_size / (1024 * 1024), 2)
        # URL will point to raw main branch after commit, or release asset if uploaded
        url = f"https://github.com/{repo}/releases/download/v{version_tag}/{pid}-roads.osm.pbf"
        result["provinces"][pid] = {
            "id": pid,
            "name_fa": p.get("name_fa"),
            "name_en": p.get("name_en"),
            "version": version_tag,
            "updated": generated_at[:10],
            "size_mb": size_mb,
            "file": f"data/{pid}-roads.osm.pbf",
            "url": url,
        }
        print(f"  -> {size_mb} MB", flush=True)

    VERSIONS_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Wrote", VERSIONS_FILE)


if __name__ == "__main__":
    main()
