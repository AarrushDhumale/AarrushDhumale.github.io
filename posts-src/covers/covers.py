#!/usr/bin/env python3
"""Generate the cover art for posts and projects.

Run:  python3 posts-src/covers/covers.py
Writes to assets/covers/. Thin line art on a transparent background (the page
draws the panel). Decorative only: no numbers, axes or labels.
"""
from __future__ import annotations

import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "covers"

FG = "#f7f8f8"
MUTED = "#8a8f98"
FAINT = "#62666d"
ACCENT = "#828fff"


def grid():
    return "".join(f'<path d="M{x} 30V330" opacity=".12"/>' for x in range(80, 600, 80)) + "".join(f'<path d="M50 {y}H590" opacity=".12"/>' for y in range(60, 330, 60))

def agent(hi):
    b = grid()
    mids = [(190, 180), (320, 180), (450, 180)]
    for i, (x, y) in enumerate(mids):
        b += f'<path d="M320 84C320 130 {x} 130 {x} {y-22}" stroke="{hi if i == 2 else MUTED}" opacity="{1 if i == 2 else .5}"/>'
        for j, dx in enumerate((-36, 36)):
            on = i == 2 and j == 1
            b += f'<path d="M{x} {y+22}C{x} 240 {x+dx} 235 {x+dx} 266" stroke="{hi if on else FAINT}"/><circle cx="{x+dx}" cy="280" r="13" stroke="{hi if on else MUTED}" fill="{hi if on else "none"}"/>'
        b += f'<rect x="{x-34}" y="{y-22}" width="68" height="44" rx="10" stroke="{hi if i == 2 else MUTED}"/>'
    return b + f'<rect x="270" y="50" width="100" height="40" rx="10" stroke="{FG}"/>'

def kernels(hi):
    b, rnd = grid(), random.Random(4)
    for row in range(4):
        x, y = 90, 72 + row * 58
        while x < 530:
            w = rnd.choice([34, 58, 86, 112]); w = min(w, 550 - x)
            on = rnd.random() < .22
            b += f'<rect x="{x}" y="{y}" width="{w-8}" height="42" rx="6" stroke="{hi if on else MUTED}" opacity="{1 if on else .65}"/>'
            if on: b += "".join(f'<path d="M{x+k} {y+42}l{min(20,w-8-k)} -{min(20,w-8-k)*2}" stroke="{hi}" opacity=".6"/>' for k in range(6, w-16, 9))
            x += w
    return b

def attention(hi):
    b, rnd, n = grid(), random.Random(9), 13
    for r in range(n):
        for c in range(n):
            x, y, d = 190 + c * 20, 50 + r * 20, abs(r - c)
            rad = max(1, 7.5 - d * 1.7) if c > 3 else rnd.choice([1, 2, 5])
            b += f'<circle cx="{x+10}" cy="{y+10}" r="{rad}" fill="{hi if d == 0 and c > 3 else MUTED}" stroke="none" opacity="{max(.25, 1 - d*.14)}"/>'
    return b

def default(hi):
    """Plain dot pattern for posts without their own cover."""
    b = grid()
    for i in range(20):
        for j in range(10):
            x, y = 130 + i * 20, 90 + j * 20
            lit = 62 < (((x - 320) / 1.7) ** 2 + (y - 180) ** 2) ** .5 < 84
            b += f'<circle cx="{x}" cy="{y}" r="{3 if lit else 1.5}" fill="{hi if lit else MUTED}" stroke="none" opacity="{1 if lit else .35}"/>'
    return b


def save(name, body):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="1280" height="720" '
        f'fill="none" stroke="{MUTED}" stroke-width="1.2">{body}</svg>\n', encoding="utf-8")
    print("wrote", name)


if __name__ == "__main__":
    save("haaarrr.svg", agent(ACCENT))
    save("scheduler.svg", kernels(FG))
    save("attention.svg", attention(FG))
    save("default.svg", default(FG))
