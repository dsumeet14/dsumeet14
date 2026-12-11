"""Build the static SVG assets for the profile README.

    pip install fonttools brotli
    python scripts/build.py

All profile content lives in the CONTENT block below; edit it and re-run.
Each asset is written in a dark and a light version (assets/<name>-<theme>.svg).
"""

from __future__ import annotations

from design import Svg, THEMES, chip, crop_marks, dot_grid, live_dot, measure, wrap

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

NAME = "Sumeet Dube"
EYEBROW = "SOFTWARE DEVELOPER · MUMBAI, INDIA"
STATUS = "Leading development at Parkomate"
TAGLINE = "I own products end to end, from the first sketch to the server they run on."
PIPELINE = [
    ("01", "IDEATE", "scope the problem"),
    ("02", "ARCHITECT", "design the system"),
    ("03", "BUILD", "backend, mobile, web"),
    ("04", "SHIP", "deploy and run it"),
]

SECTIONS = {
    "now": ("01", "NOW", "Building Parkomate"),
    "work": ("02", "WORK", "Selected projects"),
    "stack": ("03", "STACK", "What I build with"),
    "activity": ("04", "ACTIVITY", "On GitHub"),
}

BUTTONS = [
    ("portfolio", "Portfolio", "globe", True),
    ("linkedin", "LinkedIn", "linkedin", False),
    ("email", "Email", "mail", False),
]

PARKOMATE = dict(
    eyebrow="MULTI-TENANT VALET MANAGEMENT PLATFORM",
    status="live across multiple sites",
    clients=[
        ("Valet app", "flutter · on-device anpr"),
        ("Admin console", "web · real-time state"),
        ("Customer view", "web · live vehicle status"),
    ],
    api=("REST API", "node.js", ["auth", "check-in", "status sync", "check-out"]),
    db=("MySQL", "tenant per site", ["site_a", "site_b", "site_c"]),
    infra=("LINUX VPS", "node.js · mysql · subdomain routing · process management"),
    metrics=[
        ("1,000+", "vehicle check-ins and check-outs per site, every day"),
        ("On-device", "number-plate recognition with ML Kit, no network needed"),
        ("Multi-site", "every location runs as its own tenant with isolated data"),
    ],
)

PROJECTS = [
    dict(
        slug="interview",
        kicker="LIVE · SELF-HOSTED",
        title="AI Interview Simulator",
        desc="An interview chatbot with session management, prompt orchestration and "
             "streamed responses. Runs on my own NAS behind Cloudflare Tunnel.",
        tags=["Docker", "Cloudflare Tunnel", "Streaming"],
    ),
    dict(
        slug="ayurom",
        kicker="CLIENT WORK",
        title="Ayurom LLP",
        desc="Built and shipped their website, moved the domain, DNS and HTTPS onto "
             "self-hosted infrastructure, and now building a desktop extension for their platform.",
        tags=["Docker", "DNS", "Cloudflare Tunnel"],
    ),
    dict(
        slug="flowchart",
        kicker="BUILT AT DRDO",
        title="Flowchart Drawer",
        desc="Reads structured Excel data, stages it in SQLite and draws process "
             "flowcharts as PDFs.",
        tags=["Python", "SQLite", "PDF"],
    ),
    dict(
        slug="waste",
        kicker="DEEP LEARNING",
        title="Waste Classifier",
        desc="Transfer learning on VGG16 to sort waste images into recyclable "
             "and organic.",
        tags=["PyTorch", "VGG16", "CNN"],
    ),
]

STACK = [
    ("LANGUAGES", ["Java", "Python", "C++", "JavaScript", "PHP", "Dart"]),
    ("CLIENT", ["Flutter", "ML Kit", "HTML", "CSS"]),
    ("SERVICES", ["Node.js", "REST APIs", "Concurrent request handling"]),
    ("DATA", ["MySQL", "SQLite"]),
    ("INFRA", ["Linux", "Docker", "VPS", "Cloudflare Tunnel", "Self-hosted NAS"]),
    ("ML", ["PyTorch", "VGG16", "CNN classifiers"]),
]

FOOTER = ("sumeetdube.in", "19.07° N, 72.88° E · MUMBAI")

W = 860  # full-width asset width; GitHub scales it to the column

# --------------------------------------------------------------------------
# Assets
# --------------------------------------------------------------------------


def hero(theme: str) -> Svg:
    s = Svg(W, 316, f"{NAME}. {TAGLINE}", theme)
    t = s.t
    s.panel(rx=16)
    s.defs.append(
        f'<radialGradient id="glow" cx="0.92" cy="0" r="0.6">'
        f'<stop offset="0" stop-color="{t["accent"]}" stop-opacity="{t["glow_op"]}"/>'
        f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>'
    )
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="314" rx="15" fill="url(#glow)"/>')
    dot_grid(s, "g", fade_cx=0.9, fade_cy=0.05, fade_r=0.75)
    crop_marks(s)

    # eyebrow + status
    s.rect(48, 52, 7, 7, fill=t["accent"])
    s.text(64, 60, EYEBROW, font="mono", size=12, fill=t["text3"], tracking=0.14)
    sw = measure(STATUS, "mono", 12) + 44
    px = 812 - sw
    s.rect(px, 41, sw, 28, rx=14, fill=t["sunken"], stroke=t["line2"])
    live_dot(s, px + 16, 55)
    s.text(px + 30, 59.5, STATUS, font="mono", size=12, fill=t["text2"])

    # name + tagline
    s.text(45, 142, NAME, font="sans6", size=70, tracking=-0.03)
    s.text(48, 182, TAGLINE, font="sans", size=19, fill=t["text2"])

    # pipeline: ideate -> architect -> build -> ship
    x0, x1, ty = 48, 812, 232
    nodes = [48, 238, 428, 618]
    span = x1 - x0
    travel = 72  # % of the cycle the pulse spends moving
    s.add(f'<line x1="{x0}" y1="{ty}" x2="{x1}" y2="{ty}" stroke="{t["line2"]}" stroke-width="1.5"/>')
    s.add(f'<line class="prog" x1="{x0}" y1="{ty}" x2="{x1}" y2="{ty}" stroke="{t["accent"]}" '
          f'stroke-width="1.5" stroke-dasharray="{span}" stroke-dashoffset="0"/>')
    s.add(f'<path class="tip" d="M{x1 - 6} {ty - 5}L{x1} {ty}L{x1 - 6} {ty + 5}" fill="none" '
          f'stroke="{t["accent"]}" stroke-width="1.5"/>')
    css = [
        f"@keyframes prog{{0%{{stroke-dashoffset:{span};opacity:1}}{travel}%{{stroke-dashoffset:0;opacity:1}}"
        f"88%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}",
        ".prog{animation:prog 7s linear infinite}",
        f"@keyframes travel{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}"
        f"{travel}%{{transform:translateX({span}px);opacity:1}}80%,100%{{transform:translateX({span}px);opacity:0}}}}",
        ".pulse{animation:travel 7s linear infinite}",
    ]
    for i, (num, label, sub) in enumerate(nodes and PIPELINE):
        nx = nodes[i]
        p = max(1.0, travel * (nx - x0) / span)
        css.append(
            f"@keyframes n{i}{{0%,{p - 0.6:.1f}%{{fill:{t['panel']};stroke:{t['line2']}}}"
            f"{p:.1f}%,88%{{fill:{t['accent']};stroke:{t['accent']}}}100%{{fill:{t['panel']};stroke:{t['line2']}}}}}"
            f".n{i}{{animation:n{i} 7s linear infinite}}"
            f"@keyframes l{i}{{0%,{p - 0.6:.1f}%{{fill:{t['text3']}}}{p:.1f}%,88%{{fill:{t['accent_text']}}}100%{{fill:{t['text3']}}}}}"
            f".l{i}{{animation:l{i} 7s linear infinite}}"
        )
        s.add(f'<circle class="n{i}" cx="{nx}" cy="{ty}" r="5" fill="{t["accent"]}" '
              f'stroke="{t["accent"]}" stroke-width="1.5"/>')
        s.text(nx, ty + 28, f"{num}  {label}", font="mono5", size=12, fill=t["accent_text"],
               tracking=0.12, cls=f"l{i}")
        s.text(nx, ty + 50, sub, font="sans", size=14, fill=t["text2"])
    tip_p = travel
    css.append(
        f"@keyframes tip{{0%,{tip_p - 0.6}%{{stroke:{t['line2']}}}{tip_p}%,88%{{stroke:{t['accent']}}}"
        f"100%{{stroke:{t['line2']}}}}}.tip{{animation:tip 7s linear infinite}}"
    )
    s.css.extend(css)
    s.add(f'<g class="pulse motion"><circle cx="{x0}" cy="{ty}" r="11" fill="{t["accent"]}" '
          f'fill-opacity=".18"/><circle cx="{x0}" cy="{ty}" r="4" fill="{t["accent"]}"/></g>')
    return s


ICONS = {
    "globe": '<circle cx="8" cy="8" r="7"/><ellipse cx="8" cy="8" rx="3" ry="7"/><path d="M1 8h14"/>',
    "linkedin": '<rect x="1" y="1" width="14" height="14" rx="3"/><path d="M4.8 7v4.6M8 11.6V7m0 1.9c0-1.4 3.4-2.2 3.4.6v3.1"/>'
                '<circle cx="4.8" cy="4.6" r=".6" fill="currentColor"/>',
    "mail": '<rect x="1" y="2.5" width="14" height="11" rx="2"/><path d="m1.6 3.6 6.4 5 6.4-5"/>',
}


def button(theme: str, label: str, icon: str, primary: bool) -> Svg:
    size, h, pad = 15, 44, 18
    tw = measure(label, "sans6", size)
    arrow = 14
    w = pad + 16 + 10 + tw + 10 + arrow + pad
    s = Svg(round(w), h, label, theme)
    t = s.t
    fg = t["accent_ink"] if primary else t["text"]
    if primary:
        s.rect(0, 0, s.w, h, rx=10, fill=t["accent"])
    else:
        s.rect(0.5, 0.5, s.w - 1, h - 1, rx=10, fill=t["raised"], stroke=t["line2"])
    s.add(f'<g transform="translate({pad} {h / 2 - 8})" fill="none" stroke="{fg}" '
          f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" color="{fg}">{ICONS[icon]}</g>')
    s.text(pad + 26, h / 2 + 5.3, label, font="sans6", size=size, fill=fg)
    ax = pad + 26 + tw + 10
    s.add(f'<path d="M{ax + 1} {h / 2 + 4.5}l8-8m-5.5 0h5.5v5.5" fill="none" stroke="{fg}" '
          f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/>')
    return s


def section(theme: str, key: str) -> Svg:
    num, label, title = SECTIONS[key]
    top = 36  # breathing room above the rule, baked in so spacing never depends on the renderer
    s = Svg(W, top + 76, f"{num}. {title}", theme)
    t = s.t
    s.add(f'<line x1="0" y1="{top + 0.5}" x2="{W}" y2="{top + 0.5}" stroke="{t["line2"]}"/>')
    s.add(f'<line x1="0" y1="{top + 1}" x2="28" y2="{top + 1}" stroke="{t["accent"]}" stroke-width="2"/>')
    nw = s.text(0, top + 30, num, font="mono5", size=12, fill=t["accent_text"], tracking=0.14)
    s.text(nw + 10, top + 30, label, font="mono", size=12, fill=t["text3"], tracking=0.14)
    s.text(-1, top + 64, title, font="sans6", size=28, tracking=-0.015)
    return s


def lock(x, y, color) -> str:
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="1.2">'
            f'<rect x=".5" y="4.5" width="8" height="6" rx="1.2"/><path d="M2.3 4.5V3a2.2 2.2 0 0 1 4.4 0v1.5"/></g>')


def parkomate(theme: str) -> Svg:
    p = PARKOMATE
    s = Svg(W, 470, "Parkomate system overview: Flutter valet app with on-device number-plate "
            "recognition, admin console and customer view talk to a Node.js REST API (auth, check-in, "
            "status sync, check-out) backed by MySQL with one tenant per site, deployed on a Linux VPS. "
            "Handles 1,000+ check-ins and check-outs per site per day.", theme)
    t = s.t
    s.panel()
    dot_grid(s, "pg", fade_cx=0.5, fade_cy=0.35, fade_r=0.7)
    s.text(32, 44, p["eyebrow"], font="mono", size=11.5, fill=t["text3"], tracking=0.14)
    sw = measure(p["status"], "mono", 11.5) + 22
    live_dot(s, 828 - sw + 4, 40, r=3)
    s.text(828, 44, p["status"], font="mono", size=11.5, fill=t["text2"], anchor="end")

    dur = "5s"

    def flash(x, y, w, h, times, values):
        s.add(f'<rect class="motion" x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" '
              f'stroke="{t["accent"]}" stroke-width="1.5" opacity="0">'
              f'<animate attributeName="opacity" values="{values}" keyTimes="{times}" dur="{dur}" '
              f'repeatCount="indefinite"/></rect>')

    def box(x, y, w, h):
        s.rect(x, y, w, h, rx=8, fill=t["raised"], stroke=t["line2"])

    # clients
    cx, cw, ch = 32, 232, 58
    cys = [80, 152, 224]
    for (title, sub), y in zip(p["clients"], cys):
        box(cx, y, cw, ch)
        s.text(cx + 16, y + 25, title, font="sans5", size=15)
        s.text(cx + 16, y + 44, sub, font="mono", size=11, fill=t["text3"])

    # api
    ax, ay, aw, ah = 340, 116, 196, 130
    box(ax, ay, aw, ah)
    s.text(ax + 16, ay + 26, p["api"][0], font="sans5", size=15)
    s.text(ax + aw - 16, ay + 26, p["api"][1], font="mono", size=11, fill=t["text3"], anchor="end")
    s.add(f'<line x1="{ax + 16}" y1="{ay + 38.5}" x2="{ax + aw - 16}" y2="{ay + 38.5}" stroke="{t["line"]}"/>')
    for i, step in enumerate(p["api"][2]):
        yy = ay + 60 + i * 19
        s.add(f'<circle cx="{ax + 21}" cy="{yy - 4}" r="2.2" fill="none" stroke="{t["accent"]}" stroke-width="1.2"/>')
        s.text(ax + 32, yy, step, font="mono", size=11.5, fill=t["text2"])
    s.add(f'<line x1="{ax + 21}" y1="{ay + 58}" x2="{ax + 21}" y2="{ay + 52 + 3 * 19}" '
          f'stroke="{t["line2"]}" stroke-dasharray="2 2"/>')

    # db
    dx, dy, dw, dh = 612, 96, 216, 170
    box(dx, dy, dw, dh)
    s.text(dx + 16, dy + 26, p["db"][0], font="sans5", size=15)
    s.text(dx + dw - 16, dy + 26, p["db"][1], font="mono", size=11, fill=t["text3"], anchor="end")
    for i, site in enumerate(p["db"][2]):
        ry = dy + 42 + i * 38
        s.rect(dx + 14, ry, dw - 28, 30, rx=6, fill=t["sunken"], stroke=t["line"])
        s.text(dx + 28, ry + 19.5, site, font="mono", size=11.5, fill=t["text2"])
        s.add(lock(dx + dw - 36, ry + 9, t["text3"]))

    # edges
    api_cy = ay + ah / 2
    ports = [api_cy - 22, api_cy, api_cy + 22]
    paths = []
    for i, (y, py) in enumerate(zip(cys, ports)):
        cy = y + ch / 2
        d = f"M{cx + cw} {cy}C{cx + cw + 40} {cy} {ax - 40} {py} {ax} {py}"
        paths.append(d)
        s.defs.append(f'<path id="e{i}" d="{d}"/>')
        s.add(f'<path d="{d}" fill="none" stroke="{t["line2"]}" stroke-width="1.2"/>')
    s.defs.append(f'<path id="e3" d="M{ax + aw} {api_cy}H{dx}"/>')
    s.add(f'<path d="M{ax + aw} {api_cy}H{dx}" fill="none" stroke="{t["line2"]}" stroke-width="1.2"/>')
    for x, y in [(cx + cw, cys[0] + ch / 2), (cx + cw, cys[1] + ch / 2), (cx + cw, cys[2] + ch / 2),
                 (ax, ports[0]), (ax, ports[1]), (ax, ports[2]), (ax + aw, api_cy), (dx, api_cy)]:
        s.add(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{t["panel"]}" stroke="{t["text3"]}" stroke-width="1.2"/>')

    # request -> write -> ack -> fan-out, one 5s loop
    def packet(path_id, t0, t1, reverse=False):
        kp = "1;1;0;0" if reverse else "0;0;1;1"
        s.add(
            f'<g class="motion" opacity="0"><circle r="7" fill="{t["accent"]}" fill-opacity=".2"/>'
            f'<circle r="3.2" fill="{t["accent"]}"/>'
            f'<animateMotion dur="{dur}" repeatCount="indefinite" keyPoints="{kp}" '
            f'keyTimes="0;{t0};{t1};1" calcMode="linear"><mpath href="#{path_id}"/></animateMotion>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{t0};{t0 + 0.01:.2f};{t1};{t1 + 0.01:.2f};1" dur="{dur}" repeatCount="indefinite"/></g>'
        )

    flash(cx, cys[0], cw, ch, "0;0.02;0.06;0.12;1", "0;0;1;0;0")
    packet("e0", 0.04, 0.2)
    flash(ax, ay, aw, ah, "0;0.19;0.23;0.31;0.53;0.57;0.66;1", "0;0;1;0;0;1;0;0")
    packet("e3", 0.26, 0.37)
    flash(dx, dy, dw, dh, "0;0.36;0.4;0.5;1", "0;0;1;0;0")
    s.add(f'<rect class="motion" x="{dx + 14}" y="{dy + 42}" width="{dw - 28}" height="30" rx="6" '
          f'fill="{t["accent"]}" opacity="0"><animate attributeName="opacity" values="0;0;.14;0;0" '
          f'keyTimes="0;0.36;0.4;0.52;1" dur="{dur}" repeatCount="indefinite"/></rect>')
    packet("e3", 0.42, 0.52, reverse=True)
    for i in range(3):
        packet(f"e{i}", 0.6, 0.78, reverse=True)
    for y in cys:
        flash(cx, y, cw, ch, "0;0.77;0.8;0.9;1", "0;0;1;0;0")

    # infra band
    iy = 292
    s.rect(32, iy, 796, 36, rx=8, fill="none", stroke=t["line2"], extra=' stroke-dasharray="3 3"')
    lw = s.text(48, iy + 22.5, p["infra"][0], font="mono5", size=11.5, fill=t["text2"], tracking=0.12)
    s.text(48 + lw + 12, iy + 22.5, p["infra"][1], font="mono", size=11.5, fill=t["text3"])
    for x in (ax + aw / 2, dx + dw / 2):
        top = ay + ah if x < dx else dy + dh
        s.add(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{iy}" stroke="{t["line2"]}" stroke-dasharray="3 3"/>')

    # metrics
    my = 352
    s.add(f'<line x1="32" y1="{my}" x2="828" y2="{my}" stroke="{t["line"]}"/>')
    colw = 796 / 3
    for i, (big, label) in enumerate(p["metrics"]):
        x = 32 + i * colw + (0 if i == 0 else 24)
        if i:
            s.add(f'<line x1="{32 + i * colw}" y1="{my + 24}" x2="{32 + i * colw}" y2="{my + 92}" stroke="{t["line"]}"/>')
        s.text(x - 1, my + 50, big, font="sans6", size=32, tracking=-0.02)
        for j, line in enumerate(wrap(label, "sans", 14, colw - 48)):
            s.text(x, my + 76 + j * 20, line, font="sans", size=14, fill=t["text2"])
    return s


GAP = 12  # gutter between project cards, split across the two images


def project(theme: str, p: dict, side: str) -> Svg:
    """A 2-up card. Shown at 50% width with no whitespace between the pair; the
    gutter lives inside the images so the grid lines up with full-width cards."""
    cw, ch = 424, 226
    s = Svg(cw + GAP // 2, ch + 8, f"{p['title']}: {p['desc']}", theme)
    t = s.t
    ox = 0 if side == "l" else GAP // 2
    s.add(f'<g transform="translate({ox} 0)">')
    s.rect(0.5, 0.5, cw - 1, ch - 1, rx=12, fill=t["panel"], stroke=t["line"])
    s.text(24, 40, p["kicker"], font="mono5", size=11.5, fill=t["accent_text"], tracking=0.12)
    s.add(f'<path d="M{cw - 34} 44l9-9m-6.5 0h6.5v6.5" fill="none" stroke="{t["text3"]}" stroke-width="1.5" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    s.text(23, 74, p["title"], font="sans6", size=21, tracking=-0.01)
    lines = wrap(p["desc"], "sans", 14.5, cw - 48)
    assert len(lines) <= 3, (p["slug"], lines)
    for i, line in enumerate(lines):
        s.text(24, 102 + i * 22, line, font="sans", size=14.5, fill=t["text2"])
    x = 24
    for tag in p["tags"]:
        x += chip(s, x, 176, tag, size=11, h=26) + 6
    s.add("</g>")
    return s


def stack(theme: str) -> Svg:
    row_h, gap, top = 46, 8, 24
    h = top * 2 + len(STACK) * row_h + (len(STACK) - 1) * gap
    s = Svg(W, h, "Stack. " + ". ".join(f"{k.title()}: {', '.join(v)}" for k, v in STACK), theme)
    t = s.t
    s.panel()
    spine_x = 52
    s.add(f'<line x1="{spine_x}" y1="{top + row_h / 2}" x2="{spine_x}" '
          f'y2="{h - top - row_h / 2}" stroke="{t["line2"]}"/>')
    for i, (label, items) in enumerate(STACK):
        y = top + i * (row_h + gap)
        cy = y + row_h / 2
        s.rect(32, y, 796, row_h, rx=10, fill=t["raised"] if i else t["sunken"], stroke=t["line"])
        s.add(f'<circle cx="{spine_x}" cy="{cy}" r="4" fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.5"/>')
        s.text(70, cy + 4.2, label, font="mono5", size=11.5, fill=t["text3"], tracking=0.14)
        x = 196
        for item in items:
            x += chip(s, x, cy - 14, item, font="sans5", size=13.5, h=28, pad=11,
                      color=t["text"], fill=t["panel"]) + 8
        assert x < 828, (label, x)
    return s


def footer(theme: str) -> Svg:
    s = Svg(W, 48, "sumeetdube.in, Mumbai", theme)
    t = s.t
    s.add(f'<line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{t["line2"]}"/>')
    s.add(f'<line x1="0" y1="1" x2="28" y2="1" stroke="{t["accent"]}" stroke-width="2"/>')
    s.text(0, 32, FOOTER[0], font="mono5", size=12, fill=t["text2"], tracking=0.06)
    s.text(W, 32, FOOTER[1], font="mono", size=12, fill=t["text3"], anchor="end", tracking=0.1)
    return s


def main() -> None:
    written = []
    for theme in THEMES:
        written.append(hero(theme).save("hero"))
        for slug, label, icon, primary in BUTTONS:
            written.append(button(theme, label, icon, primary).save(f"btn-{slug}"))
        for key in SECTIONS:
            written.append(section(theme, key).save(f"h-{key}"))
        written.append(parkomate(theme).save("parkomate"))
        for i, p in enumerate(PROJECTS):
            written.append(project(theme, p, "lr"[i % 2]).save(f"project-{p['slug']}"))
        written.append(stack(theme).save("stack"))
        written.append(footer(theme).save("footer"))
    for path in written:
        print(f"{path.stat().st_size / 1024:6.1f} KB  {path.name}")


if __name__ == "__main__":
    main()
