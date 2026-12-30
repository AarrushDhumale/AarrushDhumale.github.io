#!/usr/bin/env python3
"""Generate the SVG diagrams for the haaarrr post.

Run:  python3 posts-src/building-haaarrr/diagrams.py
Writes to assets/posts/building-haaarrr/. Transparent background, site palette.
"""
from __future__ import annotations

from base64 import b64encode
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "posts" / "building-haaarrr"

# site palette
FG = "#f7f8f8"
MUTED = "#8a8f98"
SURFACE = "#0f1011"
SURFACE2 = "#17181a"
BORDER = "#2a2b2f"
BLUE = "#828fff"
GREEN = "#4cb782"
AMBER = "#f2c94c"
PURPLE = "#b59aff"
CORAL = "#eb5757"

UI = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'JetBrains Mono', ui-monospace, 'SF Mono', Menlo, monospace"

COLORS = {"blue": BLUE, "green": GREEN, "amber": AMBER, "purple": PURPLE, "coral": CORAL, "muted": MUTED}


def font_face() -> str:
    """Inter (SIL Open Font License), latin subset, as served by Google Fonts."""
    data = b64encode((Path(__file__).parent / "inter-latin.woff2").read_bytes()).decode()
    return ("<style>@font-face{font-family:'Inter';font-weight:300 800;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}</style>")


def svg(w: int, h: int, body: str) -> str:
    markers = "".join(
        f'<marker id="a-{n}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M1 1.5 L8.5 5 L1 8.5" fill="none" stroke="{c}" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        for n, c in COLORS.items()
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="{UI}">\n<defs>{font_face()}{markers}</defs>\n{body}\n</svg>\n'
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
            + text(x, y + 4.5, str(n), 13, "#08090a", 800, "middle"))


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


# The four diagrams used by the post are 672 wide, the width of the text column,
# so their font sizes are the sizes readers see. One accent; everything else grey.
def shifted(b):
    return '<g transform="translate(4 4)">' + "\n".join(b) + "</g>"


def group(x, y, w, h, title):
    return rect(x, y, w, h, fill="none", stroke=BORDER, rx=8) + label(x + 14, y + 22, title)


def lines(cx, y, parts, size=13, fill=MUTED, weight=400, anchor="middle", step=17):
    return "".join(text(cx, y + i * step, p, size, fill, weight, anchor) for i, p in enumerate(parts))


def architecture():
    b = [label(0, 12, "Interfaces")]
    for i, (t, s) in enumerate([("Full-screen TUI", "Textual"), ("Plain REPL", "ANSI terminal"), ("Headless", 'haaarrr -p "task"')]):
        b.append(box(i * 226, 22, 212, 56, t, s, tsize=14))
    b.append(arrow("M232 78 L232 108"))
    b.append(text(244, 98, "task in, events out", 13, MUTED, 400))

    b.append(group(0, 110, 464, 196, "Agent core"))
    b.append(box(12, 142, 140, 72, "Agent loop", "ask, run tools,\nrepeat", color="blue", tsize=14))
    b.append(box(162, 142, 140, 72, "Workflows", "6 patterns", tsize=14))
    b.append(box(312, 142, 140, 72, "Subagents", "scoped child\nagents", tsize=14))
    b.append(box(12, 222, 140, 72, "Sessions", "append-only\nJSONL", tsize=14))
    b.append(box(162, 222, 140, 72, "Compaction", "shorten, then\nsummarise", tsize=14))
    b.append(box(312, 222, 140, 72, "Router", "local model,\nthen remote", tsize=14))

    b.append(group(496, 110, 168, 196, "Providers"))
    for i, (t, s) in enumerate([("OpenRouter", "default"), ("Anthropic API", "native adapter"), ("Local model", "Ollama-compatible")]):
        b.append(box(506, 142 + i * 52, 148, 46, t, s, tsize=13.5))
    b.append(arrow("M464 190 L494 190"))
    b.append(arrow("M494 222 L464 222"))

    b.append(arrow("M232 306 L232 340"))
    b.append(text(244, 328, "every tool call", 13, MUTED, 400))
    b.append(group(0, 342, 464, 92, "Guardrails"))
    for i, parts in enumerate([("Permission", "rules"), ("Shell", "classifier"), ("Checkpoints,", "undo"), ("Optional", "sandbox"), ("Hooks", "(JSON)")]):
        x = 10 + i * 90
        b.append(rect(x, 374, 84, 48, fill=SURFACE2, rx=7))
        b.append(lines(x + 42, 394, parts, 12.5, FG, 500, step=16))

    b.append(arrow("M232 434 L232 468"))
    b.append(text(244, 456, "only if allowed", 13, MUTED, 400))
    b.append(group(0, 470, 464, 114, "Tools"))
    for r, names in enumerate([["read_file", "list_files", "grep", "repo_map"], ["write_file", "edit_file", "bash", "use_skill"]]):
        for i, n in enumerate(names):
            b.append(chip(12 + i * 111, 502 + r * 38, 107, n, size=13, mono=False))
    b.append(group(496, 470, 168, 114, "Outside"))
    b.append(box(506, 500, 148, 34, "MCP servers", None, tsize=13.5))
    b.append(box(506, 540, 148, 34, "Shell and files", None, tsize=13.5))
    b.append(arrow("M464 517 L494 517"))
    b.append(arrow("M464 557 L494 557"))
    save("architecture.svg", 672, 592, shifted(b))


def loop():
    b = []
    b.append(box(0, 82, 92, 60, "You", "give a task", tsize=14))
    b.append(box(122, 74, 160, 76, "Build request", "history + tool list,\nshortened", color="blue", tsize=14))
    b.append(box(312, 74, 162, 76, "Model replies", "streamed text and\ntool requests", tsize=14))
    b.append(f'<path d="M580 64 L654 112 L580 160 L506 112 Z" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>')
    b.append(lines(580, 108, ["Tool", "requested?"], 14, FG, 600))
    b.append(box(504, 0, 152, 40, "Final answer", None, tsize=14))
    b.append(box(504, 222, 152, 60, "Permission check", None, tsize=14))
    b.append(box(280, 214, 180, 76, "Run tools", "read-only ones\nin parallel", tsize=14))
    b.append(box(80, 214, 170, 76, "Append results", "one message,\ncall order", tsize=14))

    b.append(arrow("M92 112 L120 112"))
    b.append(arrow("M282 112 L310 112"))
    b.append(arrow("M474 112 L503 112"))
    b.append(arrow("M580 64 L580 43"))
    b.append(text(590, 57, "no", 13, FG, 600))
    b.append(arrow("M580 160 L580 219"))
    b.append(text(590, 194, "yes", 13, FG, 600))
    b.append(arrow("M504 252 L463 252"))
    b.append(arrow("M280 252 L253 252"))
    b.append(arrow("M180 214 L180 153", "blue"))
    b.append(text(192, 188, "next turn", 13, BLUE, 600))
    for n, x, y in [(1, 130, 74), (2, 320, 74), (3, 522, 84), (4, 512, 222), (5, 288, 214), (6, 88, 214)]:
        b.append(badge(x, y, n))
    b.append(lines(656, 308, ["denied: the error goes back", "to the model as a result"], 13, CORAL, 400, "end"))
    save("agent-loop.svg", 672, 336, shifted(b))


def stages():
    groups = [
        ("A working agent", [("1", "Loop and streaming", "Hand-written SSE\nparser, tool loop"),
                             ("2", "Tools and permissions", "Read, edit, bash,\nallow/ask/deny"),
                             ("3", "Providers and caching", "OpenRouter,\nAnthropic, reasoning")]),
        ("Safe and durable", [("4", "Sessions, compaction", "JSONL history,\nsummaries"),
                              ("5", "Modes and undo", "Permission levels,\ncheckpoints"),
                              ("6", "Explanations", "Plain-English\ntool narration")]),
        ("Orchestration", [("7", "Model routing", "Local model first,\nthen remote"),
                           ("8", "Workflows", "Six patterns,\na selector"),
                           ("9", "Subagents", "Spawn limits,\nscoped tools")]),
        ("Efficiency and reach", [("10", "Efficiency", "Parallel reads,\ntrimming, budget"),
                                  ("11", "Skills and extraction", "SKILL.md files,\nJSON schema")]),
    ]
    b = []
    for i, (title, cards) in enumerate(groups):
        y = i * 128
        b.append(label(0, y + 12, title))
        for j, (n, t, s) in enumerate(cards):
            x = j * 226
            b.append(rect(x, y + 22, 212, 88, rx=8))
            b.append(text(x + 14, y + 46, n, 13, BLUE, 700))
            b.append(text(x + (34 if len(n) == 1 else 38), y + 46, t, 13.5, FG, 600))
            b.append(lines(x + 14, y + 70, s.split("\n"), anchor="start"))
    b.append(group(0, 516, 664, 110, "Then, as extensions"))
    x, y = 12, 548
    for t in ["Full-screen TUI", "MCP client", "Hooks", "OS sandbox", "Git checkpoints", "Evals", "Repo map", "Attachments"]:
        w = 28 + len(t) * 7
        if x + w > 652:
            x, y = 12, y + 36
        b.append(chip(x, y, w, t, mono=False, h=28, size=13))
        x += w + 8
    save("stages.svg", 672, 634, shifted(b))


def permissions():
    b = [box(35, 0, 200, 50, "Tool call", "e.g. bash: git push", color="blue", tsize=14)]
    for y, n, t, s in [(82, "1", "Policy says deny?", "hard rules; beat even yolo"),
                       (180, "2", "Any rule matches?", "deny, then allow, then ask"),
                       (278, "3", "No rule: read-only tool?", "read, list, grep")]:
        b.append(rect(0, y, 270, 66, rx=8))
        b.append(badge(24, y + 33, n))
        b.append(text(46, y + 29, t, 14, FG, 600))
        b.append(text(46, y + 49, s, 13, MUTED, 400))
    for y, t, s, c in [(82, "Denied", "error returned to the model", CORAL), (180, "Runs", "no prompt", GREEN),
                       (278, "Asks you", "once, always, or deny", AMBER)]:
        b.append(rect(464, y, 200, 66, rx=8))
        b.append(text(480, y + 28, t, 15, c, 700))
        b.append(text(480, y + 50, s, 13, MUTED, 400))
    b.append(arrow("M135 50 L135 80"))
    b.append(arrow("M135 148 L135 178"))
    b.append(text(146, 168, "no deny", 12.5, MUTED, 500))
    b.append(arrow("M135 246 L135 276"))
    b.append(text(146, 266, "no rule", 12.5, MUTED, 500))
    b.append(arrow("M270 104 L462 104", "coral"))
    b.append(text(366, 97, "yes", 12.5, CORAL, 600, "middle"))
    b.append(arrow("M270 194 L360 194 L360 132 L462 132", "coral"))
    b.append(text(282, 188, "deny", 12.5, CORAL, 600))
    b.append(arrow("M270 213 L462 213", "green"))
    b.append(text(282, 208, "allow", 12.5, GREEN, 600))
    b.append(arrow("M270 232 L420 232 L420 311 L462 311", "amber"))
    b.append(text(282, 227, "ask", 12.5, AMBER, 600))
    for y, t, c, a in [(284, "yes: runs", GREEN, "green"), (314, "no: asks you", AMBER, "amber")]:
        b.append(arrow(f"M270 {y + 12} L294 {y + 12}", a))
        b.append(rect(297, y, 100, 24, fill=SURFACE2, rx=12))
        b.append(text(347, y + 16.5, t, 12.5, c, 600, "middle"))
    b.append(group(0, 368, 664, 112, "Levels change the default for step 3"))
    for i, (n, s) in enumerate([("manual", "asks before anything that is not read-only"),
                                ("auto-safe", "also allows commands rated safe"), ("yolo", "never asks")]):
        y = 414 + i * 24
        b.append(text(14, y, n, 13, FG, 700, mono=True))
        b.append(text(110, y, s, 13, MUTED, 400))
    save("permissions.svg", 672, 488, shifted(b))


# --------------------------------------------------------------------------- screen
def screen():
    W, H = 960, 600
    b = []
    b.append(rect(20, 20, 920, 560, fill="#0b0c0d", stroke=BORDER, rx=14, sw=1.5))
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
    b.append(rect(190, 158, 350, 84, fill="#15172b", stroke=BLUE, rx=8))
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
            b.append(rect(580, y - 13, 190, 19, fill="#231e36", stroke="none", rx=4, sw=0))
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
