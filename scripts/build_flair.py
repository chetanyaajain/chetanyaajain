"""Animated artwork for the profile README: dark, sharp, terminal/HUD style.

Builds:
    assets/hero.svg                 HUD hero: grid, scan line, glitch name, hexagon agent graph
    assets/whoami.svg               terminal card that types itself out
    assets/headers/<slug>.svg       section headers styled as shell commands (> about_me)
    assets/footer.svg               "session ended" bar with scanning line + cursor

Palette: near-black, electric cyan, terminal green, amber, steel blue.
Hero, terminal and footer carry their own dark background; headers use
mid-tone colours that read on GitHub's light and dark themes.
Only SVG + CSS/SMIL animation (no scripts), which GitHub renders in <img>.

    python scripts/build_flair.py
"""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

INK = "#05070d"
PANEL = "#0b1120"
CYAN, GREEN, AMBER, STEEL, WHITE = "#22d3ee", "#3ef07a", "#fbbf24", "#7aa2f7", "#e6edf3"
MUTED = "#8b949e"


def hexagon(cx: float, cy: float, r: float) -> str:
    return " ".join(
        f"{cx + r * math.cos(math.radians(60 * i - 30)):.1f},{cy + r * math.sin(math.radians(60 * i - 30)):.1f}"
        for i in range(6)
    )


def corners(w: int, h: int, m: int, size: int, colour: str) -> str:
    """HUD corner brackets."""
    s = size
    paths = [f"M{m},{m + s} V{m} H{m + s}", f"M{w - m - s},{m} H{w - m} V{m + s}",
             f"M{m},{h - m - s} V{h - m} H{m + s}", f"M{w - m - s},{h - m} H{w - m} V{h - m - s}"]
    return "".join(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.5"/>' for d in paths)


# --------------------------------------------------------------------------- hero

def hero() -> str:
    w, h = 1280, 420
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'aria-label="Chetanya Jain, AI Engineer: agentic AI, RAG and ML pipelines. Open to AI engineering roles.">',
        "<title>Chetanya Jain</title>",
        "<defs>",
        '<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" fill="none" stroke="{CYAN}" stroke-opacity="0.07"/></pattern>',
        f'<radialGradient id="vig" cx="0.3" cy="0.4" r="0.9"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.10"/>'
        f'<stop offset="1" stop-color="{INK}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0.22"/></linearGradient>',
        '<filter id="glow"><feGaussianBlur stdDeviation="2.5" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="6"/></clipPath>',
        "</defs>",
        '<g clip-path="url(#card)">',
        f'<rect width="{w}" height="{h}" fill="{INK}"/>',
        f'<rect width="{w}" height="{h}" fill="url(#grid)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#vig)"/>',
        f'<rect x="0" y="-60" width="{w}" height="60" fill="url(#scan)">'
        f'<animate attributeName="y" values="-60;{h}" dur="4.5s" repeatCount="indefinite"/></rect>',
        corners(w, h, 16, 26, CYAN),
        f'<text x="64" y="58" font-family="{MONO}" font-size="14" fill="{GREEN}" letter-spacing="2">&gt; SYS.PROFILE // chetanyaajain</text>',
    ]

    out.append(
        f'<rect x="64" y="80" width="300" height="30" fill="{GREEN}" fill-opacity="0.08" stroke="{GREEN}" stroke-opacity="0.7"/>'
        f'<rect x="76" y="90" width="10" height="10" fill="{GREEN}"><animate attributeName="opacity" values="1;0;1" dur="1.2s" '
        'calcMode="discrete" repeatCount="indefinite"/></rect>'
        f'<text x="96" y="100" font-family="{MONO}" font-size="14" fill="{GREEN}">[ONLINE] open to AI eng roles</text>'
    )

    # Name with a brief cyan/amber glitch offset every few seconds.
    name = f'font-family="{SANS}" font-size="86" font-weight="800" letter-spacing="-1"'
    out.append(
        f'<text x="61" y="200" {name} fill="{CYAN}" fill-opacity="0.75">Chetanya Jain'
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 0;-4 0;3 1;0 0" '
        'keyTimes="0;0.92;0.94;0.96;1" dur="5s" repeatCount="indefinite"/></text>'
        f'<text x="63" y="200" {name} fill="{AMBER}" fill-opacity="0.55">Chetanya Jain'
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 0;4 -1;-3 0;0 0" '
        'keyTimes="0;0.92;0.94;0.96;1" dur="5s" repeatCount="indefinite"/></text>'
        f'<text x="62" y="200" {name} fill="{WHITE}">Chetanya Jain</text>'
    )
    out.append(
        f'<text x="64" y="246" font-family="{MONO}" font-size="22" font-weight="600" fill="{CYAN}" letter-spacing="1">'
        f'AI ENGINEER <tspan fill="{MUTED}">//</tspan> AGENTIC AI <tspan fill="{MUTED}">·</tspan> RAG '
        f'<tspan fill="{MUTED}">·</tspan> ML PIPELINES</text>'
    )
    out.append(
        f'<text x="64" y="284" font-family="{SANS}" font-size="16.5" fill="{MUTED}">'
        "B.Tech AI &amp; Data Science @ MIT-WPU  ·  AI Engineer Intern @ Swastham.ai  ·  Pune, India</text>"
    )
    chips = [("multi-agent", CYAN), ("MCP", GREEN), ("hybrid-RAG", AMBER), ("LLM-evals", STEEL), ("spark+ML", CYAN)]
    x = 64
    for label, colour in chips:
        cw = 24 + len(label) * 9.0
        out.append(
            f'<rect x="{x}" y="316" width="{cw:.0f}" height="30" fill="{colour}" fill-opacity="0.08" stroke="{colour}" stroke-opacity="0.8"/>'
            f'<text x="{x + cw / 2:.0f}" y="336" text-anchor="middle" font-family="{MONO}" font-size="13.5" fill="{colour}">{label}</text>'
        )
        x += cw + 10

    hub = (1010, 212)
    nodes = [("LLM", 1010, 76, CYAN), ("RAG", 1150, 150, AMBER), ("tools", 1135, 310, GREEN),
             ("evals", 885, 310, STEEL), ("data", 870, 150, CYAN)]
    for i, (label, nx, ny, colour) in enumerate(nodes):
        out.append(f'<line x1="{hub[0]}" y1="{hub[1]}" x2="{nx}" y2="{ny}" stroke="{colour}" stroke-opacity="0.45" '
                   'stroke-width="1.5" stroke-dasharray="3 5"/>')
        out.append(
            f'<rect x="-3.5" y="-3.5" width="7" height="7" fill="{colour}" filter="url(#glow)"><animateMotion dur="2.2s" begin="{i * 0.4:.1f}s" '
            f'repeatCount="indefinite" path="M{hub[0]},{hub[1]} L{nx},{ny} L{hub[0]},{hub[1]}"/></rect>'
        )
    for i, (label, nx, ny, colour) in enumerate(nodes):
        out.append(
            f'<polygon points="{hexagon(nx, ny, 36)}" fill="{PANEL}" stroke="{colour}" stroke-width="2">'
            f'<animate attributeName="stroke-opacity" values="1;0.35;1" dur="2.6s" begin="{i * 0.5:.1f}s" repeatCount="indefinite"/></polygon>'
            f'<text x="{nx}" y="{ny + 5}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{WHITE}">{label}</text>'
        )
    out.append(
        f'<circle cx="{hub[0]}" cy="{hub[1]}" r="64" fill="none" stroke="{CYAN}" stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="6 8">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {hub[0]} {hub[1]}" to="360 {hub[0]} {hub[1]}" dur="14s" repeatCount="indefinite"/></circle>'
        f'<polygon points="{hexagon(hub[0], hub[1], 50)}" fill="{PANEL}" stroke="{CYAN}" stroke-width="2.5" filter="url(#glow)"/>'
        f'<text x="{hub[0]}" y="{hub[1] + 6}" text-anchor="middle" font-family="{MONO}" font-size="17" font-weight="700" fill="{WHITE}">agent</text>'
    )
    out += ["</g>", "</svg>"]
    return "".join(out)


# --------------------------------------------------------------------------- terminal card

WHOAMI = [
    ("$ ", "whoami", None),
    ("", "chetanya: AI engineer who likes systems you can check", WHITE),
    ("$ ", "cat focus.txt", None),
    ("→ ", "agentic AI    multi-agent workflows, MCP servers, eval-gated LLM steps", CYAN),
    ("→ ", "RAG           hybrid keyword + semantic retrieval, grounded answers", GREEN),
    ("→ ", "ML            Spark → model → FastAPI, with honest validation", AMBER),
    ("→ ", "shipping      React / Next.js, Docker, CI on every repo", STEEL),
    ("$ ", "echo $NOW", None),
    ("", "AI Engineer Intern @ Swastham.ai · final-year B.Tech (AI & DS) @ MIT-WPU", GREEN),
]


def whoami() -> str:
    w, line_h, top = 1280, 34, 92
    h = top + len(WHOAMI) * line_h + 40
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        'aria-label="whoami: AI engineer focused on agentic AI, RAG, ML pipelines and shipping full-stack products">',
        "<title>whoami</title>",
        "<style>"
        # Base state is visible; the hidden keyframe applies only during each
        # line's delay (fill-mode: backwards), so a renderer that does not
        # animate still shows the full card instead of an empty terminal.
        ".l{animation:type .3s ease-out backwards}"
        "@keyframes type{from{opacity:0;transform:translateX(-8px)}}"
        ".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
        "</style>",
        f'<defs><linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/>'
        f'<stop offset="1" stop-color="{GREEN}"/></linearGradient></defs>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{INK}" stroke="#1f2937"/>',
        f'<rect width="{w}" height="3" fill="url(#bar)"/>',
        '<rect x="24" y="32" width="12" height="12" fill="#ff5f57"/><rect x="44" y="32" width="12" height="12" fill="#febc2e"/>'
        '<rect x="64" y="32" width="12" height="12" fill="#28c840"/>',
        f'<text x="{w / 2}" y="43" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#6e7681">chetanya@github: ~ (bash)</text>',
    ]
    delay = 0.2
    for i, (prefix, text, colour) in enumerate(WHOAMI):
        y = top + i * line_h
        if colour is None:
            body = (f'<tspan fill="{GREEN}">{escape(prefix)}</tspan>'
                    f'<tspan fill="#ffffff" font-weight="600">{escape(text)}</tspan>')
            step = 0.4
        else:
            label, _, rest = text.partition("  ")
            if prefix == "→ ":
                body = (f'<tspan fill="{colour}">{escape(prefix)}{escape(label)}</tspan>'
                        f'<tspan fill="#c9d1d9" xml:space="preserve">  {escape(rest)}</tspan>')
            else:
                body = f'<tspan fill="{colour}">{escape(text)}</tspan>'
            step = 0.22
        out.append(
            f'<text class="l" style="animation-delay:{delay:.2f}s" x="40" y="{y}" font-family="{MONO}" '
            f'font-size="19" xml:space="preserve">{body}</text>'
        )
        delay += step
    y_cursor = top + len(WHOAMI) * line_h
    out.append(
        f'<g class="l" style="animation-delay:{delay:.2f}s"><text x="40" y="{y_cursor}" font-family="{MONO}" font-size="19" fill="{GREEN}">$</text>'
        f'<rect class="cur" x="62" y="{y_cursor - 17}" width="11" height="21" fill="{GREEN}"/></g>'
    )
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------- section headers

HEADERS = [
    ("about", "01", "about_me"),
    ("stack", "02", "tech_stack"),
    ("work", "03", "featured_work"),
    ("recognition", "04", "recognition"),
    ("activity", "05", "github_activity"),
    ("connect", "06", "connect"),
]


def header(num: str, cmd: str) -> str:
    w, h = 1280, 84
    text_w = 50 + len(cmd) * 24.1  # monospace advance at 40px is ~24px
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(cmd.replace("_", " "))}">'
        f"<title>{escape(cmd)}</title>"
        '<defs><linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#0891b2"/>'
        '<stop offset="1" stop-color="#16a34a"/></linearGradient></defs>'
        f'<text x="2" y="20" font-family="{MONO}" font-size="14" font-weight="600" fill="#0891b2" letter-spacing="3">// {num}</text>'
        f'<text x="0" y="62" font-family="{MONO}" font-size="40" font-weight="800">'
        f'<tspan fill="#16a34a">&gt; </tspan><tspan fill="#0891b2">{escape(cmd)}</tspan></text>'
        f'<rect x="{text_w:.0f}" y="34" width="20" height="32" fill="#16a34a">'
        '<animate attributeName="opacity" values="1;0;1" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/></rect>'
        f'<rect x="2" y="76" width="{w - 4}" height="1.5" fill="#0891b2" fill-opacity="0.35"/>'
        '<rect x="2" y="75" width="90" height="3.5" fill="url(#t)">'
        f'<animate attributeName="x" values="2;{w - 92};2" dur="7s" repeatCount="indefinite"/></rect>'
        "</svg>"
    )


# --------------------------------------------------------------------------- footer

def footer() -> str:
    w, h = 1280, 110
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Thanks for visiting">'
        "<title>Thanks for visiting</title>"
        f'<defs><linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{CYAN}"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="6"/></clipPath></defs>'
        '<g clip-path="url(#c)">'
        f'<rect width="{w}" height="{h}" fill="{INK}"/>'
        '<rect x="0" y="0" width="320" height="3" fill="url(#bar)">'
        f'<animate attributeName="x" values="-320;{w}" dur="3s" repeatCount="indefinite"/></rect>'
        + corners(w, h, 10, 16, CYAN)
        + f'<text x="{w / 2}" y="52" text-anchor="middle" font-family="{MONO}" font-size="20" fill="{WHITE}">'
        f'<tspan fill="{GREEN}">&gt;</tspan> session ended <tspan fill="{MUTED}">//</tspan> thanks for visiting</text>'
        f'<text x="{w / 2}" y="82" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">'
        "building in public · github.com/chetanyaajain</text>"
        "</g></svg>"
    )


def main() -> None:
    (ROOT / "assets" / "headers").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "hero.svg").write_text(hero(), encoding="utf-8")
    (ROOT / "assets" / "whoami.svg").write_text(whoami(), encoding="utf-8")
    (ROOT / "assets" / "footer.svg").write_text(footer(), encoding="utf-8")
    for slug, num, cmd in HEADERS:
        (ROOT / "assets" / "headers" / f"{slug}.svg").write_text(header(num, cmd), encoding="utf-8")
    print("wrote hero, whoami, footer +", len(HEADERS), "section headers")


if __name__ == "__main__":
    main()
