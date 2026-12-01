"""Build the static SVG artwork for the profile and project READMEs.

One source of truth for spacing, type and colour, so the profile banner and
every project banner read as one visual system. Re-run after editing:

    python scripts/build_art.py

Outputs:
    assets/banner-light.svg, assets/banner-dark.svg   profile hero
    assets/projects/<slug>.svg                        project art (theme-neutral)

SVGs use system fonts only (GitHub serves README images without web fonts)
and SMIL animation only (no scripts), which GitHub renders inside <img>.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


# --------------------------------------------------------------------------- profile banner

BANNER_THEMES = {
    "light": {"bg": "#f6f8fa", "dot": "#d8dee4", "text": "#1f2328", "muted": "#59636e",
              "node": "#ffffff", "edge": "#afb8c1", "a1": "#0f766e", "a2": "#c2410c"},
    "dark": {"bg": "#0d1117", "dot": "#21262d", "text": "#e6edf3", "muted": "#9198a1",
             "node": "#161b22", "edge": "#3d444d", "a1": "#2dd4bf", "a2": "#fb923c"},
}

PIPELINE = [("data", "Spark · SQL"), ("model", "ML · LightGBM"), ("retrieve", "RAG · BM25"),
            ("agent", "tools · MCP"), ("eval", "test cases")]


def banner(t: dict) -> str:
    w, h = 1280, 320
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Chetanya Jain, AI Engineer: agentic AI, RAG and machine learning systems">',
        "<title>Chetanya Jain, AI Engineer</title>",
        '<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1.2" fill="{t["dot"]}"/></pattern></defs>',
        f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg"]}"/>',
        f'<rect x="640" width="{w - 640}" height="{h}" fill="url(#dots)"/>',
        f'<text x="64" y="88" font-family="{MONO}" font-size="16" fill="{t["muted"]}">~/chetanyaajain</text>',
        f'<text x="62" y="152" font-family="{SANS}" font-size="60" font-weight="700" fill="{t["text"]}">Chetanya Jain</text>',
        f'<text x="64" y="198" font-family="{SANS}" font-size="22" fill="{t["text"]}">AI Engineer building '
        f'<tspan fill="{t["a1"]}" font-weight="600">agentic systems</tspan>, '
        f'<tspan fill="{t["a2"]}" font-weight="600">RAG</tspan> and ML pipelines</text>',
        f'<text x="64" y="240" font-family="{SANS}" font-size="17" fill="{t["muted"]}">'
        "B.Tech CSE (AI &amp; Data Science) · MIT World Peace University, Pune</text>",
    ]
    # Pipeline motif: five stages joined by animated flow lines.
    x0, y, step, nw, nh = 752, 150, 104, 86, 64
    # A pulse travelling along the pipeline, drawn first so the filled
    # nodes hide it and it only shows on the links between stages.
    out.append(
        f'<circle r="4" fill="{t["a1"]}"><animateMotion dur="4s" repeatCount="indefinite" '
        f'path="M{x0 + nw},{y + nh / 2} H{x0 + 4 * step}"/></circle>'
    )
    for i, (name, sub) in enumerate(PIPELINE):
        x = x0 + i * step
        accent = t["a1"] if i % 2 == 0 else t["a2"]
        if i:
            out.append(
                f'<line x1="{x - step + nw}" y1="{y + nh / 2}" x2="{x}" y2="{y + nh / 2}" stroke="{t["edge"]}" '
                f'stroke-width="2" stroke-dasharray="4 5"><animate attributeName="stroke-dashoffset" '
                f'from="18" to="0" dur="1.2s" repeatCount="indefinite"/></line>'
            )
        out.append(
            f'<rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="10" fill="{t["node"]}" stroke="{accent}" stroke-width="1.5"/>'
            f'<text x="{x + nw / 2}" y="{y + 28}" text-anchor="middle" font-family="{MONO}" font-size="15" '
            f'font-weight="600" fill="{t["text"]}">{name}</text>'
            f'<text x="{x + nw / 2}" y="{y + 48}" text-anchor="middle" font-family="{SANS}" font-size="10" '
            f'fill="{t["muted"]}">{escape(sub)}</text>'
        )
    out.append(
        f'<text x="{x0}" y="{y + nh + 44}" font-family="{MONO}" font-size="13" fill="{t["muted"]}">'
        "data → model → retrieval → agent → evaluation</text>"
    )
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------- project art

def project_frame(p: dict, motif: str) -> str:
    w, h = 1280, 360
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{escape(p["name"])}: {escape(p["tagline"])}">'
        f'<title>{escape(p["name"])}</title>'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg2"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="18" fill="url(#g)"/>'
        f'<text x="72" y="96" font-family="{MONO}" font-size="20" letter-spacing="3" fill="{p["accent"]}">{escape(p["kicker"])}</text>'
        f'<text x="68" y="182" font-family="{SANS}" font-size="76" font-weight="700" fill="#ffffff">{escape(p["name"])}</text>'
        f'<text x="72" y="236" font-family="{SANS}" font-size="27" fill="#ffffff" fill-opacity="0.82">{escape(p["tagline"])}</text>'
        f'<text x="72" y="300" font-family="{MONO}" font-size="17" fill="#ffffff" fill-opacity="0.55">{escape(p["stack"])}</text>'
        f"{motif}</svg>"
    )


def motif_carbonverify(a: str) -> str:
    # Soil horizons on the right, with a hash-chained ledger running across them.
    parts = []
    for i, op in enumerate((0.35, 0.25, 0.16)):
        parts.append(f'<rect x="820" y="{70 + i * 76}" width="400" height="70" rx="8" fill="{a}" fill-opacity="{op}"/>')
    for i in range(4):
        x = 850 + i * 92
        parts.append(f'<rect x="{x}" y="138" width="64" height="40" rx="6" fill="#06170f" stroke="{a}" stroke-width="2"/>'
                     f'<text x="{x + 32}" y="164" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{a}">#{i:02d}</text>')
        if i:
            parts.append(f'<line x1="{x - 28}" y1="158" x2="{x}" y2="158" stroke="{a}" stroke-width="2"/>')
    parts.append(f'<text x="1020" y="300" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#ffffff" fill-opacity="0.6">'
                 "SHA-256 hash-chained audit ledger</text>")
    return "".join(parts)


def motif_unbox(a: str) -> str:
    lines = [("[UNDERSTANDING]", 1.0), ("what was asked, and why", 0.5), ("[ARCHITECTURE]", 1.0),
             ("layers, data flow, approach", 0.5), ("[VALIDATION]", 1.0), ("54 / 54 tests pass", 0.5)]
    parts = ['<rect x="830" y="56" width="380" height="248" rx="12" fill="#000000" fill-opacity="0.45"/>',
             f'<circle cx="856" cy="80" r="6" fill="{a}"/><circle cx="876" cy="80" r="6" fill="#ffffff" fill-opacity="0.3"/>'
             '<circle cx="896" cy="80" r="6" fill="#ffffff" fill-opacity="0.3"/>']
    for i, (text, op) in enumerate(lines):
        fill = a if op == 1.0 else "#ffffff"
        parts.append(f'<text x="858" y="{124 + i * 30}" font-family="{MONO}" font-size="16" fill="{fill}" '
                     f'fill-opacity="{op if op < 1 else 1}" font-weight="{600 if op == 1.0 else 400}">{escape(text)}</text>')
    return "".join(parts)


def motif_similarity(a: str) -> str:
    return (
        f'<circle cx="960" cy="168" r="104" fill="{a}" fill-opacity="0.22" stroke="{a}" stroke-width="2"/>'
        f'<circle cx="1090" cy="168" r="104" fill="#ffffff" fill-opacity="0.08" stroke="#ffffff" stroke-opacity="0.5" stroke-width="2"/>'
        f'<text x="1025" y="160" text-anchor="middle" font-family="{SANS}" font-size="30" font-weight="700" fill="#ffffff">A ∩ B</text>'
        f'<text x="1025" y="186" text-anchor="middle" font-family="{SANS}" font-size="13" fill="#ffffff" fill-opacity="0.7">matched segments</text>'
        f'<text x="1025" y="316" text-anchor="middle" font-family="{MONO}" font-size="15" fill="#ffffff" fill-opacity="0.6">'
        "0.45 · TF-IDF  +  0.55 · semantic</text>"
    )


def motif_carbonlens(a: str) -> str:
    parts = []
    for i in range(6):
        parts.append(f'<rect x="850" y="{70 + i * 34}" width="{330 - (i % 3) * 50}" height="12" rx="6" fill="#ffffff" fill-opacity="0.16"/>')
    parts.append(f'<circle cx="1010" cy="150" r="78" fill="none" stroke="{a}" stroke-width="10"/>'
                 f'<line x1="1066" y1="206" x2="1130" y2="270" stroke="{a}" stroke-width="14" stroke-linecap="round"/>')
    chips = [("supported", "#4ade80"), ("unverified", "#facc15"), ("contradicted", "#f87171")]
    for i, (label, color) in enumerate(chips):
        x = 850 + i * 128
        parts.append(f'<rect x="{x}" y="292" width="116" height="30" rx="15" fill="{color}" fill-opacity="0.18" stroke="{color}"/>'
                     f'<text x="{x + 58}" y="312" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{color}">{label}</text>')
    return "".join(parts)


def motif_iteanary(a: str) -> str:
    pins = [(860, 250, "Day 1"), (990, 120, "Day 2"), (1120, 220, "Day 3")]
    path = "M860,250 C920,120 940,110 990,120 S1080,260 1120,220"
    parts = [f'<path d="{path}" fill="none" stroke="#ffffff" stroke-opacity="0.55" stroke-width="3" stroke-dasharray="2 10" '
             'stroke-linecap="round"><animate attributeName="stroke-dashoffset" from="24" to="0" dur="1.5s" repeatCount="indefinite"/></path>']
    for x, y, label in pins:
        parts.append(f'<circle cx="{x}" cy="{y}" r="14" fill="{a}"/><circle cx="{x}" cy="{y}" r="5" fill="#ffffff"/>'
                     f'<text x="{x}" y="{y + 40}" text-anchor="middle" font-family="{MONO}" font-size="15" fill="#ffffff" fill-opacity="0.8">{label}</text>')
    return "".join(parts)


def motif_krushimitra(a: str) -> str:
    leaf = "M1000,290 C900,250 880,130 1010,60 C1130,140 1110,260 1000,290 Z"
    return (
        f'<path d="{leaf}" fill="{a}" fill-opacity="0.25" stroke="{a}" stroke-width="3"/>'
        f'<path d="M1000,290 C1005,220 1008,140 1010,60" stroke="{a}" stroke-width="3" fill="none"/>'
        f'<circle cx="1045" cy="170" r="16" fill="#facc15" fill-opacity="0.85"/>'
        f'<rect x="1072" y="150" width="140" height="40" rx="8" fill="#000" fill-opacity="0.4" stroke="#facc15"/>'
        f'<text x="1142" y="176" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#facc15">disease?</text>'
    )


PROJECTS = [
    {"slug": "carbonverify", "name": "CarbonVerify", "kicker": "SOIL-CARBON MRV",
     "tagline": "Verify soil-carbon credits before they are issued",
     "stack": "Spark · PLSR + LightGBM · FastAPI · SHA-256 ledger",
     "bg1": "#062016", "bg2": "#0f3b27", "accent": "#4ade80", "motif": motif_carbonverify},
    {"slug": "unbox", "name": "Unbox", "kicker": "CLAUDE CODE PLUGIN",
     "tagline": "Don't just get the code. Understand how it was built.",
     "stack": "Node.js · hooks · output styles · CI on 3 OSes",
     "bg1": "#1a1206", "bg2": "#3a2606", "accent": "#f59e0b", "motif": motif_unbox},
    {"slug": "similarityiq", "name": "SimilarityIQ", "kicker": "ASSIGNMENT SIMILARITY",
     "tagline": "Lexical + semantic plagiarism review for teachers",
     "stack": "Next.js 14 · FastAPI · Sentence-BERT · scikit-learn",
     "bg1": "#0f0d2e", "bg2": "#27236b", "accent": "#a5b4fc", "motif": motif_similarity},
    {"slug": "carbonlens", "name": "Carbon Lens AI", "kicker": "ESG CLAIM AUDITOR",
     "tagline": "Claim-by-claim credibility for climate reports",
     "stack": "FastAPI · NLP pipeline · evidence scoring · Next.js",
     "bg1": "#1f0d04", "bg2": "#4a1d07", "accent": "#fb923c", "motif": motif_carbonlens},
    {"slug": "iteanary", "name": "Iteanary.ai", "kicker": "AI TRAVEL PLANNER",
     "tagline": "Structured itineraries you can edit by chatting",
     "stack": "React · Express · MongoDB · OpenAI JSON output",
     "bg1": "#04202d", "bg2": "#0b4057", "accent": "#fb7185", "motif": motif_iteanary},
    {"slug": "krushimitra", "name": "KrushiMitra", "kicker": "SMART INDIA HACKATHON · TOP 10",
     "tagline": "AI crop-disease detection for farmers",
     "stack": "Led a 6-member team · national finalist",
     "bg1": "#0d1a04", "bg2": "#233d0a", "accent": "#a3e635", "motif": motif_krushimitra},
]


def main() -> None:
    (ROOT / "assets" / "projects").mkdir(parents=True, exist_ok=True)
    for name, theme in BANNER_THEMES.items():
        (ROOT / "assets" / f"banner-{name}.svg").write_text(banner(theme), encoding="utf-8")
    for p in PROJECTS:
        svg = project_frame(p, p["motif"](p["accent"]))
        (ROOT / "assets" / "projects" / f"{p['slug']}.svg").write_text(svg, encoding="utf-8")
    print("wrote banner-light/dark +", ", ".join(p["slug"] for p in PROJECTS))


if __name__ == "__main__":
    main()
