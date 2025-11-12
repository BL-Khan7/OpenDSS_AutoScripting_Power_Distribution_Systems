"""
utils.py
Helper utilities used across scripts.
"""
from pathlib import Path
import json


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def save_geojson(gdf, out_path):
    ensure_dir(Path(out_path).parent)
    gdf.to_file(out_path, driver='GeoJSON')
