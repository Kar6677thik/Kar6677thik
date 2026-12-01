"""Builds the profile artwork in ../assets/ (a light and a dark version of each file).

The images have transparent backgrounds and use GitHub's own light and dark palettes, so
they sit on the page like text. Fonts (IBM Plex, SIL Open Font License) are subset to the
glyphs each file uses and embedded, because GitHub's image proxy blocks external fonts.

    python design/build.py
"""
from __future__ import annotations

import base64
import io
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"
OUT = ROOT.parent / "assets"
W = 1000

FONT_FILES = {"sans": "IBMPlexSans-Regular.ttf", "semi": "IBMPlexSans-SemiBold.ttf", "mono": "IBMPlexMono-Regular.ttf"}


class Face:
    def __init__(self, key: str) -> None:
        self.path = FONT_DIR / FONT_FILES[key]
        font = TTFont(self.path)
        self.upm = font["head"].unitsPerEm
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"].metrics

    def width(self, text: str, size: float, spacing: float = 0.0) -> float:
        adv = sum(self.hmtx[self.cmap[ord(c)]][0] for c in text)
        return adv * size / self.upm + spacing * max(len(text) - 1, 0)

    def check(self, text: str) -> None:
        missing = {c for c in text if ord(c) not in self.cmap}
        if missing:
            raise ValueError(f"{self.path.name} lacks {missing}")

    def embed(self, chars: set[str]) -> str:
        font = TTFont(self.path)
        opts = subset.Options()
        opts.layout_features = ["kern", "liga", "tnum"]
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars | {" "})))
        sub.subset(font)
        font.flavor = "woff2"
        buf = io.BytesIO()
        font.save(buf)
        return base64.b64encode(buf.getvalue()).decode()


FACES = {k: Face(k) for k in FONT_FILES}


@dataclass(frozen=True)
class Theme:
    name: str
    ink: str
    muted: str
    faint: str
    rule: str
    accent: str
    live: str


# GitHub Primer colours, so the artwork matches the page around it.
THEMES = [
    Theme("light", ink="#1f2328", muted="#59636e", faint="#818b98", rule="#d1d9e0", accent="#0969da", live="#1a7f37"),
    Theme("dark", ink="#f0f6fc", muted="#9198a1", faint="#656c76", rule="#3d444d", accent="#4493f8", live="#3fb950"),
]


@dataclass
class Svg:
    h: int
    label: str
    parts: list[str] = field(default_factory=list)
    used: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    css: str = ""

    def text(self, x: float, y: float, s: str, face: str, size: float, fill: str, *,
             anchor: str = "start", ls: float = 0, weight_class: str = "") -> None:
        FACES[face].check(s)
        self.used[face].update(s)
        spacing = f' letter-spacing="{ls}"' if ls else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{face}" font-size="{size}" fill="{fill}" '
                          f'text-anchor="{anchor}"{spacing}>{escape(s)}</text>')

    def rule(self, y: float, color: str, x0: float = 0, x1: float = W) -> None:
        self.parts.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="1" fill="{color}"/>')

    def render(self) -> str:
        faces = "".join(
            f"@font-face{{font-family:p-{k};src:url(data:font/woff2;base64,{FACES[k].embed(c)}) format('woff2')}}"
            for k, c in sorted(self.used.items()))
        css = (f"{faces}.sans{{font-family:p-sans}}.semi{{font-family:p-semi}}.mono{{font-family:p-mono}}"
               "text{font-feature-settings:'tnum'}" + self.css)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
                f'role="img" aria-label="{escape(self.label)}"><title>{escape(self.label)}</title>'
                f'<style>{css}</style>{"".join(self.parts)}</svg>')


def wrap(text: str, face: str, size: float, maxw: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if FACES[face].width(trial, size) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


def save(name: str, build) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for t in THEMES:
        svg = build(t)
        path = OUT / f"{name}-{t.name}.svg"
        path.write_text(svg.render(), encoding="utf-8")
        print(f"{path.name:28} {path.stat().st_size / 1024:5.1f} KB")


# ---------------------------------------------------------------- header

def header(t: Theme) -> Svg:
    s = Svg(236, "Karthik Reddy Surkanti. Backend, platform and AI infrastructure engineer, Hyderabad. "
                 "Open to SDE roles in 2027. Previously AI Developer Intern at ABB AI Centre. B.Tech CSE (AI & ML), IARE.")
    s.text(0, 62, "Karthik Reddy Surkanti", "semi", 54, t.ink, ls=-0.6)
    s.text(1, 104, "Backend, platform and AI infrastructure engineer", "sans", 23, t.muted)
    s.text(W, 104, "Hyderabad, India", "sans", 23, t.muted, anchor="end")
    s.rule(138, t.rule)
    cols = [
        ("STATUS", "Open to SDE roles, 2027", "Internships from January 2027"),
        ("PREVIOUSLY", "AI Developer Intern, ABB", "AI Centre · July to October 2026"),
        ("EDUCATION", "B.Tech CSE (AI & ML), IARE", "Rank 8 of 270 · Graduating 2027"),
    ]
    for i, (label, value, note) in enumerate(cols):
        x = i * 345
        s.text(x, 176, label, "mono", 13, t.faint, ls=1.6)
        dx = 0
        if i == 0:
            s.css += "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
            s.parts.append(f'<circle cx="{x + 5}" cy="{203}" r="5" fill="{t.live}" style="animation:pulse 2.4s ease-in-out infinite"/>')
            dx = 18
        s.text(x + dx, 209, value, "semi", 19, t.ink)
        s.text(x, 232, note, "sans", 15, t.muted)
    return s


# ---------------------------------------------------------------- project rows

@dataclass(frozen=True)
class Project:
    slug: str
    index: str
    name: str
    blurb: str
    stack: str
    figure: str
    caption: str
    detail: str


PROJECTS = [
    Project("orbit", "01", "Orbit",
            "Self-hosted platform on k3s: a least-privilege Kubernetes console, an app catalog enforced by "
            "admission policy with digest-pinned releases, an OAuth 2.1 server on OpenIddict and an MCP gateway "
            "federating 110+ tools behind one sign-in.",
            ".NET 10 · OpenIddict · TypeScript · k3s · Tailscale",
            "10+", "live services on a platform I run", "29/30 first-tool accuracy at 39% of the context"),
    Project("threatlock", "02", "ThreatLock",
            "Account-takeover detection and automatic response. Five detectors and per-organisation versioned "
            "policies decide when to revoke an attacker's sessions; the responder is crash-safe through leased jobs.",
            ".NET 10 · React · PostgreSQL · Redis Streams",
            "199 ms", "p95 to revoke attacker sessions", "VPN users wrongly signed out: 499/500 → 0"),
    Project("countershift", "03", "CounterShift",
            "Time-windowed fraud counters that migrate their own storage from PostgreSQL to Redis under live load, "
            "using dual writes, shadow reads and hashed split rollouts.",
            "ASP.NET Core · PostgreSQL · Redis · OpenTelemetry",
            "0 failed", "of 371,832 requests during the migration", "Increments kept under contention: 50,000/50,000"),
    Project("noisecut", "04", "NoiseCut",
            "Real-time alerting for food-delivery order events. Event-time watermarks and atomic state-plus-offset "
            "checkpoints keep alerts correct through crashes and late events.",
            ".NET 10 · Redpanda (Kafka) · PostgreSQL · k3s",
            "1,164 → 4", "notifications in an 8-restaurant alert storm", "21/21 incidents, 0 duplicates over 20 crashes"),
    Project("cachet", "05", "Cachet",
            "Routes each LLM request to the replica most likely to hold its prompt prefix in KV cache, while "
            "balancing load across replicas of unequal speed. Inspired by Google's GKE Inference Gateway.",
            "Python · asyncio · llama.cpp · Prometheus · k3s",
            "Building", "milestone 0 of 6, no results yet", "Prefix-aware routing with admission control"),
]

LEFT_W = 560


def project_row(p: Project, last: bool):
    def build(t: Theme) -> Svg:
        lines = wrap(p.blurb, "sans", 17, LEFT_W)
        h = max(82 + len(lines) * 26 + 40, 172)
        s = Svg(h + (1 if last else 0), f"{p.name}. {p.blurb} {p.figure} {p.caption}. {p.detail}. Stack: {p.stack}.")
        s.rule(0, t.rule)
        s.text(0, 46, p.index, "mono", 14, t.accent, ls=1)
        s.text(44, 48, p.name, "semi", 27, t.ink, ls=-0.2)
        nx = 44 + FACES["semi"].width(p.name, 27) + 10
        s.text(nx, 47, "↗", "sans", 18, t.faint)
        y = 82
        for line in lines:
            s.text(44, y, line, "sans", 17, t.muted)
            y += 26
        s.text(44, y + 14, p.stack, "mono", 14, t.faint)
        fx = W
        building = p.figure == "Building"
        s.text(fx, 62, p.figure, "semi", 34 if building else 42, t.ink, anchor="end", ls=-0.8)
        s.text(fx, 92, p.caption, "sans", 16, t.muted, anchor="end")
        s.rule(112, t.rule, x0=640, x1=W)
        s.text(fx, 138, p.detail, "sans", 15, t.muted, anchor="end")
        if last:
            s.rule(h, t.rule)
        return s
    return build


def main() -> None:
    save("header", header)
    for i, p in enumerate(PROJECTS):
        save(f"project-{p.index}-{p.slug}", project_row(p, last=p.index in ("04", "05")))


if __name__ == "__main__":
    main()
