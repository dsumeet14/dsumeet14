"""Parkomate card: leadership, team and the products I've built there."""

from __future__ import annotations

from design import Svg, dot_grid, measure, wrap

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

EYEBROW = "PARKOMATE SOLUTIONS · SINCE JUN 2025"
TITLE = "Founding engineer, now Tech Lead"
TEAM_SIZE = 6
TEAM_LABEL = f"team of {TEAM_SIZE} developers"

DUTIES = [
    ("bulb", "Ideating new products"),
    ("org", "Setting up the dev wing's structure and workflows"),
    ("grid", "Building internal tools and products"),
]

VALET = dict(
    name="Valet",
    tag="STARTED IT",
    desc="A multi-module valet system for operators, drivers and managers. "
         "I designed the architecture and built the first versions.",
    facts=["Operator · driver · manager", "ANPR + payments", "Multi-site"],
    # (layer, v1, now); a changed layer is highlighted
    evolution=[("APP", "Flutter", "Flutter"), ("API", "Node.js", "NestJS · TS"),
               ("DB", "MySQL", "MySQL")],
)

PRODUCTS = [
    dict(name="PMS", tag="CREATED",
         desc="Multi-tenant parking platform, handling 1,000+ vehicles a day.",
         stack=[("APP", ["Flutter"]), ("WEB", ["React"]), ("API", ["Node \u00b7 TS"]), ("DB", ["MySQL"])]),
    dict(name="Sahay", tag="CREATED",
         desc="A QR code that reaches the owner through a masked WebRTC call.",
         stack=[("APP", ["React Native", "WebRTC"]), ("WEB", ["React"]), ("API", ["Node \u00b7 TS"]), ("DB", ["MySQL"])]),
    dict(name="Parkomate website", tag="CREATED",
         desc="The company site, with a dedicated CMS and admin panel.",
         stack=[("WEB", ["Next.js", "React"]), ("ADMIN", ["CMS", "Admin panel"]), ("API", ["Node \u00b7 TS"]),
                ("DB", ["MySQL"])]),
]

W = 860
PAD = 32

ICONS = {
    "bulb": '<path d="M8 1.5a4.5 4.5 0 0 0-2.6 8.2c.5.4.8.9.8 1.5v.8h3.6v-.8c0-.6.3-1.1.8-1.5A4.5 4.5 0 0 0 8 1.5Z"/>'
            '<path d="M6.3 14.5h3.4"/>',
    "org": '<rect x="5.5" y="1.5" width="5" height="3.5" rx="1"/><path d="M8 5v3M3.5 8h9M3.5 8v2.5M12.5 8v2.5"/>'
           '<rect x="1" y="10.5" width="5" height="4" rx="1"/><rect x="10" y="10.5" width="5" height="4" rx="1"/>',
    "grid": '<rect x="1.5" y="1.5" width="5" height="5" rx="1"/><rect x="9.5" y="1.5" width="5" height="5" rx="1"/>'
            '<rect x="1.5" y="9.5" width="5" height="5" rx="1"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/>',
}


def _pill(s: Svg, x, y, label, *, font="sans5", size=12.5, h=24, pad=9, color=None, fill=None,
          stroke=None, dash=False) -> float:
    """A chip like design.chip, plus an optional dashed (superseded) border."""
    t = s.t
    w = measure(label, font, size) + pad * 2
    d = ' stroke-dasharray="3 2.5"' if dash else ""
    s.rect(x, y, w, h, rx=6, fill=fill or t["panel"], stroke=stroke or t["line2"], extra=d)
    s.text(x + pad, y + h / 2 + size * 0.36, label, font=font, size=size, fill=color or t["text"])
    return w


def _open(s: Svg, cls: str, tx: float = 0, ty: float = 0) -> None:
    # The rise class animates `transform`, so it must not share an element with
    # a transform attribute: wrap a translated group inside the animated one.
    s.add(f'<g class="{cls}"><g transform="translate({tx:.1f} {ty:.1f})">')


def _close(s: Svg) -> None:
    s.add("</g></g>")


def _header(s: Svg) -> None:
    t = s.t
    s.rect(PAD, 38, 7, 7, fill=t["accent"])
    s.text(PAD + 16, 45.5, EYEBROW, font="mono", size=11.5, fill=t["text3"], tracking=0.14)
    s.text(PAD - 1, 82, TITLE, font="sans6", size=27, tracking=-0.015)

    # team: avatars pop in one after another, the lead (me) ringed in accent
    r, step, cy = 15, 25, 54
    x_last = W - PAD - r
    xs = [x_last - (TEAM_SIZE - 1 - i) * step for i in range(TEAM_SIZE)]
    s.css.append(
        "@keyframes pop{0%{opacity:0;transform:scale(.35)}70%{opacity:1;transform:scale(1.08)}"
        "100%{opacity:1;transform:scale(1)}}"
        ".pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.2,.7,.2,1) both}"
    )
    s.defs.append(f'<clipPath id="av"><circle cx="0" cy="0" r="{r - 1}"/></clipPath>')
    # draw right-to-left so each avatar overlaps the one after it, lead on top
    for i in reversed(range(TEAM_SIZE)):
        x = xs[i]
        lead = i == 0
        delay = 0.25 + i * 0.14
        ring = t["accent"] if lead else t["line2"]
        glyph = t["accent"] if lead else t["text3"]
        s.add(f'<g class="pop" style="animation-delay:{delay:.2f}s">'
              f'<circle cx="{x}" cy="{cy}" r="{r + 2}" fill="{t["panel"]}"/>'
              f'<circle cx="{x}" cy="{cy}" r="{r}" fill="{t["raised"]}" stroke="{ring}" stroke-width="1.3"/>'
              f'<g transform="translate({x} {cy})" clip-path="url(#av)" fill="none" stroke="{glyph}" stroke-width="1.3">'
              f'<circle cx="0" cy="-3.2" r="4.2"/><path d="M-8 12a8 7 0 0 1 16 0"/></g></g>')
    s.text(W - PAD, 92, TEAM_LABEL, font="mono", size=11.5, fill=t["text2"], anchor="end")


def _duties(s: Svg, y: float) -> float:
    t = s.t
    s.add(f'<line x1="{PAD}" y1="{y + 0.5}" x2="{W - PAD}" y2="{y + 0.5}" stroke="{t["line"]}"/>')
    colw = (W - 2 * PAD) / 3
    bottom = y
    for i, (icon, label) in enumerate(DUTIES):
        x = PAD + i * colw
        _open(s, s.rise(0.3 + i * 0.1), x, y + 22)
        s.add(f'<g fill="none" stroke="{t["accent"]}" stroke-width="1.3" stroke-linecap="round" '
              f'stroke-linejoin="round">{ICONS[icon]}</g>')
        lines = wrap(label, "sans", 14, colw - 44)
        for j, line in enumerate(lines):
            s.text(26, 12.5 + j * 20, line, font="sans", size=14, fill=t["text2"])
        _close(s)
        bottom = max(bottom, y + 22 + 12.5 + (len(lines) - 1) * 20)
    return bottom


def _valet(s: Svg, x: float, y: float, w: float) -> float:
    t = s.t
    v = VALET
    h = 164
    _open(s, s.rise(0.55), x, y)
    s.rect(0, 0, w, h, rx=12, fill=t["raised"], stroke=t["line2"])

    # left: what it is
    nw = s.text(19, 40, v["name"], font="sans6", size=23, tracking=-0.01)
    s.text(19 + nw + 14, 38.5, v["tag"], font="mono5", size=10.5, fill=t["accent_text"], tracking=0.12)
    left_w = 440
    lines = wrap(v["desc"], "sans", 14, left_w - 20)
    assert len(lines) <= 2, lines
    for j, line in enumerate(lines):
        s.text(20, 66 + j * 20, line, font="sans", size=14, fill=t["text2"])
    fx, fy = 20, 42 + 2 * 36 - 1  # centred on the evolution diagram's last row
    for fact in v["facts"]:
        fx += _pill(s, fx, fy, fact, font="sans5", size=12.5, h=26, pad=10, fill=t["sunken"],
                    stroke=t["line"], color=t["text"]) + 8
    assert fx - 8 <= left_w + 6, f"valet facts overflow: {fx}"

    # divider
    dx = left_w + 24
    s.add(f'<line x1="{dx}" y1="20" x2="{dx}" y2="{h - 20}" stroke="{t["line"]}"/>')

    # right: v1 -> now, the API layer highlighted
    rows = v["evolution"]
    lab_x = dx + 26
    v1_x = lab_x + 46
    v1_w = max(measure(r[1], "sans5", 12.5) for r in rows) + 18
    arrow_x0, arrow_x1 = v1_x + v1_w + 10, v1_x + v1_w + 52
    now_x = arrow_x1 + 10
    now_w = max(measure(r[2], "sans5", 12.5) for r in rows) + 18
    assert now_x + now_w <= w - 18, "evolution overflows the tile"
    s.text(v1_x, 30, "V1", font="mono5", size=10.5, fill=t["text3"], tracking=0.12)
    s.text(now_x, 30, "NOW", font="mono5", size=10.5, fill=t["accent_text"], tracking=0.12)
    s.css.append(
        "@keyframes flow{to{stroke-dashoffset:-14}}"
        ".flow{animation:flow 1.1s linear infinite}"
    )
    for k, (layer, old, new) in enumerate(rows):
        ry = 42 + k * 36
        changed = old != new
        s.text(lab_x, ry + 16.5, layer, font="mono", size=10.5, fill=t["text3"], tracking=0.12)
        _pill(s, v1_x, ry, old, color=t["text3"] if changed else t["text2"], fill="none",
              stroke=t["line2"], dash=changed)
        if changed:
            _pill(s, now_x, ry, new, color=t["accent_text"], fill=t["sunken"], stroke=t["accent"])
            s.add(f'<line class="flow" x1="{arrow_x0}" y1="{ry + 12}" x2="{arrow_x1 - 6}" y2="{ry + 12}" '
                  f'stroke="{t["accent"]}" stroke-width="1.4" stroke-dasharray="4 3"/>')
            s.add(f'<path d="M{arrow_x1 - 7} {ry + 8}l4.5 4-4.5 4" fill="none" stroke="{t["accent"]}" '
                  f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            _pill(s, now_x, ry, new, color=t["text2"])
            s.add(f'<line x1="{arrow_x0}" y1="{ry + 12}" x2="{arrow_x1}" y2="{ry + 12}" '
                  f'stroke="{t["line2"]}" stroke-width="1.2"/>')
    _close(s)
    return h


def _product(s: Svg, p: dict, x: float, y: float, w: float, delay: float) -> float:
    t = s.t
    h = 206
    _open(s, s.rise(delay), x, y)
    s.rect(0, 0, w, h, rx=12, fill=t["raised"], stroke=t["line2"])
    nw = s.text(17, 36, p["name"], font="sans6", size=17.5, tracking=-0.01)
    tw = measure(p["tag"], "mono5", 10, 0.12)
    assert 17 + nw + 12 + tw <= w - 17, f"{p['name']} header overflows"
    s.text(w - 17, 34.5, p["tag"], font="mono5", size=10, fill=t["accent_text"], anchor="end", tracking=0.12)
    lines = wrap(p["desc"], "sans", 13.5, w - 36)
    assert len(lines) <= 2, (p["name"], lines)
    for j, line in enumerate(lines):
        s.text(18, 60 + j * 19, line, font="sans", size=13.5, fill=t["text2"])
    s.add(f'<line x1="18" y1="94.5" x2="{w - 18}" y2="94.5" stroke="{t["line"]}"/>')
    for k, (layer, items) in enumerate(p["stack"]):
        ry = 106 + k * 24
        s.text(18, ry + 14.5, layer, font="mono", size=10, fill=t["text3"], tracking=0.12)
        cx = 62
        for item in items:
            cx += _pill(s, cx, ry, item, font="sans5", size=12, h=21, pad=8, fill=t["panel"]) + 5
        assert cx - 5 <= w - 16, f"{p['name']} {layer} overflows"
    _close(s)
    return h


def parkomate(theme: str) -> Svg:
    s = Svg(W, 10, "", theme)  # height and title set below, once layout is known
    _header(s)
    y = _duties(s, 112) + 26
    inner = W - 2 * PAD
    vh = _valet(s, PAD, y, inner)
    y += vh + 14
    gap = 14
    pw = (inner - 2 * gap) / 3
    ph = 0
    for i, p in enumerate(PRODUCTS):
        ph = _product(s, p, PAD + i * (pw + gap), y, pw, 0.7 + i * 0.1)
    s.h = round(y + ph + PAD - 4)
    s.title = (
        f"At Parkomate Solutions since June 2025: founding engineer, now Tech Lead of a team of {TEAM_SIZE} "
        "developers. I ideate new products, set up the dev wing's structure and workflows, and build internal "
        "tools. I started Valet, a multi-site valet system with operator, driver and manager apps, ANPR and "
        "payments; I designed its architecture and built the first versions (Flutter, Node.js, MySQL; now "
        "Flutter and NestJS on TypeScript with MySQL). I also created PMS, a multi-tenant parking platform "
        "handling 1,000+ vehicles a day (Flutter, React, Node TS, MySQL); Sahay, a QR code that reaches the "
        "owner through a masked WebRTC call (React Native, React, Node TS, MySQL); and the Parkomate website "
        "with a dedicated CMS and admin panel (Next.js, React, Node TS, MySQL)."
    )
    # background goes first, so prepend it now that the height is known
    body, s.body = s.body, []
    s.panel()
    dot_grid(s, "pkg", fade_cx=0.95, fade_cy=0.0, fade_r=0.55)
    s.body.extend(body)
    return s


if __name__ == "__main__":
    for theme in ("dark", "light"):
        print(parkomate(theme).save("parkomate"))
