"""Builds the rack-style profile artwork in ../assets/rack/.

Every unit is a standalone SVG so each one can link to its own project. Fonts are
subset to the glyphs each file uses and embedded as WOFF2, because GitHub serves
README images through a proxy that blocks external font requests.

    python design/build.py
"""
from __future__ import annotations

import base64
import io
import math
import random
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
OUT = ROOT.parent / "assets" / "rack"

W = 1000          # every unit shares this width so the rails line up
U = 96            # one rack unit
POST = 26         # rail post width
FACE_X0, FACE_X1 = 30, 970
CONTENT_X = 108

# ---------------------------------------------------------------- fonts

FONT_FILES = {
    "bold": "BarlowCondensed-Bold.ttf",
    "med": "BarlowCondensed-Medium.ttf",
    "lcd": "VT323-Regular.ttf",
    "mono": "ShareTechMono-Regular.ttf",
}


class Face:
    def __init__(self, key: str) -> None:
        self.key = key
        self.path = FONT_DIR / FONT_FILES[key]
        font = TTFont(self.path)
        self.upm = font["head"].unitsPerEm
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"].metrics

    def has(self, ch: str) -> bool:
        return ch == " " or ord(ch) in self.cmap

    def width(self, text: str, size: float, spacing: float = 0.0) -> float:
        adv = sum(self.hmtx[self.cmap[ord(c)]][0] if ord(c) in self.cmap else self.upm // 2 for c in text)
        return adv * size / self.upm + spacing * max(len(text) - 1, 0)

    def woff2_b64(self, chars: set[str]) -> str:
        font = TTFont(self.path)
        opts = subset.Options()
        opts.layout_features = ["kern", "liga"]
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars | {" "})))
        sub.subset(font)
        font.flavor = "woff2"
        buf = io.BytesIO()
        font.save(buf)
        return base64.b64encode(buf.getvalue()).decode()


FACES = {k: Face(k) for k in FONT_FILES}

# ---------------------------------------------------------------- palette

AMBER = "#ffb02e"
AMBER_DIM = "#7a4a08"
LCD_BG = "#170e02"
GREEN = "#43ff7a"
RED = "#ff3b2f"
ORANGE = "#ff5a1f"


@dataclass(frozen=True)
class Finish:
    base: str
    ink: str
    sub: str
    rule: str


FINISHES = {
    "anodized": Finish("#1c1e21", "#ecebe6", "#8b9097", "#2c2f34"),
    "oxide": Finish("#7a1c15", "#f6ece4", "#e3b3a4", "#962a21"),
    "putty": Finish("#cbc4b1", "#1d1b17", "#5f594d", "#b4ad9a"),
    "navy": Finish("#172638", "#e8eef5", "#8fa4bb", "#22364d"),
    "alu": Finish("#b4b8bd", "#141619", "#4b5158", "#9ea3a9"),
    "black": Finish("#111214", "#e6e4de", "#7d828a", "#1f2124"),
}

TAPES = {
    "red": ("#c4161c", "#ffffff"),
    "black": ("#141414", "#f4f4f0"),
    "white": ("#f1efe8", "#141414"),
    "yellow": ("#f2c230", "#141414"),
}

# ---------------------------------------------------------------- document

COMMON_CSS = """
.bold{font-family:rk-bold}.med{font-family:rk-med}.lcd{font-family:rk-lcd}.mono{font-family:rk-mono}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.12}}
@keyframes flicker{0%{opacity:1}6%{opacity:.15}9%{opacity:1}21%{opacity:.25}24%{opacity:1}47%{opacity:1}50%{opacity:.2}53%{opacity:1}68%{opacity:.15}70%{opacity:1}88%{opacity:.3}90%{opacity:1}}
@keyframes breathe{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes caret{0%,49%{opacity:0}50%,100%{opacity:1}}
.led{animation:flicker 2.3s infinite}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 1.1s linear infinite}
.caret{opacity:0;animation:caret 1s steps(1) infinite both}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.alt,.cover{display:none}.caret{opacity:1}}
"""

COMMON_DEFS = """
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="1.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="halo" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="brushL" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.0016 0.95" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.16 0 0 0 -0.03"/></filter>
<filter id="brushD" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.0022 0.7" numOctaves="2" seed="11"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0.22 0 0 -0.06"/></filter>
<filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="2"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.10 0"/></filter>
<linearGradient id="bevel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".05" stop-color="#fff" stop-opacity="0"/><stop offset=".9" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".38"/></linearGradient>
<linearGradient id="post" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0d0e0f"/><stop offset=".55" stop-color="#1c1d20"/><stop offset="1" stop-color="#0f1011"/></linearGradient>
<radialGradient id="screw" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#d9dbde"/><stop offset=".55" stop-color="#8a8e94"/><stop offset="1" stop-color="#3a3d41"/></radialGradient>
<radialGradient id="lens" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/></radialGradient>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".32"/></pattern>
<pattern id="caution" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="22" height="22" fill="#141414"/><rect width="11" height="22" fill="#f2c230"/></pattern>
"""


@dataclass
class Doc:
    name: str
    h: int
    title: str
    u0: int = 0                      # first rack unit number shown on the rail
    parts: list[str] = field(default_factory=list)
    defs: list[str] = field(default_factory=list)
    css: list[str] = field(default_factory=list)
    used: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))

    def add(self, *s: str) -> None:
        self.parts.extend(s)

    def text(self, x: float, y: float, s: str, face: str, size: float, fill: str, *,
             anchor: str = "start", ls: float = 0, cls: str = "", extra: str = "") -> str:
        for ch in s:
            if not FACES[face].has(ch):
                raise ValueError(f"{self.name}: glyph {ch!r} missing in {face}")
        self.used[face].update(s)
        c = f"{face} {cls}".strip()
        spacing = f' letter-spacing="{ls}"' if ls else ""
        return (f'<text x="{x:.1f}" y="{y:.1f}" class="{c}" font-size="{size}" fill="{fill}" '
                f'text-anchor="{anchor}"{spacing} {extra}>{escape(s)}</text>')

    def render(self) -> str:
        faces = []
        for key, chars in sorted(self.used.items()):
            faces.append(f"@font-face{{font-family:rk-{key};src:url(data:font/woff2;base64,"
                         f"{FACES[key].woff2_b64(chars)}) format('woff2')}}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
                f'role="img" aria-label="{escape(self.title)}"><title>{escape(self.title)}</title>'
                f'<style>{"".join(faces)}{COMMON_CSS}{"".join(self.css)}</style>'
                f'<defs>{COMMON_DEFS}{"".join(self.defs)}</defs>{"".join(self.parts)}</svg>')


# ---------------------------------------------------------------- hardware parts

def rails(d: Doc, y0: float, h: float) -> None:
    """Rack posts with square cage-nut holes and unit numbers, continuous across files."""
    for x in (0, W - POST):
        d.add(f'<rect x="{x}" y="{y0}" width="{POST}" height="{h}" fill="url(#post)"/>')
    units = int(h // U)
    for u in range(units):
        top = y0 + u * U
        for k, dy in enumerate((14, 44, 74)):
            for x in (5, W - POST + 13):
                d.add(f'<rect x="{x}" y="{top + dy}" width="8" height="8" fill="#030303" stroke="#2a2b2e" stroke-width=".6"/>')
        d.add(d.text(20.5, top + U / 2 + 4, str(d.u0 + u + 1), "mono", 10, "#5b6067", anchor="middle"))


def screw(d: Doc, x: float, y: float, rng: random.Random) -> None:
    a = rng.uniform(0, 180)
    d.add(f'<circle cx="{x}" cy="{y + 1.2}" r="7.5" fill="#000" opacity=".45"/>'
          f'<circle cx="{x}" cy="{y}" r="7" fill="url(#screw)"/>'
          f'<g transform="rotate({a:.0f} {x} {y})"><rect x="{x - 4.6}" y="{y - 1}" width="9.2" height="2" fill="#2b2d30"/>'
          f'<rect x="{x - 1}" y="{y - 4.6}" width="2" height="9.2" fill="#2b2d30"/></g>')


def faceplate(d: Doc, y0: float, h: float, finish: Finish, *, handles: bool = False, seed: int = 1) -> None:
    rng = random.Random(seed)
    x0, x1 = FACE_X0, FACE_X1
    d.add(f'<rect x="{x0}" y="{y0 + 1}" width="{x1 - x0}" height="{h - 2}" rx="3" fill="{finish.base}"/>'
          f'<rect x="{x0}" y="{y0 + 1}" width="{x1 - x0}" height="{h - 2}" rx="3" filter="url(#brushL)"/>'
          f'<rect x="{x0}" y="{y0 + 1}" width="{x1 - x0}" height="{h - 2}" rx="3" filter="url(#brushD)"/>'
          f'<rect x="{x0}" y="{y0 + 1}" width="{x1 - x0}" height="{h - 2}" rx="3" fill="url(#bevel)"/>'
          f'<rect x="{x0 + .5}" y="{y0 + 1.5}" width="{x1 - x0 - 1}" height="{h - 3}" rx="3" fill="none" stroke="#000" stroke-opacity=".55"/>')
    # ear seams
    for x in (x0 + 36, x1 - 36):
        d.add(f'<line x1="{x}" y1="{y0 + 4}" x2="{x}" y2="{y0 + h - 4}" stroke="#000" stroke-opacity=".35"/>'
              f'<line x1="{x + 1}" y1="{y0 + 4}" x2="{x + 1}" y2="{y0 + h - 4}" stroke="#fff" stroke-opacity=".07"/>')
    units = max(1, int(round(h / U)))
    for u in range(units):
        cy = y0 + u * U + U / 2
        screw(d, x0 + 18, cy, rng)
        screw(d, x1 - 18, cy, rng)
    if handles:
        for hx in (x0 + 48, x1 - 60):
            d.add(f'<rect x="{hx}" y="{y0 + 14}" width="12" height="{h - 28}" rx="6" fill="#0b0c0d" opacity=".55" transform="translate(2 3)"/>'
                  f'<rect x="{hx}" y="{y0 + 14}" width="12" height="{h - 28}" rx="6" fill="#2b2e33" stroke="#000" stroke-opacity=".6"/>'
                  f'<rect x="{hx + 3}" y="{y0 + 20}" width="3" height="{h - 40}" rx="1.5" fill="#fff" opacity=".16"/>')


def dymo(d: Doc, x: float, y: float, s: str, size: float, tape: str = "black", rot: float = -0.8) -> float:
    """Embossed label-maker tape. Returns tape width."""
    bg, fg = TAPES[tape]
    ls = size * 0.08
    tw = FACES["bold"].width(s, size, ls)
    pad = size * 0.42
    w, h = tw + pad * 2, size * 1.18
    cx, cy = x + w / 2, y + h / 2
    d.add(f'<g transform="rotate({rot} {cx:.1f} {cy:.1f})">'
          f'<rect x="{x + 1.5}" y="{y + 2.5}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#000" opacity=".45"/>'
          f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{bg}"/>'
          f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" rx="2" filter="url(#grain)"/>'
          f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h * .45:.1f}" rx="2" fill="#fff" opacity=".10"/>')
    base = y + h / 2 + size * 0.36
    d.add(d.text(x + pad + .9, base + 1.1, s, "bold", size, "#000", ls=ls, extra='opacity=".35"'))
    d.add(d.text(x + pad, base, s, "bold", size, fg, ls=ls))
    d.add("</g>")
    return w


def led(d: Doc, x: float, y: float, color: str, *, anim: str = "flicker", dur: float = 2.3,
        delay: float = 0.0, r: float = 4.6) -> None:
    d.add(f'<circle cx="{x}" cy="{y}" r="{r + 1.6}" fill="#000" opacity=".7"/>'
          f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity=".18"/>'
          f'<g style="animation:{anim} {dur}s {-delay:.2f}s infinite">'
          f'<circle cx="{x}" cy="{y}" r="{r * 2.6}" fill="{color}" opacity=".55" filter="url(#halo)"/>'
          f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/></g>'
          f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lens)"/>')


def led_row(d: Doc, x: float, y: float, items: list[tuple[str, str, str, float]], ink: str, gap: float = 74) -> None:
    for i, (label, color, anim, dur) in enumerate(items):
        lx = x + i * gap
        led(d, lx, y, color, anim=anim, dur=dur, delay=i * 0.7)
        d.add(d.text(lx + 10, y + 4, label, "mono", 11, ink, ls=1))


def lcd_frame(d: Doc, x: float, y: float, w: float, h: float, clip_id: str) -> None:
    d.defs.append(f'<clipPath id="{clip_id}"><rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" rx="2"/></clipPath>')
    d.add(f'<rect x="{x - 3}" y="{y - 3}" width="{w + 6}" height="{h + 6}" rx="5" fill="#050505"/>'
          f'<rect x="{x - 3}" y="{y - 3}" width="{w + 6}" height="{h + 6}" rx="5" fill="none" stroke="#fff" stroke-opacity=".08"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{LCD_BG}"/>')


def lcd_overlay(d: Doc, x: float, y: float, w: float, h: float) -> None:
    d.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#scan)"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h * .42:.1f}" rx="3" fill="#fff" opacity=".04"/>')


def fit(face: str, s: str, size: float, maxw: float) -> float:
    w = FACES[face].width(s, size)
    return size if w <= maxw else size * maxw / w


def lcd_cycle(d: Doc, x: float, y: float, w: float, h: float, msgs: list[tuple[str, str]],
              key: str, period: float = 3.2) -> None:
    """Two-line LCD that cycles through (caption, value) messages."""
    lcd_frame(d, x, y, w, h, f"clip-{key}")
    n = len(msgs)
    on = 100 / n
    d.css.append(f"@keyframes cyc-{key}{{0%,{on - 1.2:.2f}%{{opacity:1}}{on:.2f}%,100%{{opacity:0}}}}")
    inner = w - 32
    for i, (cap, val) in enumerate(msgs):
        style = f'style="animation:cyc-{key} {period * n}s {-(n - i) * period:.2f}s infinite steps(1,end)"' if n > 1 else ""
        cs = fit("lcd", cap, 22, inner)
        vs = fit("lcd", val, 40, inner)
        d.add(f'<g {style} class="{"alt" if i else ""}" clip-path="url(#clip-{key})" filter="url(#glow)">')
        d.add(d.text(x + 16, y + 30, cap, "lcd", round(cs, 1), "#c98a22"))
        d.add(d.text(x + 16, y + h - 18, val, "lcd", round(vs, 1), AMBER))
        d.add("</g>")
    # page dots
    for i in range(n):
        cx = x + w - 16 - (n - 1 - i) * 10
        d.add(f'<rect x="{cx - 3}" y="{y + 12}" width="6" height="3" fill="{AMBER_DIM}"/>')
        d.add(f'<rect x="{cx - 3}" y="{y + 12}" width="6" height="3" fill="{AMBER}" '
              f'style="opacity:0;animation:cyc-{key} {period * n}s {-(n - i) * period:.2f}s infinite steps(1,end)"/>')
    lcd_overlay(d, x, y, w, h)


def silk(d: Doc, x: float, y: float, s: str, f: Finish, size: float = 15, sub: bool = False, **kw) -> None:
    d.add(d.text(x, y, s, "mono", size, f.sub if sub else f.ink, ls=1.2, **kw))


def unit_header(d: Doc, y0: float, f: Finish, name: str, tape: str, subtitle: str, stack: str,
                size: float = 34) -> None:
    dymo(d, CONTENT_X, y0 + 22, name, size, tape)
    silk(d, CONTENT_X, y0 + 22 + size * 1.18 + 32, subtitle, f, 15)
    silk(d, CONTENT_X, y0 + 22 + size * 1.18 + 54, stack, f, 13, sub=True)


def write(d: Doc) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{d.name}.svg"
    path.write_text(d.render(), encoding="utf-8")
    print(f"{path.name:18} {path.stat().st_size / 1024:6.1f} KB")


# ---------------------------------------------------------------- units

def build_top() -> int:
    cap = 22
    h = cap + 3 * U
    d = Doc("00-top", h, "Karthik Reddy Surkanti. Backend, platform and AI infrastructure engineer. Open to SDE roles, 2027.")
    f = FINISHES["anodized"]
    # rack crown
    d.add(f'<rect x="0" y="0" width="{W}" height="{cap}" fill="#0c0d0e"/>'
          f'<rect x="0" y="0" width="{W}" height="3" fill="#2a2c30"/>'
          f'<rect x="0" y="{cap - 2}" width="{W}" height="2" fill="#000"/>')
    for i in range(46):
        d.add(f'<rect x="{80 + i * 19}" y="8" width="11" height="6" rx="1" fill="#000" stroke="#25272a" stroke-width=".6"/>')
    y0 = cap
    rails(d, y0, 3 * U)
    faceplate(d, y0, 3 * U, f, handles=True, seed=7)

    x = CONTENT_X + 20
    silk(d, x, y0 + 42, "MODEL KRS-2027  ·  HYDERABAD, IN", f, 13, sub=True)
    d.add(d.text(x - 3, y0 + 120, "KARTHIK REDDY", "bold", 76, f.ink, ls=1))
    d.add(d.text(x - 3, y0 + 194, "SURKANTI", "bold", 76, ORANGE, ls=3))
    dymo(d, x, y0 + 216, "BACKEND / PLATFORM / AI INFRASTRUCTURE", 21, "red", rot=-0.6)

    # boot console
    lx, ly, lw, lh = 606, y0 + 30, 290, 172
    lcd_frame(d, lx, ly, lw, lh, "clip-boot")
    rows = [("MEGATRON k3s", "READY"), ("SERVICES LIVE", "10+"), ("ABB AI CENTRE", "INTERN '26"),
            ("ABB HACKATHON", "1ST"), ("RANK 8/270", "TOP 3%")]
    size, cw = 21, FACES["lcd"].width("M", 21)
    cols = int((lw - 28) // cw)
    t = 0.3
    d.add('<g clip-path="url(#clip-boot)">')
    for i, (a, b) in enumerate(rows + [("> SEEKING SDE ROLES 2027", "")]):
        line = a if not b else a + " " + "." * (cols - len(a) - len(b) - 2) + " " + b
        yy = ly + 30 + i * 26
        col = AMBER if i < len(rows) else "#ffd27a"
        d.add(f'<g filter="url(#glow)">{d.text(lx + 14, yy, line, "lcd", size, col)}</g>')
        lw_ = FACES["lcd"].width(line, size) + 4
        n = len(line)
        dur = 0.025 * n + 0.15
        d.css.append(f"@keyframes type{i}{{from{{transform:translateX(0)}}to{{transform:translateX({lw_:.1f}px)}}}}")
        d.add(f'<rect x="{lx + 12}" y="{yy - 18}" width="{lw_:.1f}" height="24" fill="{LCD_BG}" class="cover" '
              f'style="animation:type{i} {dur:.2f}s steps({n}, end) {t:.2f}s both"/>')
        t += dur + 0.25
        if i == len(rows):
            cx = lx + 14 + FACES["lcd"].width(line, size) + 4
            d.add(f'<rect x="{cx:.1f}" y="{yy - 15}" width="10" height="17" fill="{AMBER}" class="caret" '
                  f'style="animation-delay:{t:.2f}s"/>')
    d.add("</g>")
    lcd_overlay(d, lx, ly, lw, lh)

    led_row(d, lx + 4, y0 + 236, [("PWR", GREEN, "breathe", 3.2), ("NET", GREEN, "flicker", 1.7),
                                  ("DISK", AMBER, "flicker", 2.9)], f.sub, gap=66)
    # power button
    bx, by = lx + lw - 16, y0 + 236
    d.add(f'<circle cx="{bx}" cy="{by}" r="17" fill="#060606"/>'
          f'<circle cx="{bx}" cy="{by}" r="14" fill="#25282c" stroke="{GREEN}" stroke-width="2" style="animation:breathe 3.2s infinite"/>'
          f'<path d="M{bx - 5} {by - 4} a7 7 0 1 0 10 0" fill="none" stroke="{f.ink}" stroke-width="2" stroke-linecap="round"/>'
          f'<line x1="{bx}" y1="{by - 8}" x2="{bx}" y2="{by - 1}" stroke="{f.ink}" stroke-width="2" stroke-linecap="round"/>')
    silk(d, lx + lw, y0 + 280 - 8, "S/N 0008-0270", f, 11, sub=True, anchor="end")
    write(d)
    return 3


def build_orbit(u0: int) -> int:
    h = 3 * U
    d = Doc("10-orbit", h, "Orbit: self-hosted k3s platform, OAuth 2.1 server and MCP gateway. 10+ live services.", u0)
    f = FINISHES["anodized"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, handles=True, seed=11)
    d.add(f'<rect x="{FACE_X0 + 37}" y="6" width="5" height="{h - 12}" fill="{ORANGE}"/>')
    unit_header(d, 0, f, "ORBIT", "white", "SELF-HOSTED PLATFORM · OAUTH 2.1 · MCP GATEWAY",
                ".NET 10 / OPENIDDICT / TYPESCRIPT / k3s / TAILSCALE")
    # drive bays: one per service
    bays = ["ORBIT", "IDENTITY", "HUB", "SLATE", "SPRAWL", "SOCRATES", "HEY ANN", "HANDBOOK", "DELPHI", "PROMETHEUS"]
    bw, bh, gx, gy = 88, 50, 7, 7
    rng = random.Random(3)
    for i, name in enumerate(bays):
        bx = CONTENT_X + (i % 5) * (bw + gx)
        by = 160 + (i // 5) * (bh + gy)
        d.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2" fill="#0b0c0e" stroke="#2f3238"/>'
              f'<rect x="{bx + 4}" y="{by + 4}" width="{bw - 8}" height="5" fill="#16181b"/>')
        for k in range(6):
            d.add(f'<rect x="{bx + 8 + k * 6}" y="{by + 17}" width="3" height="12" fill="#1c1f23"/>')
        d.add(d.text(bx + 7, by + bh - 9, name, "mono", 11, f.ink, ls=.6))
        led(d, bx + bw - 12, by + 22, GREEN, dur=rng.uniform(1.2, 3.4), delay=rng.uniform(0, 3), r=3.6)
    # fan
    cx, cy, r = 745, 196, 66
    blades = "".join(
        f'<path d="M{cx} {cy} C{cx + 18} {cy - 20} {cx + 52} {cy - 30} {cx + 58} {cy - 6} '
        f'C{cx + 46} {cy - 2} {cx + 22} {cy + 2} {cx} {cy}Z" fill="#30343a" transform="rotate({k * 51.4} {cx} {cy})"/>'
        for k in range(7))
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="#060708"/>'
          f'<g class="spin">{blades}<circle cx="{cx}" cy="{cy}" r="15" fill="#1d2024"/></g>'
          f'<circle cx="{cx}" cy="{cy}" r="8" fill="#2c3035"/>')
    for rr in range(16, r + 1, 10):
        d.add(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="#454a51" stroke-width="2"/>')
    for k in range(4):
        a = math.radians(45 + k * 90)
        d.add(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(a):.1f}" y2="{cy + r * math.sin(a):.1f}" stroke="#454a51" stroke-width="2.5"/>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="none" stroke="#000" stroke-width="3"/>')
    lcd_cycle(d, 610, 30, 300, 92, [("SERVICES LIVE ON k3s", "10+ ONLINE"),
                                   ("MCP GATEWAY", "110+ TOOLS · 1 LOGIN"),
                                   ("30-TASK EVAL, FIRST TOOL", "29/30 @ 39% CTX"),
                                   ("OAUTH 2.1 + PKCE", "RFC 8693 EXCHANGE")], "orbit")
    led_row(d, 838, 164, [("PWR", GREEN, "breathe", 3)], f.sub)
    led_row(d, 838, 192, [("LINK", GREEN, "flicker", 1.4)], f.sub)
    led_row(d, 838, 220, [("TLS", GREEN, "breathe", 4.1)], f.sub)
    led_row(d, 838, 248, [("BKUP", AMBER, "blink", 5.0)], f.sub)
    write(d)
    return 3


def build_threatlock(u0: int) -> int:
    h = 2 * U
    d = Doc("20-threatlock", h, "ThreatLock: account-takeover detection and response. Revokes attacker sessions in p95 199 ms.", u0)
    f = FINISHES["oxide"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=21)
    unit_header(d, 0, f, "THREATLOCK", "black", "ACCOUNT-TAKEOVER RESPONSE",
                ".NET 10 / REACT / POSTGRES / REDIS")
    # detector lamps light up in turn
    dets = ["TOR EXIT", "TRAVEL", "SCRAPE", "HIJACK", "EXPORT"]
    n, per = len(dets), 1.1
    d.css.append(f"@keyframes det{{0%,{100 / n - 2:.1f}%{{opacity:1}}{100 / n:.1f}%,100%{{opacity:0}}}}")
    for i, name in enumerate(dets):
        bx, by = 470, 18 + i * 31
        d.add(f'<rect x="{bx}" y="{by}" width="96" height="24" rx="3" fill="#2a0806" stroke="#000" stroke-opacity=".6"/>'
              f'<rect x="{bx}" y="{by}" width="96" height="24" rx="3" fill="{RED}" '
              f'style="opacity:0;animation:det {per * n}s {-(n - i) * per:.2f}s infinite steps(1,end)"/>'
              f'<rect x="{bx}" y="{by}" width="96" height="10" rx="3" fill="#fff" opacity=".08"/>')
        d.add(d.text(bx + 48, by + 17, name, "mono", 12, "#ffe9e4", anchor="middle", ls=1))
    lcd_cycle(d, 600, 22, 310, 100, [("SESSIONS REVOKED IN", "p95 199 ms"),
                                    ("VPN USERS WRONGLY SIGNED OUT", "499/500 » 0"),
                                    ("RESPONDER, 100 CRASHES", "300/300 OK"),
                                    ("JWT REVOCATION LAG", "149 s » 1 REQ")], "tl")
    led_row(d, 606, 152, [("ARMED", GREEN, "breathe", 2.6), ("ALERT", RED, "blink", 0.9),
                          ("AUDIT", AMBER, "flicker", 2.2)], f.sub, gap=96)
    write(d)
    return 2


def drum(d: Doc, x: float, y: float, label: str, ink: str, w: float = 60, h: float = 46) -> None:
    e = 8
    d.add(f'<path d="M{x} {y + e} v{h - 2 * e} a{w / 2} {e} 0 0 0 {w} 0 v{-(h - 2 * e)}" fill="#bfb8a5" stroke="{ink}" stroke-width="2"/>'
          f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="#d8d2c1" stroke="{ink}" stroke-width="2"/>'
          f'<path d="M{x} {y + h / 2} a{w / 2} {e} 0 0 0 {w} 0" fill="none" stroke="{ink}" stroke-width="1.2" opacity=".6"/>')
    d.add(d.text(x + w / 2, y + h + 18, label, "mono", 12, ink, anchor="middle", ls=1.5))


def build_countershift(u0: int) -> int:
    h = 2 * U
    d = Doc("30-countershift", h, "CounterShift: fraud counters and a live PostgreSQL-to-Redis migration. 371,832 requests, 0 failed.", u0)
    f = FINISHES["putty"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=31)
    unit_header(d, 0, f, "COUNTERSHIFT", "red", "FRAUD COUNTERS · LIVE MIGRATION",
                "ASP.NET CORE / POSTGRES / REDIS / OTEL")
    x0, y = 436, 34
    drum(d, x0, y, "POSTGRES", f.ink, w=46)
    drum(d, x0 + 86, y, "REDIS", f.ink, w=46)
    # packets flowing across
    d.css.append("@keyframes flow{to{stroke-dashoffset:-24}}")
    d.add(f'<line x1="{x0 + 50}" y1="{y + 23}" x2="{x0 + 82}" y2="{y + 23}" stroke="{f.ink}" stroke-width="7" '
          f'stroke-dasharray="6 6" style="animation:flow .6s linear infinite"/>')
    # rollout split meter
    mx, my, mw = 436, 128, 132
    d.css.append("@keyframes roll{0%{transform:scaleX(0)}70%,100%{transform:scaleX(1)}}")
    d.add(d.text(mx, my - 6, "ROLLOUT", "mono", 11, f.sub, ls=1.5))
    d.add(f'<rect x="{mx}" y="{my}" width="{mw}" height="12" fill="#e7e2d4" stroke="{f.ink}" stroke-width="1.5"/>'
          f'<rect x="{mx + 2}" y="{my + 2}" width="{mw - 4}" height="8" fill="#c4161c" '
          f'style="transform-box:fill-box;transform-origin:left;animation:roll 6s ease-in-out infinite"/>')
    for k in range(1, 4):
        d.add(f'<line x1="{mx + k * mw / 4}" y1="{my + 12}" x2="{mx + k * mw / 4}" y2="{my + 17}" stroke="{f.ink}"/>')
    lcd_cycle(d, 600, 22, 310, 100, [("MIGRATION @ 600 REQ/S", "371,832 · 0 FAIL"),
                                    ("ATOMIC UPSERTS KEPT", "50,000/50,000"),
                                    ("LOCK ORDERING, DEADLOCKS", "297 » 0"),
                                    ("SHADOW READS, MISMATCHES", "0 / 36,491")], "cs")
    led_row(d, 606, 152, [("DUAL-W", GREEN, "flicker", 1.9), ("SHADOW", GREEN, "flicker", 2.6),
                          ("SPLIT", AMBER, "breathe", 3.0)], f.ink, gap=96)
    write(d)
    return 2


def build_noisecut(u0: int) -> int:
    h = 2 * U
    d = Doc("40-noisecut", h, "NoiseCut: real-time stream alerting. An alert storm of 1,164 notifications collapsed to 4.", u0)
    f = FINISHES["navy"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=41)
    unit_header(d, 0, f, "NOISECUT", "white", "REAL-TIME STREAM ALERTING",
                ".NET 10 / REDPANDA / POSTGRES / k3s")
    # scope: noisy input, filter, clean output
    sx, sy, sw, sh = 450, 24, 136, 112
    d.add(f'<rect x="{sx - 3}" y="{sy - 3}" width="{sw + 6}" height="{sh + 6}" rx="5" fill="#050505"/>'
          f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="3" fill="#06110b"/>')
    for gx in range(1, 4):
        d.add(f'<line x1="{sx + gx * sw / 4}" y1="{sy}" x2="{sx + gx * sw / 4}" y2="{sy + sh}" stroke="{GREEN}" stroke-opacity=".08"/>')
    d.add(f'<line x1="{sx}" y1="{sy + sh / 2}" x2="{sx + sw}" y2="{sy + sh / 2}" stroke="{GREEN}" stroke-opacity=".15"/>')
    rng = random.Random(9)
    d.css.append("@keyframes eq{0%,100%{transform:scaleY(.15)}50%{transform:scaleY(1)}}")
    top_base = sy + sh / 2 - 6
    for k in range(18):
        bx = sx + 6 + k * 7
        hh = rng.uniform(14, 44)
        d.add(f'<rect x="{bx}" y="{top_base - hh:.1f}" width="4" height="{hh:.1f}" fill="{RED}" opacity=".85" '
              f'style="transform-box:fill-box;transform-origin:bottom;animation:eq {rng.uniform(.35, .9):.2f}s {-rng.uniform(0, 1):.2f}s infinite"/>')
    bot = sy + sh - 8
    d.add(f'<g filter="url(#glow)"><line x1="{sx + 4}" y1="{bot}" x2="{sx + sw - 4}" y2="{bot}" stroke="{GREEN}" stroke-width="2"/>')
    for k, px in enumerate((22, 58, 79, 117)):
        d.add(f'<rect x="{sx + px}" y="{bot - 34}" width="4" height="34" fill="{GREEN}" style="animation:breathe 2.4s {-k * .6}s infinite"/>')
    d.add("</g>")
    d.add(d.text(sx + 4, sy + 14, "IN", "mono", 10, RED, ls=1) + d.text(sx + sw - 4, sy + sh / 2 + 14, "OUT", "mono", 10, GREEN, anchor="end", ls=1))
    lcd_cycle(d, 600, 22, 310, 100, [("8-RESTAURANT ALERT STORM", "1,164 » 4"),
                                    ("20 FORCED CRASHES", "21/21 · 0 DUPES"),
                                    ("OUT-OF-ORDER EVENTS", "0 FALSE ALERTS"),
                                    ("AT 782 EVENTS/S", "p95 ≤ 10 ms")], "nc")
    led_row(d, 606, 152, [("STREAM", GREEN, "flicker", 1.1), ("CKPT", GREEN, "blink", 2.4),
                          ("PAGE", AMBER, "breathe", 3.4)], f.sub, gap=96)
    write(d)
    return 2


def build_cachet(u0: int) -> int:
    h = U
    d = Doc("50-cachet", h, "Cachet: KV-cache-aware LLM inference router in Python. In progress.", u0)
    f = FINISHES["alu"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=51)
    dymo(d, CONTENT_X, 14, "CACHET", 26, "black")
    silk(d, CONTENT_X, 74, "KV-CACHE-AWARE LLM ROUTER · PYTHON", f, 14)
    # caution block
    cx, cy, cw, ch = 470, 16, 130, 64
    d.add(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="2" fill="url(#caution)"/>'
          f'<rect x="{cx + 14}" y="{cy + 17}" width="{cw - 28}" height="30" fill="#141414"/>')
    d.add(d.text(cx + cw / 2, cy + 39, "IN BUILD", "bold", 20, "#f2c230", anchor="middle", ls=2))
    lx, ly, lw, lh = 630, 16, 280, 64
    lcd_frame(d, lx, ly, lw, lh, "clip-cachet")
    d.add(f'<g filter="url(#glow)">{d.text(lx + 14, ly + 27, "M0 · SKELETON + CI", "lcd", 22, AMBER)}</g>')
    d.css.append("@keyframes scan{from{transform:translateX(-60px)}to{transform:translateX(250px)}}")
    d.add(f'<g clip-path="url(#clip-cachet)"><rect x="{lx + 14}" y="{ly + 40}" width="{lw - 28}" height="10" fill="{AMBER_DIM}" opacity=".5"/>'
          f'<g style="animation:scan 2.2s linear infinite">'
          + "".join(f'<rect x="{lx + 14 + k * 12}" y="{ly + 40}" width="8" height="10" fill="{AMBER}"/>' for k in range(5))
          + "</g></g>")
    lcd_overlay(d, lx, ly, lw, lh)
    led(d, 934 - 14, 48, AMBER, anim="blink", dur=1.2)
    write(d)
    return 1


def build_patch(u0: int) -> int:
    h = 3 * U
    d = Doc("60-stack", h, "Stack: C#, .NET, Python, TypeScript, SQL, C++, ASP.NET Core, FastAPI, YARP, Angular, React, Playwright, "
                           "PostgreSQL, Redis, Kafka, Kubernetes, k3s, Docker, Azure, GitHub Actions, OpenTelemetry, Prometheus, Grafana, MCP.", u0)
    f = FINISHES["black"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=61)
    dymo(d, CONTENT_X + 4, 122, "STACK", 30, "yellow", rot=-1.2)
    row1 = ["C#", ".NET", "PYTHON", "TYPESCRIPT", "SQL", "C++", "ASP.NET", "FASTAPI", "YARP", "ANGULAR", "REACT", "PLAYWRIGHT"]
    row2 = ["POSTGRES", "REDIS", "KAFKA", "KUBERNETES", "k3s", "DOCKER", "AZURE", "GH ACTIONS", "OTEL", "PROMETHEUS", "GRAFANA", "MCP"]
    px0, pw, ph = 120, 40, 30
    step = (926 - px0 - pw) / 11
    y1, y2 = 46, 206

    def port(i: int, y: float, label: str, above: bool) -> tuple[float, float]:
        x = px0 + i * step
        d.add(f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="2" fill="#060606" stroke="#34373c"/>'
              f'<path d="M{x + 8} {y + 8} h{pw - 16} v{ph - 14} h-6 v4 h{-(pw - 28)} v-4 h-6z" fill="#000" stroke="#1f2124"/>')
        for g in range(4):
            d.add(f'<rect x="{x + 13 + g * 4}" y="{y + 9}" width="2" height="5" fill="#b08d3a"/>')
        ty = y - 9 if above else y + ph + 19
        d.add(d.text(x + pw / 2, ty, label, "mono", 11, f.ink, anchor="middle", ls=.3))
        return x + pw / 2, y

    p1 = [port(i, y1, s, True) for i, s in enumerate(row1)]
    p2 = [port(i, y2, s, False) for i, s in enumerate(row2)]
    for i in range(12):
        d.add(d.text(px0 + i * step + pw / 2, y1 + ph + 13, f"{i + 1:02d}", "mono", 9, f.sub, anchor="middle"))
        d.add(d.text(px0 + i * step + pw / 2, y2 - 6, f"{i + 13:02d}", "mono", 9, f.sub, anchor="middle"))
    cables = [(3, 2, "#ff5a1f"), (2, 11, "#2d7ff9"), (6, 3, "#f2c230"), (7, 5, "#43c463"),
              (9, 6, "#e7e7e2"), (1, 1, "#c4161c"), (11, 8, "#9b59ff")]
    for a, b, col in cables:
        (xa, ya), (xb, yb) = p1[a], p2[b]
        sag = 96 + abs(xa - xb) * 0.08
        path = f"M{xa} {ya + ph - 4} C{xa} {ya + ph + sag} {xb} {yb - sag + 40} {xb} {yb + 4}"
        d.add(f'<path d="{path}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="10" transform="translate(2 4)"/>'
              f'<path d="{path}" fill="none" stroke="{col}" stroke-width="7"/>'
              f'<path d="{path}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.6" transform="translate(-1.5 0)"/>')
        for (x, y, up) in ((xa, ya, False), (xb, yb, True)):
            by = y + 2 if not up else y + 2
            d.add(f'<rect x="{x - 10}" y="{by}" width="20" height="26" rx="3" fill="{col}" stroke="#000" stroke-opacity=".5"/>'
                  f'<rect x="{x - 7}" y="{by + 3}" width="5" height="20" rx="2" fill="#fff" opacity=".25"/>')
    for i in range(12):
        led(d, px0 + i * step + pw - 4, y1 + 4, GREEN if i % 3 else AMBER, dur=1.3 + (i % 5) * .4, delay=i * .37, r=2.4)
    write(d)
    return 3


def build_log(u0: int) -> int:
    h = U
    d = Doc("70-log", h, "Log: AI Developer Intern at ABB AI Centre (July to October 2026). Winner, ABB Accelerator Student Hackathon 2026. "
                         "Runner-up, TechSprint 2026. Runner-up, AIESEC Youth Speak 2025. B.Tech CSE (AI & ML), rank 8 of 270.", u0)
    f = FINISHES["black"]
    rails(d, 0, h)
    faceplate(d, 0, h, f, seed=71)
    dymo(d, CONTENT_X, 30, "LOG", 26, "white")
    lx, ly, lw, lh = 210, 18, 700, 60
    lcd_frame(d, lx, ly, lw, lh, "clip-log")
    msg = ("ABB AI CENTRE · AI DEVELOPER INTERN · JUL-OCT 2026   ///   WINNER · ABB ACCELERATOR HACKATHON 2026 · "
           "1ST OF 1,600+ TEAMS   ///   RUNNER-UP · TECHSPRINT 2026   ///   RUNNER-UP · AIESEC YOUTH SPEAK 2025   ///   "
           "B.TECH CSE (AI & ML) · RANK 8/270 · GPA 8.98   ///   AWS · DATABRICKS · NVIDIA CERTIFIED   ///   ")
    size = 30
    tw = FACES["lcd"].width(msg, size)
    d.css.append(f"@keyframes tick{{to{{transform:translateX(-{tw:.1f}px)}}}}")
    d.add(f'<g clip-path="url(#clip-log)"><g style="animation:tick {tw / 70:.1f}s linear infinite" filter="url(#glow)">'
          f'{d.text(lx + 12, ly + 40, msg, "lcd", size, AMBER)}{d.text(lx + 12 + tw, ly + 40, msg, "lcd", size, AMBER)}</g></g>')
    lcd_overlay(d, lx, ly, lw, lh)
    led(d, 934 - 14, 48, GREEN, anim="breathe", dur=2.0)
    write(d)
    return 1


def build_base(u0: int) -> None:
    h = 74
    d = Doc("99-base", h, "Megatron: single-node k3s home server, Hyderabad.", u0)
    d.add(f'<ellipse cx="{W / 2}" cy="{h - 8}" rx="{W / 2 - 20}" ry="7" fill="#000" opacity=".28" filter="url(#halo)"/>'
          f'<rect x="0" y="0" width="{W}" height="30" fill="#0c0d0e"/>'
          f'<rect x="0" y="0" width="{W}" height="2" fill="#000"/>'
          f'<rect x="0" y="28" width="{W}" height="2" fill="#2a2c30"/>')
    d.add(d.text(W / 2, 20, "MEGATRON  ·  SINGLE-NODE k3s  ·  HYDERABAD, IN", "mono", 12, "#7d828a", anchor="middle", ls=2.5))
    for x in (40, W - 40):
        d.add(f'<rect x="{x - 14}" y="30" width="28" height="14" fill="#1a1b1d"/>'
              f'<circle cx="{x}" cy="54" r="12" fill="#111" stroke="#2c2e32" stroke-width="3"/>'
              f'<circle cx="{x}" cy="54" r="3" fill="#55595f"/>')
    write(d)


def main() -> None:
    u = build_top()
    for build in (build_orbit, build_threatlock, build_countershift, build_noisecut, build_cachet, build_patch, build_log):
        u += build(u)
    build_base(u)


if __name__ == "__main__":
    main()
