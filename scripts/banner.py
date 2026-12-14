#!/usr/bin/env python3
"""Draw the animated light and dark banners. Run: python scripts/banner.py "Your Name" """
import sys
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

LINES = [
    "building full-stack apps with React, Node, Python, .NET",
    "wiring LLMs into real products",
    "open to freelance work",
]

THEMES = {
    "dark": dict(bg="#0D1117", edge="#30363D", text="#F0F6FC", muted="#8B949E",
                 a="#818CF8", b="#22D3EE", c="#C084FC", glow="0.28"),
    "light": dict(bg="#FFFFFF", edge="#D0D7DE", text="#1F2328", muted="#59636E",
                  a="#4F46E5", b="#0891B2", c="#9333EA", glow="0.16"),
}

CHAR = 13.2  # fixed advance for 22px monospace; textLength keeps it exact
SLOT = 4     # seconds per typed line


def banner(name: str, t: dict) -> str:
    total = SLOT * len(LINES)
    share = 100 / len(LINES)
    frames, clips, rows = [], [], []
    for i, line in enumerate(LINES):
        width = round(len(line) * CHAR, 1)
        start = i * share
        # each line types in, holds, then disappears; offsets keep them in turn
        frames.append(
            f"@keyframes type{i}{{0%,{start:.2f}%{{width:0}}"
            f"{start + share * .5:.2f}%,{start + share * .92:.2f}%{{width:{width}px}}"
            f"{start + share * .98:.2f}%,100%{{width:0}}}}"
            f"#clip{i} rect{{animation:type{i} {total}s steps({len(line)}) infinite}}"
        )
        # the first line stays visible when animation is off
        static = width if i == 0 else 0
        clips.append(f'<clipPath id="clip{i}"><rect x="90" y="220" height="36" width="{static}"/></clipPath>')
        rows.append(
            f'<text x="90" y="245" class="mono" font-size="22" fill="{t["b"]}" '
            f'textLength="{width}" lengthAdjust="spacingAndGlyphs" '
            f'clip-path="url(#clip{i})">{escape(line)}</text>'
        )
    name_size = min(60, int(1000 / max(len(name), 1) / 0.62))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340" role="img" aria-label="{escape(name)}, Full-Stack Engineer and AI Engineer">
<style>
.sans{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(-60px,30px)}}}}
@keyframes blink{{50%{{opacity:0}}}}
.orb{{animation:drift 12s ease-in-out infinite}}
.orb2{{animation:drift 16s ease-in-out infinite reverse}}
.cursor{{animation:blink 1s steps(1) infinite}}
{"".join(frames)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="grad" x1="0" x2="1"><stop offset="0" stop-color="{t["a"]}"/><stop offset=".5" stop-color="{t["c"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient>
<radialGradient id="g1"><stop offset="0" stop-color="{t["a"]}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["a"]}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2"><stop offset="0" stop-color="{t["b"]}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["b"]}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect x="1" y="1" width="1198" height="338" rx="18"/></clipPath>
{"".join(clips)}
</defs>
<rect x="1" y="1" width="1198" height="338" rx="18" fill="{t["bg"]}" stroke="{t["edge"]}"/>
<g clip-path="url(#card)">
<circle class="orb" cx="1000" cy="60" r="280" fill="url(#g1)"/>
<circle class="orb2" cx="780" cy="330" r="240" fill="url(#g2)"/>
</g>
<circle cx="44" cy="38" r="7" fill="#FF5F57"/><circle cx="68" cy="38" r="7" fill="#FEBC2E"/><circle cx="92" cy="38" r="7" fill="#28C840"/>
<text x="60" y="108" class="mono" font-size="20" fill="{t["muted"]}">Hello, world. I'm</text>
<text x="58" y="172" class="sans" font-size="{name_size}" font-weight="800" fill="{t["text"]}">{escape(name)}</text>
<rect x="60" y="192" width="120" height="5" rx="2.5" fill="url(#grad)"/>
<text x="60" y="245" class="mono" font-size="22" fill="{t["a"]}">&gt;</text>
{"".join(rows)}
<text x="60" y="300" class="mono" font-size="17" fill="{t["muted"]}">Full-Stack Engineer  ·  AI Engineer  ·  Freelancer</text>
<rect class="cursor" x="68" y="313" width="11" height="3" fill="{t["b"]}"/>
</svg>
'''


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "YOUR_NAME"
    ASSETS.mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        (ASSETS / f"banner-{theme}.svg").write_text(banner(name, colors), encoding="utf-8")


if __name__ == "__main__":
    main()
