"""About-me card: a small code-editor window with a typed-out profile object.

    from card_about import about
    about("dark").save("about")   # -> assets/about-dark.svg
"""

from __future__ import annotations

import re

from design import Svg, measure

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

FILENAME = "sumeet.ts"
PATH = "~/dsumeet14"
CODE = [
    "// Sumeet Dube, software engineer in Mumbai",
    "export const sumeet = {",
    '  role: "Tech Lead @ Parkomate Solutions", // first software hire',
    "  team: 6, // developers I lead",
    '  shipped: ["PMS", "Valet", "Sahay", "Parkomate website + CMS"],',
    '  stack: ["TypeScript", "NestJS", "Flutter", "React", "MySQL"],',
    '  previously: ["Welco Systems", "VibeByte Media", "DRDL, DRDO"],',
    '  education: "B.Tech CS (AI & ML), CGPA 9.26",',
    "  papers: 2, // published ML research",
    '  openSource: ["medusa", "home-assistant", "vendure",',
    '               "canvas-kit", "wayfinder", "librephotos"],',
    '  openTo: ["paid open source", "contract work"],',
    "} satisfies Developer;",
]
ALT = ("About Sumeet Dube: software engineer in Mumbai and Tech Lead at Parkomate Solutions "
       "(first software hire), leading a team of 6 developers. Shipped PMS, Valet, Sahay and "
       "the Parkomate website and CMS with TypeScript, NestJS, Flutter, React and MySQL. Previously "
       "interned at Welco Systems, VibeByte Media and DRDL, DRDO. B.Tech in Computer Science "
       "(AI & ML), CGPA 9.26, with 2 published ML papers. Contributes to medusa, home-assistant, "
       "vendure, canvas-kit, wayfinder and librephotos. Open to paid open source and contract work.")

# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------

W = 860
BAR = 44          # title bar height
STATUS = 28       # status bar height
CODE_X = 66       # where code starts
GUTTER_X = 42     # right edge of the line numbers
TOP = BAR + 32    # first baseline
LH = 25           # line height
SIZE = 13.5       # code font size

KEYWORDS = {"export", "const", "satisfies"}
TYPES = {"Developer"}
TOKEN = re.compile(r'(//.*$)|("[^"]*")|(\b\d+\b)|([A-Za-z_]\w*)(?=\s*:)|([A-Za-z_]\w*)|(\s+)|(.)')


def tokenize(line: str, t: dict) -> list[tuple[str, str]]:
    out = []
    for m in TOKEN.finditer(line):
        comment, string, number, key, ident, space, punct = m.groups()
        if comment:
            out.append((comment, t["code_comment"]))
        elif string:
            out.append((string, t["code_str"]))
        elif number:
            out.append((number, t["code_num"]))
        elif key:
            out.append((key, t["code_prop"]))
        elif ident:
            colour = (t["code_kw"] if ident in KEYWORDS else
                      t["code_num"] if ident in TYPES else t["code_prop"])
            out.append((ident, colour))
        elif space:
            out.append((space, t["code_punct"]))
        else:
            out.append((punct, t["code_punct"]))
    return out


def _bar_path(y0: float, y1: float, top: bool) -> str:
    """A strip that follows the card's 14px rounded corners at the top or bottom."""
    r, x0, x1 = 13.5, 0.5, W - 0.5
    if top:
        return (f"M{x0 + r} {y0}H{x1 - r}A{r} {r} 0 0 1 {x1} {y0 + r}V{y1}H{x0}V{y0 + r}"
                f"A{r} {r} 0 0 1 {x0 + r} {y0}Z")
    return (f"M{x0} {y0}H{x1}V{y1 - r}A{r} {r} 0 0 1 {x1 - r} {y1}H{x0 + r}"
            f"A{r} {r} 0 0 1 {x0} {y1 - r}Z")


def about(theme: str) -> Svg:
    n_lines = len(CODE) + 1                      # + the empty line the caret ends on
    code_bottom = TOP + (n_lines - 1) * LH + 18
    h = code_bottom + STATUS
    s = Svg(W, h, ALT, theme)
    t = s.t
    s.panel()

    # ---- title bar with one active tab
    s.add(f'<path d="{_bar_path(0.5, BAR, True)}" fill="{t["sunken"]}"/>')
    tab_x, tab_y = 14, 9
    name_w = measure(FILENAME, "mono", 12.5)
    tab_w = 14 + 20 + 10 + name_w + 16 + 10 + 12
    s.add(f'<line x1="0.5" y1="{BAR + 0.5}" x2="{W - 0.5}" y2="{BAR + 0.5}" stroke="{t["line"]}"/>')
    s.add(f'<path d="M{tab_x} {BAR + 1}V{tab_y + 7}a7 7 0 0 1 7-7H{tab_x + tab_w - 7}a7 7 0 0 1 7 7V{BAR + 1}Z" '
          f'fill="{t["panel"]}" stroke="{t["line"]}"/>')
    s.add(f'<rect x="{tab_x + 1}" y="{BAR}" width="{tab_w - 2}" height="2" fill="{t["panel"]}"/>')
    s.add(f'<line x1="{tab_x + 7}" y1="{tab_y + 0.5}" x2="{tab_x + tab_w - 7}" y2="{tab_y + 0.5}" '
          f'stroke="{t["accent"]}" stroke-width="2"/>')
    bx = tab_x + 14
    s.rect(bx, 20, 20, 14, rx=3, fill=t["code_kw"])
    s.text(bx + 10, 30.4, "TS", font="mono5", size=8.5, fill=t["panel"], anchor="middle")
    s.text(bx + 30, 31.5, FILENAME, font="mono", size=12.5, fill=t["text"])
    cx = bx + 30 + name_w + 14
    s.add(f'<path d="M{cx} 23.5l7 7m0-7l-7 7" stroke="{t["text3"]}" stroke-width="1.3" '
          f'stroke-linecap="round"/>')
    s.text(W - 22, 31.5, PATH, font="mono", size=12, fill=t["text3"], anchor="end")

    # ---- timing: each line types out, then the next one starts
    start, timings = 0.35, []
    for line in CODE:
        dur = 0.05 + 0.0028 * len(line)
        timings.append((start, dur))
        start += dur + 0.04
    reveal_end = start
    last_y = TOP + (n_lines - 1) * LH

    s.css.append("@keyframes type{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                 "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}")

    # ---- active-line band + caret, both following the typing
    pct = lambda sec: f"{100 * sec / (reveal_end + 0.1):.2f}%"
    band, caret = [], []
    for i, (line, (st, du)) in enumerate(zip(CODE, timings)):
        y = TOP + i * LH
        indent = measure(line[: len(line) - len(line.lstrip())], "mono", SIZE)
        xs, xe = CODE_X + indent, CODE_X + measure(line, "mono", SIZE) + 2
        band.append(f"{pct(st)}{{transform:translateY({y - TOP}px)}}")
        caret.append(f"{pct(st)}{{transform:translate({xs}px,{y}px)}}"
                     f"{pct(st + du)}{{transform:translate({xe}px,{y}px)}}")
    band.append(f"{pct(reveal_end)},100%{{transform:translateY({last_y - TOP}px)}}")
    caret.append(f"{pct(reveal_end)},100%{{transform:translate({CODE_X}px,{last_y}px)}}")
    first = TOP
    s.css.append(
        f"@keyframes band{{0%{{transform:translateY(0px)}}{''.join(band)}}}"
        f".band{{animation:band {reveal_end + 0.1:.2f}s step-end both}}"
        f"@keyframes caret{{0%{{transform:translate({CODE_X}px,{first}px)}}{''.join(caret)}}}"
        f".caret{{animation:caret {reveal_end + 0.1:.2f}s linear both}}"
        f".blink{{animation:blink 1.1s step-end {reveal_end + 0.1:.2f}s infinite}}"
    )
    s.add(f'<g class="band" transform="translate(0 {last_y - TOP})">'
          f'<rect x="1" y="{TOP - 17}" width="{W - 2}" height="{LH}" fill="{t["accent"]}" '
          f'fill-opacity=".055"/></g>')

    # ---- code lines
    max_w = W - CODE_X - 24
    for i, (line, (st, du)) in enumerate(zip(CODE, timings)):
        y = TOP + i * LH
        lw = measure(line, "mono", SIZE)
        assert lw <= max_w, (line, lw, max_w)
        s.add(f'<g class="{s.rise(st, 0.12, 0)}">')
        s.text(GUTTER_X, y, str(i + 1), font="mono", size=12, fill=t["text3"], anchor="end",
               extra=' fill-opacity=".75"')
        s.add("</g>")
        s.defs.append(f'<clipPath id="ln{i}"><rect x="{CODE_X - 2}" y="{y - 18}" '
                      f'width="{lw + 12}" height="{LH}" style="transform-box:fill-box;'
                      f'transform-origin:left center;animation:type {du:.2f}s '
                      # jump-start: Chrome can leave a clip one step short with jump-end
                      f'steps({max(1, len(line))},jump-start) {st:.2f}s both"/></clipPath>')
        s.add(f'<g clip-path="url(#ln{i})">')
        s.rich(CODE_X, y, tokenize(line, t), font="mono", size=SIZE)
        s.add("</g>")
    s.add(f'<g class="{s.rise(reveal_end, 0.12, 0)}">')
    s.text(GUTTER_X, last_y, str(n_lines), font="mono", size=12, fill=t["text"], anchor="end")
    s.add("</g>")

    # ---- minimap: the same lines in miniature, revealed with the typing
    mm_x, mm_w, mm_y = W - 70, 50, TOP - 14
    scale = mm_w / max(measure(line, "mono", SIZE) for line in CODE)
    s.rect(mm_x - 6, mm_y - 6, mm_w + 12, len(CODE) * 5 + 10, rx=4, fill=t["text3"],
           extra=' fill-opacity=".07"')
    for i, (line, (st, du)) in enumerate(zip(CODE, timings)):
        x = mm_x
        s.add(f'<g class="{s.rise(st + du, 0.15, 0)}">')
        for txt, colour in tokenize(line, t):
            w = measure(txt, "mono", SIZE) * scale
            if txt.strip():
                s.rect(x, mm_y + i * 5, max(w - 0.6, 0.6), 2.2, rx=1, fill=colour,
                       extra=' fill-opacity=".55"')
            x += w
        s.add("</g>")

    s.add(f'<g class="caret" transform="translate({CODE_X} {last_y})">'
          f'<rect class="blink" x="0" y="-15" width="2" height="19" fill="{t["accent"]}"/></g>')

    # ---- status bar
    s.add(f'<path d="{_bar_path(code_bottom, h - 0.5, False)}" fill="{t["sunken"]}"/>')
    s.add(f'<line x1="0.5" y1="{code_bottom + 0.5}" x2="{W - 0.5}" y2="{code_bottom + 0.5}" stroke="{t["line"]}"/>')
    sy = code_bottom + 18.5
    s.add(f'<g transform="translate(20 {code_bottom + 8})" fill="none" stroke="{t["text3"]}" '
          f'stroke-width="1.2" stroke-linecap="round"><circle cx="3" cy="2.5" r="1.8"/>'
          f'<circle cx="3" cy="10.5" r="1.8"/><circle cx="10" cy="4.5" r="1.8"/>'
          f'<path d="M3 4.3v4.4M10 6.3c0 2.2-3 2.4-5.4 3.2"/></g>')
    s.text(36, sy, "main", font="mono", size=11, fill=t["text3"])
    s.text(36 + measure("main", "mono", 11) + 18, sy, "TypeScript", font="mono", size=11,
           fill=t["text3"])
    s.text(W - 20, sy, f"Ln {n_lines}, Col 1 \u00b7 UTF-8 \u00b7 LF", font="mono", size=11,
           fill=t["text3"], anchor="end")
    return s


if __name__ == "__main__":
    for theme in ("dark", "light"):
        print("wrote", about(theme).save("about"))
