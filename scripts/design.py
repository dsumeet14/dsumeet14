"""Design tokens and a tiny SVG toolkit for the profile README assets.

Every SVG embeds its own font subset (base64 WOFF2), so the type renders the
same on every OS and the layout math below (exact glyph advances from
fontTools) holds wherever the image is shown.
"""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(__file__).resolve().parent / "fonts"
ASSETS = ROOT / "assets"

# --------------------------------------------------------------------------
# Tokens
# --------------------------------------------------------------------------

THEMES = {
    "dark": dict(
        panel="#0c1110",
        raised="#111816",
        sunken="#0a0e0d",
        line="#1d2724",
        line2="#2b3833",
        dot="#ffffff",
        dot_op=0.09,
        text="#e9f0ed",
        text2="#a5b3ae",
        text3="#7a8984",
        accent="#00ffc6",       # graphics + accent text
        accent_text="#00ffc6",
        accent_ink="#03201a",   # text on an accent fill
        glow_op=0.11,
        # code syntax (about card)
        code_kw="#8fb3ff",
        code_str="#7dffd9",
        code_num="#ffcf70",
        code_prop="#e9f0ed",
        code_punct="#7a8984",
        code_comment="#6c7a75",
    ),
    "light": dict(
        panel="#f7f9f8",
        raised="#ffffff",
        sunken="#eff3f1",
        line="#dfe6e3",
        line2="#c9d3cf",
        dot="#0b1a16",
        dot_op=0.09,
        text="#0b1512",
        text2="#45534e",
        text3="#5f6d68",
        accent="#00a37a",
        accent_text="#007a5c",
        accent_ink="#ffffff",
        glow_op=0.10,
        code_kw="#2f55c4",
        code_str="#007a5c",
        code_num="#9a5800",
        code_prop="#0b1512",
        code_punct="#5f6d68",
        code_comment="#6a7873",
    ),
}

FONTS = {
    "sans": "InstrumentSans-Regular.woff2",
    "sans5": "InstrumentSans-Medium.woff2",
    "sans6": "InstrumentSans-SemiBold.woff2",
    "mono": "IBMPlexMono-Regular.woff2",
    "mono5": "IBMPlexMono-Medium.woff2",
}
FALLBACK = {
    "sans": "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif",
    "mono": "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace",
}

_font_cache: dict[str, TTFont] = {}


def _font(key: str) -> TTFont:
    if key not in _font_cache:
        _font_cache[key] = TTFont(FONT_DIR / FONTS[key])
    return _font_cache[key]


def measure(s: str, font: str, size: float, tracking: float = 0.0) -> float:
    """Advance width of `s` in px. `tracking` is in em, like CSS letter-spacing."""
    f = _font(font)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm
    width = 0
    for ch in s:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        width += hmtx[g][0]
    return width * size / upm + tracking * size * len(s)


def wrap(s: str, font: str, size: float, max_w: float) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if measure(trial, font, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _subset_b64(key: str, chars: set[str]) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt", "tnum", "case"]
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    opts.notdef_outline = True
    font = TTFont(FONT_DIR / FONTS[key], recalcTimestamp=False)
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(chars)) + " ")
    sub.subset(font)
    # A subset is a modified version under the OFL: give it its own name so it
    # never claims a reserved font name.
    name = font["name"]
    fam = f"ReadmeSubset{key.title()}"
    for rec in list(name.names):
        if rec.nameID in (1, 3, 4, 6, 16, 17):
            name.setName(fam if rec.nameID != 6 else fam.replace(" ", ""), rec.nameID,
                         rec.platformID, rec.platEncID, rec.langID)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


# --------------------------------------------------------------------------
# SVG builder
# --------------------------------------------------------------------------


@dataclass
class Svg:
    w: float
    h: float
    title: str
    theme: str = "dark"
    body: list[str] = field(default_factory=list)
    defs: list[str] = field(default_factory=list)
    css: list[str] = field(default_factory=list)
    used: dict[str, set[str]] = field(default_factory=dict)

    @property
    def t(self) -> dict:
        return THEMES[self.theme]

    def add(self, s: str) -> None:
        self.body.append(s)

    def text(self, x, y, s, font="sans", size=14, fill=None, anchor="start",
             tracking=0.0, cls="", extra="") -> float:
        """Draw text and return its advance width."""
        self.used.setdefault(font, set()).update(s)
        fill = fill or self.t["text"]
        ls = f' letter-spacing="{tracking * size:.2f}"' if tracking else ""
        an = f' text-anchor="{anchor}"' if anchor != "start" else ""
        c = f' class="f-{font} {cls}"'.replace(" \"", "\"")
        self.add(f'<text x="{x:.1f}" y="{y:.1f}"{c} font-size="{size}" fill="{fill}"'
                 f'{ls}{an}{extra}>{escape(s, quote=False)}</text>')
        return measure(s, font, size, tracking)

    def rich(self, x, y, tokens, font="mono", size=13.5, extra="") -> float:
        """One line of mixed-colour text, e.g. syntax-highlighted code.

        `tokens` is a list of (text, colour) pairs drawn as <tspan>s; spaces are
        preserved. Returns the advance width of the whole line.
        """
        spans, total = [], ""
        for txt, colour in tokens:
            self.used.setdefault(font, set()).update(txt)
            spans.append(f'<tspan fill="{colour}">{escape(txt, quote=False)}</tspan>')
            total += txt
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="f-{font}" font-size="{size}" '
                 f'xml:space="preserve" style="white-space:pre"{extra}>{"".join(spans)}</text>')
        return measure(total, font, size)

    def rise(self, delay: float, dur: float = 0.7, dy: float = 10) -> str:
        """Class name for a one-shot fade-up on load, starting after `delay` seconds.

        Wrap elements in <g class="..."> to use it. With reduced motion the
        animation is dropped and the element simply shows in its final state.
        """
        key = f"rise-{int(delay * 1000)}-{int(dur * 1000)}-{int(dy)}"
        rule = (f"@keyframes {key}{{from{{opacity:0;transform:translateY({dy}px)}}to{{opacity:1;transform:none}}}}"
                f".{key}{{animation:{key} {dur}s cubic-bezier(.2,.7,.2,1) {delay}s both}}")
        if rule not in self.css:
            self.css.append(rule)
        return key

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, sw=1, extra=""):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'rx="{rx}" fill="{fill}"{st}{extra}/>')

    def panel(self, rx=14, fill=None, stroke=None):
        """Card background, inset half a pixel so the 1px border stays crisp."""
        self.rect(0.5, 0.5, self.w - 1, self.h - 1, rx=rx, fill=fill or self.t["panel"],
                  stroke=stroke or self.t["line"])

    def render(self) -> str:
        faces = []
        for key, chars in sorted(self.used.items()):
            b64 = _subset_b64(key, chars)
            weight = {"5": 500, "6": 600}.get(key[-1], 400)
            faces.append(f"@font-face{{font-family:'sd-{key}';font-weight:{weight};"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
            kind = "mono" if key.startswith("mono") else "sans"
            # weight matches the face, so a blocked font falls back to the right weight
            faces.append(f".f-{key}{{font-family:'sd-{key}',{FALLBACK[kind]};font-weight:{weight}}}")
        style = "\n".join(faces + self.css + [
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"
        ])
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        title = escape(self.title)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:g}" height="{self.h:g}" '
            f'viewBox="0 0 {self.w:g} {self.h:g}" role="img" aria-label="{title}">\n'
            f"<title>{title}</title>\n{defs}\n<style>\n{style}\n</style>\n"
            + "\n".join(self.body) + "\n</svg>\n"
        )

    def save(self, name: str) -> Path:
        ASSETS.mkdir(exist_ok=True)
        path = ASSETS / f"{name}-{self.theme}.svg"
        path.write_text(self.render(), encoding="utf-8")
        return path


# --------------------------------------------------------------------------
# Shared pieces
# --------------------------------------------------------------------------


def dot_grid(svg: Svg, id_: str, step=22, fade_cx=0.85, fade_cy=0.0, fade_r=0.95):
    """Engineering-paper dot grid that fades out from one corner."""
    t = svg.t
    svg.defs.append(
        f'<pattern id="{id_}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="{step / 2}" cy="{step / 2}" r="1" fill="{t["dot"]}" fill-opacity="{t["dot_op"]}"/></pattern>'
        f'<radialGradient id="{id_}-fade" cx="{fade_cx}" cy="{fade_cy}" r="{fade_r}">'
        f'<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<mask id="{id_}-mask"><rect width="{svg.w}" height="{svg.h}" fill="url(#{id_}-fade)"/></mask>'
    )
    svg.add(f'<rect x="1" y="1" width="{svg.w - 2}" height="{svg.h - 2}" rx="13" '
            f'fill="url(#{id_})" mask="url(#{id_}-mask)"/>')


def crop_marks(svg: Svg, inset=16, size=9):
    c = svg.t["line2"]
    w, h = svg.w, svg.h
    pts = [(inset, inset, 1, 1), (w - inset, inset, -1, 1),
           (inset, h - inset, 1, -1), (w - inset, h - inset, -1, -1)]
    for x, y, dx, dy in pts:
        svg.add(f'<path d="M{x} {y + dy * size}V{y}H{x + dx * size}" fill="none" '
                f'stroke="{c}" stroke-width="1"/>')


def chip(svg: Svg, x, y, label, font="mono", size=11.5, h=26, pad=10, fill=None,
         stroke=None, color=None) -> float:
    t = svg.t
    w = measure(label, font, size) + pad * 2
    svg.rect(x, y, w, h, rx=6, fill=fill or t["sunken"], stroke=stroke or t["line2"])
    svg.text(x + pad, y + h / 2 + size * 0.36, label, font=font, size=size,
             fill=color or t["text2"])
    return w


def live_dot(svg: Svg, cx, cy, r=3.5):
    a = svg.t["accent"]
    svg.css.append(
        "@keyframes ping{0%{transform:scale(1);opacity:.55}80%,100%{transform:scale(3.2);opacity:0}}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.4s cubic-bezier(0,0,.2,1) infinite}"
    )
    svg.add(f'<circle class="ping" cx="{cx}" cy="{cy}" r="{r}" fill="{a}"/>')
    svg.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{a}"/>')
