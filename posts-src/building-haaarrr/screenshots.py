#!/usr/bin/env python3
"""Restyle the terminal screenshots to match the site.

Reads the untouched captures from git, recolours the navy background to the
site's near-black, turns the blue into the accent indigo, and crops each one to
what its caption talks about. Nothing is redrawn or moved.
Run:  python3 posts-src/building-haaarrr/screenshots.py
"""
import colorsys
import io
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DIR = "assets/posts/building-haaarrr"
SOURCE = "17aa1a5"  # last commit holding the original captures

CROPS = {  # left, top, right, bottom in the 1849x1075 capture
    "tui": (0, 40, 1849, 1075),
    "explain": (0, 62, 1849, 835),
    "subagents": (12, 72, 1392, 822),
    "permission": (428, 322, 1422, 764),
    "activity": (212, 128, 1440, 822),
    "viewer": (142, 105, 1252, 728),
    "usage": (428, 348, 1002, 762),
}


@lru_cache(maxsize=None)
def recolour(rgb):
    r, g, b = rgb
    if max(rgb) < 64:  # backgrounds: neutral and a step darker
        v = max(0, (r + g + b) // 3 - 10)
        return (v, v + 1, v + 2)
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if 200 <= h * 360 <= 225 and s > 0.3:  # blue to indigo
        return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(235 / 360, s * 0.85, v))
    return rgb


for name, box in CROPS.items():
    raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{SOURCE}:{DIR}/{name}.png"],
                         check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB").crop(box)
    im.putdata([recolour(p) for p in getattr(im, "get_flattened_data", im.getdata)()])
    im.save(ROOT / DIR / f"{name}.png", optimize=True)
    print(name, im.size)
