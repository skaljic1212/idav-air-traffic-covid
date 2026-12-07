"""Download Natural Earth 1:50m coastlines and land borders and write dashboard/outlines_50m.json.

Smoother than the Basemap "coarse" outlines in outputs/analysis_outputs/map_context.json (same format:
EPSG:6933 metres, one list of [x, y] points per line). build_dashboard.py uses this file when it exists.
Natural Earth is public domain: https://www.naturalearthdata.com

Usage: python dashboard/make_outlines.py
"""
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.analysis import CRS, X0, X1, Y0, Y1  # noqa: E402

BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/"
LAYERS = {"coasts": "ne_50m_coastline.geojson", "borders": "ne_50m_admin_0_boundary_lines_land.geojson"}
MARGIN = 100_000  # keep lines slightly beyond the rectangle so they run to its edge
forward = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)


def lines_of(geometry):
    if geometry["type"] == "LineString":
        return [geometry["coordinates"]]
    if geometry["type"] == "MultiLineString":
        return geometry["coordinates"]
    return []


def clip(xs, ys):
    """Split a projected line into the runs of points inside the (enlarged) study rectangle."""
    inside = (xs >= X0 - MARGIN) & (xs < X1 + MARGIN) & (ys >= Y0 - MARGIN) & (ys < Y1 + MARGIN)
    runs, start = [], None
    for i, ok in enumerate(np.append(inside, False)):
        if ok and start is None:
            start = i
        elif not ok and start is not None:
            if i - start >= 2:
                runs.append(np.column_stack((xs[start:i], ys[start:i])).round().astype(int).tolist())
            start = None
    return runs


out = {}
for name, file in LAYERS.items():
    with urllib.request.urlopen(BASE + file, timeout=60) as response:
        features = json.load(response)["features"]
    polylines = []
    for feature in features:
        for line in lines_of(feature["geometry"]):
            a = np.asarray(line, float)
            xs, ys = forward.transform(a[:, 0], a[:, 1])
            polylines += clip(np.asarray(xs), np.asarray(ys))
    out[name] = polylines
    print(f"{name}: {len(polylines)} lines, {sum(map(len, polylines)):,} points")
path = ROOT / "dashboard" / "outlines_50m.json"
path.write_text(json.dumps(out, separators=(",", ":")))
print(f"Wrote {path} ({path.stat().st_size / 1e3:.0f} kB)")
