#!/usr/bin/env python3
"""Builds card_dark.svg and card_light.svg. Edit INFO below to change the text."""
import json, os, sys, urllib.request
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

USER = "sharmaAshish-dev"
ART = "portrait"  # or "phone"
# Flutter and other templates generate these, so they say little about what was written by hand.
SKIP_LANGS = {"C++", "C", "CMake", "Makefile", "Ruby", "Swift", "Objective-C", "Shell"}

ROOT = Path(__file__).resolve().parent.parent

INFO = [
    ("title", "ashish@sharma"),
    ("Role", "Mobile Architect"),
    ("Stack", "Flutter, Dart, Kotlin, Java"),
    ("Also", "TypeScript, Node.js, C#"),
    ("Building", "PeerDrop, P2P encrypted file share"),
    ("Likes", "smooth motion, automation, writing"),
    ("Open.To", "new roles and collaborations"),
    ("gap", ""),
    ("title", "contact"),
    ("LinkedIn", "ashishsharma-sde"),
    ("Medium", "theflutterist.medium.com"),
    ("Web", "flutterist.in"),
    ("gap", ""),
    ("title", "github"),
]

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#c9d1d9", art="#8b949e", key="#ffa657", val="#a5d6ff", dim="#484f58"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#1f2328", art="#57606a", key="#953800", val="#0a3069", dim="#afb8c1"),
}

QUERY = """query($u:String!){user(login:$u){createdAt followers{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount nodes{stargazerCount languages(first:20){edges{size node{name}}}}}
contributionsCollection{contributionCalendar{totalContributions}}}}"""

def stats():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        u = json.load(res)["data"]["user"]
    repos = u["repositories"]
    days = (date.today() - date.fromisoformat(u["createdAt"][:10])).days
    sizes = {}
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in SKIP_LANGS:
                sizes[name] = sizes.get(name, 0) + edge["size"]
    total = sum(sizes.values()) or 1
    langs = [(n, v * 100 / total) for n, v in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]]
    return [
        ("Uptime", f"{days // 365} years, {days % 365} days"),
        ("Repos", str(repos["totalCount"])),
        ("Stars", str(sum(r["stargazerCount"] for r in repos["nodes"]))),
        ("Followers", str(u["followers"]["totalCount"])),
        ("Contribs", f"{u['contributionsCollection']['contributionCalendar']['totalContributions']} in the last year"),
    ], langs

def art_lines(art, theme):
    name = f"portrait_{theme}.txt" if art == "portrait" else "phone.txt"
    return (ROOT / "scripts/art" / name).read_text().splitlines()

def svg(theme, info, art, langs):
    c = THEMES[theme]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="660" viewBox="0 0 900 660" role="img" aria-label="Ashish Sharma, Mobile Architect" font-family="Consolas, Menlo, \'DejaVu Sans Mono\', monospace">',
        f'<rect x="0.5" y="0.5" width="899" height="659" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>',
    ]
    for i, line in enumerate(art_lines(art, theme)):
        if line.strip():
            out.append(f'<text x="24" y="{36 + i * 16}" font-size="13" fill="{c["art"]}" xml:space="preserve" textLength="{len(line) * 8}" lengthAdjust="spacingAndGlyphs">{escape(line)}</text>')
    y = 44
    for key, val in info:
        if key == "title":
            out.append(f'<text x="416" y="{y}" font-size="14" fill="{c["text"]}" font-weight="bold">{val} <tspan fill="{c["dim"]}">{"─" * (50 - len(val))}</tspan></text>')
        elif key != "gap":
            dots = "." * (11 - len(key))
            out.append(f'<text x="416" y="{y}" font-size="14" fill="{c["key"]}" xml:space="preserve">{key}<tspan fill="{c["dim"]}"> {dots} </tspan><tspan fill="{c["val"]}">{escape(val)}</tspan></text>')
        y += 22
    out.append(f'<text x="24" y="506" font-size="14" fill="{c["text"]}" font-weight="bold">most used languages <tspan fill="{c["dim"]}">{"─" * 76}</tspan></text>')
    for i, (name, pct) in enumerate(langs):
        y = 532 + i * 20
        out.append(f'<text x="24" y="{y}" font-size="14" fill="{c["key"]}">{escape(name)}</text>')
        out.append(f'<rect x="160" y="{y - 10}" width="620" height="10" rx="3" fill="{c["border"]}"/>')
        out.append(f'<rect x="160" y="{y - 10}" width="{620 * pct / 100:.1f}" height="10" rx="3" fill="{c["val"]}"/>')
        out.append(f'<text x="796" y="{y}" font-size="14" fill="{c["text"]}">{pct:.1f}%</text>')
    out.append(f'<text x="24" y="644" font-size="13" fill="{c["dim"]}">$ never spend 6 minutes doing by hand what you can spend 6 hours failing to automate</text>')
    return "\n".join(out + ["</svg>"]) + "\n"

if __name__ == "__main__":
    numbers, langs = stats()
    info = INFO + numbers
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    art = sys.argv[2] if len(sys.argv) > 2 else ART
    for theme in THEMES:
        (out_dir / f"card_{theme}.svg").write_text(svg(theme, info, art, langs))
