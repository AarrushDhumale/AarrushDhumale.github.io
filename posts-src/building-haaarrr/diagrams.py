#!/usr/bin/env python3
"""Generate the SVG diagrams for the haaarrr post.

Run:  python3 posts-src/building-haaarrr/diagrams.py
Writes to assets/posts/building-haaarrr/. Transparent background, site palette.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "posts" / "building-haaarrr"

# site palette
FG = "#e3e6ee"
MUTED = "#959bab"
SURFACE = "#181b24"
SURFACE2 = "#1f2330"
BORDER = "#2b3040"
BLUE = "#8ab4f8"
GREEN = "#7ee7c7"
AMBER = "#e6b673"
PURPLE = "#d2a8ff"
CORAL = "#f28b82"

UI = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'JetBrains Mono', ui-monospace, 'SF Mono', Menlo, monospace"

COLORS = {"blue": BLUE, "green": GREEN, "amber": AMBER, "purple": PURPLE, "coral": CORAL, "muted": MUTED}


def svg(w: int, h: int, body: str) -> str:
    markers = "".join(
        f'<marker id="a-{n}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M1 1.5 L8.5 5 L1 8.5" fill="none" stroke="{c}" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        for n, c in COLORS.items()
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="{UI}">\n<defs>{markers}</defs>\n{body}\n</svg>\n'
    )


def rect(x, y, w, h, fill=SURFACE, stroke=BORDER, rx=10, sw=1.2, dash=None, opacity=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{o} '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=15, fill=FG, weight=500, anchor="start", mono=False, spacing=None, italic=False):
    fam = f' font-family="{MONO}"' if mono else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{fam}{ls}{st}>{escape(s)}</text>')


def label(x, y, s, color=MUTED):
    """Small-caps lane label."""
    return text(x, y, s.upper(), size=11.5, fill=color, weight=700, spacing="1.4")


def box(x, y, w, h, title, sub=None, color=None, mono=False, fill=SURFACE, tsize=15):
    stroke = COLORS.get(color, BORDER) if color else BORDER
    sw = 1.6 if color else 1.2
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw)]
    cx = x + w / 2
    if sub:
        lines = sub.split("\n")
        top = y + h / 2 - 3 - (len(lines) - 1) * 8
        out.append(text(cx, top, title, tsize, FG, 600, "middle", mono=mono))
        for i, ln in enumerate(lines):
            out.append(text(cx, top + 19 + i * 16, ln, 12.5, MUTED, 400, "middle"))
    else:
        out.append(text(cx, y + h / 2 + 5, title, tsize, FG, 600, "middle", mono=mono))
    return "\n".join(out)


def chip(x, y, w, s, color=None, h=30, mono=True, size=12.5):
    stroke = COLORS.get(color, BORDER) if color else BORDER
    return rect(x, y, w, h, fill=SURFACE2, stroke=stroke, rx=7, sw=1.2) + text(
        x + w / 2, y + h / 2 + 4.5, s, size, FG, 500, "middle", mono=mono)


def arrow(d, color="muted", dash=None, sw=1.8):
    c = COLORS[color]
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round" marker-end="url(#a-{color})"{da}/>')


def badge(x, y, n, color="blue"):
    c = COLORS[color]
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{c}"/>'
            + text(x, y + 4.5, str(n), 13, "#101218", 800, "middle"))


def tag(x, y, s, color):
    """Pill with text, left aligned at x."""
    w = 14 + len(s) * 7.2
    c = COLORS[color]
    return (rect(x, y, w, 22, fill=SURFACE2, stroke=c, rx=11, sw=1.2)
            + text(x + w / 2, y + 15, s, 12, c, 700, "middle"))


def save(name: str, w: int, h: int, body: str):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(svg(w, h, body), encoding="utf-8")
    print("wrote", name)


# --------------------------------------------------------------------------- architecture
def architecture():
    W, H = 960, 690
    b = []
    # interfaces
    b.append(label(30, 28, "Interfaces"))
    for i, (t, s) in enumerate([("Full-screen TUI", "Textual"), ("Plain REPL", "ANSI terminal"), ("Headless", "haaarrr -p \"task\"")]):
        b.append(box(30 + i * 194, 40, 182, 62, t, s))
    b.append(arrow("M315 102 L315 142"))
    b.append(text(327, 127, "task in, events out", 12.5, MUTED, 400))

    # core
    b.append(rect(30, 142, 570, 214, fill="none", stroke=BLUE, rx=14, sw=1.4, dash="5 5"))
    b.append(label(46, 166, "Agent core", BLUE))
    b.append(box(46, 180, 208, 78, "Agent loop", "ask, run tools, repeat", color="blue", fill=SURFACE2, tsize=17))
    b.append(box(268, 180, 150, 78, "Workflows", "6 patterns"))
    b.append(box(432, 180, 152, 78, "Subagents", "scoped child agents"))
    b.append(box(46, 272, 160, 66, "Sessions", "append-only JSONL"))
    b.append(box(220, 272, 170, 66, "Compaction", "shorten, then summarise"))
    b.append(box(404, 272, 180, 66, "Router", "local model, then remote"))

    # providers
    b.append(label(730, 166, "Model providers"))
    b.append(rect(710, 142, 220, 214, fill="none", stroke=BORDER, rx=14))
    for i, (t, s) in enumerate([("OpenRouter", "default"), ("Anthropic API", "native adapter"), ("Local model", "Ollama-compatible")]):
        b.append(box(724, 178 + i * 56, 192, 48, t, s, mono=False, tsize=14))
    b.append(arrow("M600 232 L706 232", "blue"))
    b.append(arrow("M706 268 L600 268", "blue"))
    b.append(text(653, 222, "request", 12, MUTED, 400, "middle"))
    b.append(text(653, 288, "stream", 12, MUTED, 400, "middle"))

    # guardrails
    b.append(arrow("M315 356 L315 396"))
    b.append(text(327, 381, "every tool call", 12.5, MUTED, 400))
    b.append(rect(30, 396, 570, 100, fill="none", stroke=AMBER, rx=14, sw=1.4, dash="5 5"))
    b.append(label(46, 420, "Guardrails", AMBER))
    names = ["Permission rules", "Shell classifier", "Checkpoints, undo", "Optional sandbox", "Hooks (JSON)"]
    xs = [46, 154, 262, 370, 478]
    ws = [100, 100, 100, 100, 106]
    for n, x, w in zip(names, xs, ws):
        b.append(rect(x, 436, w, 44, fill=SURFACE2, stroke=BORDER, rx=7))
        parts = n.split(" ")
        if len(parts) > 1:
            b.append(text(x + w / 2, 455, parts[0], 12.5, FG, 600, "middle"))
            b.append(text(x + w / 2, 471, " ".join(parts[1:]), 12.5, FG, 600, "middle"))
        else:
            b.append(text(x + w / 2, 463, n, 12.5, FG, 600, "middle"))

    # tools
    b.append(arrow("M315 496 L315 530"))
    b.append(text(327, 518, "only if allowed", 12.5, MUTED, 400))
    b.append(rect(30, 530, 570, 126, fill="none", stroke=GREEN, rx=14, sw=1.4, dash="5 5"))
    b.append(label(46, 554, "Tools", GREEN))
    row1 = ["read_file", "list_files", "grep", "repo_map"]
    row2 = ["write_file", "edit_file", "bash", "use_skill"]
    for r, (names, y) in enumerate([(row1, 566), (row2, 610)]):
        for i, n in enumerate(names):
            b.append(chip(46 + i * 138, y, 128, n, size=13))
    # mcp
    b.append(rect(710, 530, 220, 126, fill="none", stroke=BORDER, rx=14))
    b.append(label(730, 554, "Outside the process"))
    b.append(box(724, 566, 192, 40, "MCP servers", "stdio", tsize=14))
    b.append(box(724, 612, 192, 36, "Your shell and files", None, tsize=13.5))
    b.append(arrow("M600 586 L706 586", "green"))
    b.append(arrow("M600 630 L706 630", "green"))

    save("architecture.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- loop
def loop():
    W, H = 960, 400
    b = []
    cy = 150
    # nodes
    b.append(box(20, cy - 36, 110, 72, "You", "give a task", color="muted", fill=SURFACE2))
    b.append(box(170, cy - 44, 170, 88, "Build request", "history + tool list,\nshortened", color="blue"))
    b.append(box(380, cy - 44, 160, 88, "Model replies", "streamed text and\ntool requests", color="blue"))
    # diamond
    dx, dy = 610, cy
    b.append(f'<path d="M{dx} {dy-48} L{dx+68} {dy} L{dx} {dy+48} L{dx-68} {dy} Z" fill="{SURFACE}" stroke="{AMBER}" stroke-width="1.6"/>')
    b.append(text(dx, dy - 3, "Tool", 14.5, FG, 600, "middle"))
    b.append(text(dx, dy + 14, "requested?", 14.5, FG, 600, "middle"))
    # right side
    b.append(box(790, cy - 90, 150, 60, "Final answer", None, color="green", fill=SURFACE2))
    b.append(box(790, cy + 30, 150, 60, "Permission check", None, color="amber"))
    # run tools below
    b.append(box(560, 290, 200, 76, "Run tools", "read-only ones in parallel", color="green"))
    b.append(box(170, 290, 200, 76, "Append results", "one message, call order", color="blue"))

    # arrows
    b.append(arrow(f"M130 {cy} L168 {cy}"))
    b.append(arrow(f"M340 {cy} L378 {cy}"))
    b.append(arrow(f"M540 {cy} L{dx-70} {cy}"))
    b.append(arrow(f"M{dx} {dy-48} L{dx} {cy-60} L788 {cy-60}", "green"))
    b.append(text(700, cy - 68, "no", 13, GREEN, 700))
    b.append(arrow(f"M{dx} {dy+48} L{dx} {cy+60} L788 {cy+60}", "amber"))
    b.append(text(700, cy + 80, "yes", 13, AMBER, 700))
    # permission -> run tools (down-left)
    b.append(arrow(f"M865 {cy+90} L865 328 L762 328", "amber"))
    b.append(text(852, 262, "allowed, or", 12.5, MUTED, 400, "end"))
    b.append(text(852, 278, "you approve", 12.5, MUTED, 400, "end"))
    # run -> append
    b.append(arrow("M558 328 L372 328", "green"))
    # append -> build request (loop back)
    b.append(arrow("M270 288 L270 ~", "blue").replace("~", "198"))
    b.append(text(282, 252, "next turn", 12.5, BLUE, 700))
    # numbering
    for n, (x, y) in enumerate([(176, cy - 52), (386, cy - 52), (dx - 4, cy - 62), (796, cy + 22), (566, 282), (176, 282)], 1):
        pass
    b.append(badge(184, cy - 56, 1))
    b.append(badge(394, cy - 56, 2))
    b.append(badge(dx - 62, cy - 30, 3, "amber"))
    b.append(badge(800, cy + 24, 4, "amber"))
    b.append(badge(570, 284, 5, "green"))
    b.append(badge(178, 284, 6))
    # denied note
    b.append(text(790, 362, "denied: the error goes back", 12.5, CORAL, 500))
    b.append(text(790, 378, "to the model as a result", 12.5, CORAL, 500))
    # title
    b.append(label(20, 30, "One turn of the agent loop"))
    b.append(text(20, 58, "The loop ends when the model answers without asking for a tool.", 14, MUTED, 400))
    save("agent-loop.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- stages
def stages():
    W, H = 1100, 530
    b = []
    lanes = [
        ("A", "A working agent", BLUE, [
            ("1", "Loop and streaming", "Hand-written SSE parser, tool loop"),
            ("2", "Tools and permissions", "Read, edit, bash, allow/ask/deny"),
            ("3", "Providers and caching", "OpenRouter, Anthropic, reasoning"),
        ]),
        ("B", "Safe and durable", AMBER, [
            ("4", "Sessions, compaction", "JSONL history, summaries"),
            ("5", "Modes and undo", "Permission levels, checkpoints"),
            ("6", "Explanations", "Plain-English tool narration"),
        ]),
        ("C", "Orchestration", GREEN, [
            ("7", "Model routing", "Local model first, then remote"),
            ("8", "Workflows", "Six patterns, a selector"),
            ("9", "Subagents", "Spawn limits, scoped tools"),
        ]),
        ("D", "Efficiency and reach", PURPLE, [
            ("10", "Efficiency", "Parallel reads, trimming, budget"),
            ("11", "Skills and extraction", "SKILL.md files, JSON schema"),
        ]),
    ]
    colw, gap = 245, 26
    for i, (key, title, color, cards) in enumerate(lanes):
        x = 30 + i * (colw + gap)
        b.append(rect(x, 70, colw, 330, fill="none", stroke=color, rx=14, sw=1.4, dash="5 5"))
        b.append(text(x + 16, 98, title, 16, color, 700))
        for j, (n, t, s) in enumerate(cards):
            y = 116 + j * 98
            b.append(rect(x + 12, y, colw - 24, 84, fill=SURFACE, stroke=BORDER, rx=10))
            b.append(f'<circle cx="{x+36}" cy="{y+24}" r="13" fill="{color}"/>')
            b.append(text(x + 36, y + 29, n, 12.5 if len(n) > 1 else 14, "#101218", 800, "middle"))
            b.append(text(x + 58, y + 29, t, 14.5, FG, 600))
            b.append(text(x + 24, y + 56, s, 12.5, MUTED, 400))
        if i < 3:
            ax = x + colw + 3
            b.append(arrow(f"M{ax} 90 L{ax + gap - 6} 90", "muted"))
    b.append(label(30, 36, "The build order"))
    b.append(text(30, 56, "Each stage had to pass its tests before the next one began.", 14, MUTED, 400))
    # extensions strip
    b.append(arrow("M550 400 L550 424", "muted"))
    b.append(rect(30, 424, 1040, 86, fill=SURFACE2, stroke=BORDER, rx=12))
    b.append(label(48, 452, "Then, as extensions"))
    xs = 48
    for t in ["Full-screen TUI", "MCP client", "Hooks", "OS sandbox", "Git checkpoints", "Evals", "Repo map", "Attachments"]:
        w = 20 + len(t) * 7.1
        b.append(chip(xs, 466, w, t, mono=False, h=26, size=12.5))
        xs += w + 8
    save("stages.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- permissions
def permissions():
    W, H = 960, 470
    b = []
    b.append(label(30, 30, "How a tool call is decided"))
    b.append(text(30, 52, "Checks run top to bottom. The first one that matches ends the walk.", 14, MUTED, 400))
    # call
    b.append(box(30, 190, 130, 70, "Tool call", "e.g. bash: git push", color="blue", fill=SURFACE2))
    # checks
    cx = 250
    checks = [
        (96, "1", "Policy says deny?", "hard rules; beat even yolo"),
        (190, "2", "Any rule matches?", "deny, then allow, then ask"),
        (284, "3", "No rule: read-only tool?", "read, list, grep"),
    ]
    for y, n, t, s in checks:
        b.append(rect(cx, y, 270, 72, fill=SURFACE, stroke=AMBER, rx=10, sw=1.5))
        b.append(badge(cx + 26, y + 36, n, "amber"))
        b.append(text(cx + 50, y + 33, t, 15, FG, 600))
        b.append(text(cx + 50, y + 54, s, 12.5, MUTED, 400))
    b.append(arrow("M160 225 L248 132"))
    b.append(arrow("M385 168 L385 188", "muted"))
    b.append(text(395, 182, "no deny", 12, MUTED, 600))
    b.append(arrow("M385 262 L385 282", "muted"))
    b.append(text(395, 276, "no rule", 12, MUTED, 600))
    # outcomes
    ox = 700
    b.append(rect(ox, 96, 230, 72, fill=SURFACE2, stroke=CORAL, rx=10, sw=1.8))
    b.append(text(ox + 20, 126, "Denied", 17, CORAL, 700))
    b.append(text(ox + 20, 148, "error returned to the model", 12.5, MUTED, 400))
    b.append(rect(ox, 190, 230, 72, fill=SURFACE2, stroke=GREEN, rx=10, sw=1.8))
    b.append(text(ox + 20, 220, "Runs", 17, GREEN, 700))
    b.append(text(ox + 20, 242, "no prompt", 12.5, MUTED, 400))
    b.append(rect(ox, 284, 230, 72, fill=SURFACE2, stroke=AMBER, rx=10, sw=1.8))
    b.append(text(ox + 20, 314, "Asks you", 17, AMBER, 700))
    b.append(text(ox + 20, 336, "once, always, or deny", 12.5, MUTED, 400))
    # arrows from checks 1 and 2 to outcomes
    b.append(arrow(f"M520 120 L{ox-2} 120", "coral"))
    b.append(text(610, 112, "yes", 12, CORAL, 700, "middle"))
    b.append(arrow(f"M520 204 L640 204 L640 150 L{ox-2} 150", "coral"))
    b.append(text(530, 198, "deny", 12, CORAL, 700))
    b.append(arrow(f"M520 226 L{ox-2} 226", "green"))
    b.append(text(530, 220, "allow", 12, GREEN, 700))
    b.append(arrow(f"M520 248 L660 248 L660 318 L{ox-2} 318", "amber"))
    b.append(text(530, 242, "ask", 12, AMBER, 700))
    # check 3 has its own two outcomes
    b.append(arrow("M520 306 L546 306", "green"))
    b.append(rect(548, 294, 96, 24, fill=SURFACE2, stroke=GREEN, rx=12, sw=1.2))
    b.append(text(596, 310, "yes: runs", 12, GREEN, 700, "middle"))
    b.append(arrow("M520 336 L546 336", "amber"))
    b.append(rect(548, 324, 96, 24, fill=SURFACE2, stroke=AMBER, rx=12, sw=1.2))
    b.append(text(596, 340, "no: asks you", 12, AMBER, 700, "middle"))
    # levels
    b.append(rect(30, 392, 900, 58, fill="none", stroke=BORDER, rx=12))
    b.append(label(48, 416, "Levels change the default for step 3"))
    b.append(text(48, 438, "manual", 13, FG, 700, mono=True))
    b.append(text(112, 438, "asks before anything that is not read-only", 13, MUTED, 400))
    b.append(text(430, 438, "auto-safe", 13, FG, 700, mono=True))
    b.append(text(520, 438, "also allows commands rated safe", 13, MUTED, 400))
    b.append(text(770, 438, "yolo", 13, FG, 700, mono=True))
    b.append(text(812, 438, "never asks", 13, MUTED, 400))
    save("permissions.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- screen
def screen():
    W, H = 960, 600
    b = []
    b.append(rect(20, 20, 920, 560, fill="#12141b", stroke=BORDER, rx=14, sw=1.5))
    # status bar
    b.append(rect(20, 20, 920, 34, fill=SURFACE2, stroke=BORDER, rx=14))
    b.append(text(38, 42, "model", 12, MUTED, 400, mono=True))
    x = 90
    for t in ["sonnet", "code", "manual", "prompt_chain", "session 4f2a", "git checkpoints on"]:
        w = 16 + len(t) * 7.4
        b.append(chip(x, 27, w, t, h=20, size=11.5))
        x += w + 8
    # conversation
    b.append(rect(34, 66, 520, 420, fill=SURFACE, stroke=BORDER, rx=10))
    b.append(label(50, 90, "Conversation"))
    b.append(rect(50, 104, 300, 40, fill=SURFACE2, stroke=BORDER, rx=8))
    b.append(text(62, 129, "Find why the truncation test fails.", 13.5, FG, 500))
    b.append(rect(190, 158, 350, 84, fill="#162033", stroke=BLUE, rx=8))
    for i, line in enumerate(["The test expects 20 lines but", "truncate.py counts bytes. I changed", "it to count lines and re-ran the test."]):
        b.append(text(204, 182 + i * 20, line, 13.5, FG, 400))
    b.append(rect(50, 256, 230, 40, fill=SURFACE2, stroke=BORDER, rx=8))
    b.append(text(62, 281, "Good. Add a second test.", 13.5, FG, 500))
    b.append(text(50, 330, "Only what you and the model say lives here.", 13, MUTED, 400, italic=True))
    b.append(text(50, 349, "Tool calls and diffs are kept off the page.", 13, MUTED, 400, italic=True))
    # composer
    b.append(rect(34, 496, 520, 70, fill=SURFACE, stroke=BLUE, rx=10, sw=1.4))
    b.append(text(50, 524, "> ", 14, BLUE, 700, mono=True))
    b.append(text(70, 524, "Describe the next task...", 13.5, MUTED, 400))
    # workflow log
    b.append(rect(568, 66, 358, 206, fill=SURFACE, stroke=GREEN, rx=10, sw=1.5))
    b.append(label(584, 90, "Workflow log", GREEN))
    rows = [("grep", "pattern: truncate", "ok", GREEN), ("read_file", "tools/truncate.py", "ok", GREEN),
            ("edit_file", "tools/truncate.py  +3 -2", "ok", GREEN), ("bash", "pytest -k truncation", "1 failed", CORAL),
            ("edit_file", "tools/truncate.py  +1 -1", "ok", GREEN)]
    for i, (t, d, st, c) in enumerate(rows):
        y = 104 + i * 32
        b.append(rect(582, y, 330, 26, fill=SURFACE2, stroke=BORDER, rx=6))
        b.append(text(592, y + 17.5, t, 12, BLUE, 700, mono=True))
        b.append(text(668, y + 17.5, d, 11.5, MUTED, 400, mono=True))
        b.append(text(904, y + 17.5, st, 11.5, c, 700, "end"))
    # files
    b.append(rect(568, 284, 358, 202, fill=SURFACE, stroke=PURPLE, rx=10, sw=1.5))
    b.append(label(584, 308, "Files", PURPLE))
    tree = [(0, "haaarrr/", False), (1, "agent/", False), (1, "tools/", False), (2, "edit_file.py", False),
            (2, "truncate.py", True), (1, "providers/", False), (0, "tests/", False)]
    for i, (lvl, name, hot) in enumerate(tree):
        y = 326 + i * 20
        if hot:
            b.append(rect(580, y - 13, 190, 19, fill="#2a2140", stroke="none", rx=4, sw=0))
        b.append(text(590 + lvl * 16, y, name, 12, PURPLE if hot else FG, 600 if hot else 400, mono=True))
    b.append(rect(786, 318, 128, 160, fill=SURFACE2, stroke=BORDER, rx=6))
    b.append(text(796, 338, "truncate.py", 11.5, FG, 700, mono=True))
    for i, w in enumerate([96, 70, 88, 60, 82, 50]):
        b.append(rect(796, 350 + i * 17, w, 7, fill=BORDER, stroke="none", rx=3, sw=0))
    b.append(rect(796, 402, 86, 7, fill=GREEN, stroke="none", rx=3, sw=0, opacity=0.7))
    # chips
    b.append(rect(568, 498, 176, 68, fill=SURFACE, stroke=AMBER, rx=10, sw=1.5))
    b.append(label(582, 520, "Usage", AMBER))
    b.append(text(582, 546, "$0.04", 15, FG, 700, mono=True))
    b.append(text(646, 546, "18% context", 12.5, MUTED, 400))
    b.append(rect(754, 498, 172, 68, fill=SURFACE, stroke=BLUE, rx=10, sw=1.5))
    b.append(label(768, 520, "Activity", BLUE))
    b.append(text(768, 546, "1 tool, 3 agents", 13.5, FG, 600))
    # callouts
    for n, x, y, c in [(1, 34, 66, "blue"), (2, 922, 66, "green"), (3, 922, 284, "purple"), (4, 922, 498, "blue")]:
        b.append(badge(x, y, n, c))
    save("screen-layout.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- agent tree
def agent_tree():
    W, H = 960, 440
    b = []
    b.append(label(30, 30, "Activity view: who is doing what"))
    b.append(text(30, 52, "Every agent shows its own task, status and cost. Click a card to read the full prompt.", 14, MUTED, 400))

    def card(x, y, w, title, task, status, color, cost):
        out = [rect(x, y, w, 96, fill=SURFACE, stroke=COLORS[color], rx=12, sw=1.6)]
        out.append(text(x + 16, y + 28, title, 15, FG, 700))
        out.append(text(x + 16, y + 52, task, 12.5, MUTED, 400))
        out.append(tag(x + 16, y + 64, status, color))
        out.append(text(x + w - 16, y + 80, cost, 12.5, MUTED, 400, "end", mono=True))
        return "\n".join(out)

    b.append(card(330, 76, 300, "main agent", "task: make the truncation test pass", "running", "blue", "$0.04"))
    b.append(card(40, 250, 280, "subagent A", "task: find the failing test", "done", "green", "$0.01"))
    b.append(card(340, 250, 280, "subagent B", "task: read the config loader", "failed", "coral", "$0.01"))
    b.append(card(640, 250, 280, "subagent C", "task: list files that use truncate", "running", "blue", "$0.00"))
    for x in (180, 480, 780):
        b.append(arrow(f"M480 172 L480 205 L{x} 205 L{x} 248", "muted"))
    b.append(rect(340, 358, 280, 60, fill=SURFACE2, stroke=CORAL, rx=10, sw=1.4))
    b.append(text(356, 382, "why it failed", 11.5, CORAL, 700, spacing="1"))
    b.append(text(356, 403, "config.py: file not found", 13, FG, 500, mono=True))
    b.append(arrow("M480 346 L480 356", "coral", sw=1.4))
    save("agent-tree.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- shrink
def shrink():
    W, H = 960, 330
    b = []
    b.append(label(30, 30, "Shrink first, summarise last"))
    b.append(text(30, 52, "Characters sent over 12 iterations of the offline benchmark.", 14, MUTED, 400))
    data = [("Full history", 279398, MUTED, "as it stands"),
            ("Drop repeated reads", 168266, BLUE, "same file read twice"),
            ("Trim stale results", 107661, GREEN, "old tool output shortened")]
    maxw = 600
    for i, (name, v, c, note) in enumerate(data):
        y = 82 + i * 62
        w = maxw * v / 279398
        b.append(text(30, y + 20, name, 14.5, FG, 600))
        b.append(text(30, y + 38, note, 12, MUTED, 400))
        b.append(rect(230, y, w, 36, fill=c, stroke="none", rx=7, sw=0, opacity=0.9))
        b.append(text(230 + w + 12, y + 24, f"{v:,}", 14.5, FG, 700, mono=True))
    b.append(text(790, 144, "40% less", 15, BLUE, 700))
    b.append(text(790, 206, "61% less in total", 15, GREEN, 700))
    # last resort
    b.append(rect(30, 270, 900, 44, fill="none", stroke=AMBER, rx=10, sw=1.4, dash="5 5"))
    b.append(text(48, 297, "Still too big?", 14.5, AMBER, 700))
    b.append(text(160, 297, "Ask a model to summarise the older turns. Keep the recent ones. Never split a tool request from its result.", 13.5, MUTED, 400))
    save("context-shrink.svg", W, H, "\n".join(b))


# --------------------------------------------------------------------------- routing
def routing():
    W, H = 960, 290
    b = []
    b.append(label(30, 30, "Local first, remote when needed"))
    b.append(text(30, 52, "Each dot is one of the 20 steps in the offline benchmark.", 14, MUTED, 400))
    # dots
    for i in range(20):
        x = 50 + i * 24
        remote = i >= 17
        c = AMBER if remote else BLUE
        b.append(f'<circle cx="{x}" cy="96" r="9" fill="{c}"/>')
    b.append(box(40, 150, 420, 88, "Local model", "17 steps, no request cost", color="blue"))
    b.append(box(540, 150, 380, 88, "Remote model", "3 steps, plus any step the local model fails", color="amber"))
    b.append(arrow("M460 194 L536 194", "amber", dash="6 5"))
    b.append(text(498, 184, "step fails", 12.5, AMBER, 700, "middle"))
    b.append(arrow("M242 110 L242 146", "blue"))
    b.append(arrow("M506 110 L506 128 L730 128 L730 146", "amber"))
    b.append(text(30, 270, "Fixed benchmark data, not real models: $0.20 if every step went remote, $0.03 with routing.", 13, MUTED, 400))
    save("routing.svg", W, H, "\n".join(b))


if __name__ == "__main__":
    architecture()
    loop()
    stages()
    permissions()
    screen()
    agent_tree()
    shrink()
    routing()
