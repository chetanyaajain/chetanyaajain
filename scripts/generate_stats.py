"""Render GitHub profile stat cards as static SVGs (light + dark).

Why self-hosted: the public github-readme-stats / trophy / activity-graph
instances were returning 503/402 on 2026-12-01, which shows up as broken
images on a profile. This script uses only the GitHub GraphQL API and the
Python standard library, so the daily workflow needs no dependencies.

Usage:
    GITHUB_TOKEN=... python scripts/generate_stats.py chetanyaajain
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "generated"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions }
    }
  }
}
"""

THEMES = {
    "light": {"bg": "#ffffff", "border": "#d0d7de", "text": "#1f2328", "muted": "#59636e",
              "accent": "#0891b2", "track": "#eaeef2"},
    "dark": {"bg": "#0d1117", "border": "#30363d", "text": "#e6edf3", "muted": "#9198a1",
             "accent": "#22d3ee", "track": "#21262d"},
}
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
W, H = 495, 200


def fetch(login: str, token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats-script"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def summarize(user: dict) -> dict:
    repos = user["repositories"]["nodes"]
    lang_bytes: dict[str, list] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = lang_bytes.setdefault(name, [0, edge["node"]["color"] or "#8b949e"])
            entry[0] += edge["size"]
    total = sum(v[0] for v in lang_bytes.values()) or 1
    langs = sorted(
        ((name, size / total * 100, color) for name, (size, color) in lang_bytes.items()),
        key=lambda item: item[1],
        reverse=True,
    )
    cc = user["contributionsCollection"]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": user["pullRequests"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "followers": user["followers"]["totalCount"],
        "since": user["createdAt"][:4],
        "languages": langs,
    }


def frame(t: dict, title: str, inner: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{escape(title)}">'
        f'<title>{escape(title)}</title>'
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f'<text x="24" y="36" font-family="{FONT}" font-size="15" font-weight="600" fill="{t["text"]}">{escape(title)}</text>'
        f'<rect x="24" y="46" width="28" height="3" rx="1.5" fill="{t["accent"]}"/>'
        f"{inner}</svg>"
    )


def stats_svg(s: dict, t: dict, stamp: str) -> str:
    # Core tiles are always shown. Social counters appear only once they are
    # non-zero, so the card never pads itself with invented numbers.
    tiles = [
        ("Contributions", f"{s['contributions']:,}", "past 12 months"),
        ("Commits", f"{s['commits']:,}", "past 12 months"),
        ("Public repos", f"{s['repos']:,}", "owned, non-fork"),
    ]
    for key, label, note in (("stars", "Stars earned", "across repos"),
                             ("prs", "Pull requests", "all time"),
                             ("followers", "Followers", "on GitHub")):
        if s[key] > 0:
            tiles.append((label, f"{s[key]:,}", note))
    tiles.append(("Languages", str(len(s["languages"])), "in public code"))
    tiles.append(("On GitHub", s["since"], "member since"))
    tiles = tiles[:6]
    parts = []
    for i, (label, value, note) in enumerate(tiles):
        col, row = i % 3, i // 3
        x, y = 24 + col * 152, 84 + row * 62
        parts.append(
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="22" font-weight="700" fill="{t["text"]}">{value}</text>'
            f'<text x="{x}" y="{y + 18}" font-family="{FONT}" font-size="12" fill="{t["text"]}">{escape(label)}</text>'
            f'<text x="{x}" y="{y + 32}" font-family="{FONT}" font-size="10" fill="{t["muted"]}">{escape(note)}</text>'
        )
    parts.append(
        f'<text x="{W - 24}" y="{H - 10}" text-anchor="end" font-family="{FONT}" font-size="9" fill="{t["muted"]}">'
        f"GitHub API · updated {stamp}</text>"
    )
    return frame(t, "GitHub activity", "".join(parts))


def languages_svg(s: dict, t: dict, stamp: str) -> str:
    top = s["languages"][:6]
    other = 100 - sum(p for _, p, _ in top)
    if other >= 0.5:
        top = top + [("Other", other, t["muted"])]
    bar_x, bar_w, bar_y = 24, W - 48, 66
    parts = [f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5" fill="{t["track"]}"/>',
             f'<clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5"/></clipPath>',
             '<g clip-path="url(#bar)">']
    cursor = bar_x
    for _, pct, color in top:
        width = bar_w * pct / 100
        parts.append(f'<rect x="{cursor:.2f}" y="{bar_y}" width="{width:.2f}" height="10" fill="{color}"/>')
        cursor += width
    parts.append("</g>")
    for i, (name, pct, color) in enumerate(top):
        col, row = i % 2, i // 2
        x, y = 24 + col * 226, 104 + row * 22
        parts.append(
            f'<circle cx="{x + 5}" cy="{y - 4}" r="5" fill="{color}"/>'
            f'<text x="{x + 16}" y="{y}" font-family="{FONT}" font-size="12" fill="{t["text"]}">{escape(name)}</text>'
            f'<text x="{x + 200}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>'
        )
    parts.append(
        f'<text x="{W - 24}" y="{H - 10}" text-anchor="end" font-family="{FONT}" font-size="9" fill="{t["muted"]}">'
        f"bytes of code in public repos · updated {stamp}</text>"
    )
    return frame(t, "Languages by code volume", "".join(parts))


def main() -> None:
    login = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not login or not token:
        raise SystemExit("usage: GITHUB_TOKEN=... python scripts/generate_stats.py <login>")
    summary = summarize(fetch(login, token))
    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (OUT_DIR / f"stats-{name}.svg").write_text(stats_svg(summary, theme, stamp), encoding="utf-8")
        (OUT_DIR / f"languages-{name}.svg").write_text(languages_svg(summary, theme, stamp), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "languages"}))
    print("languages:", [(n, round(p, 1)) for n, p, _ in summary["languages"][:8]])


if __name__ == "__main__":
    main()
