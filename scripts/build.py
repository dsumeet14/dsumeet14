"""Build the static SVG assets for the profile README.

    pip install fonttools brotli
    python scripts/build.py

All profile content lives in the CONTENT block below; edit it and re-run.
Each asset is written in a dark and a light version (assets/<name>-<theme>.svg).
"""

from __future__ import annotations

from card_about import about
from card_domains import domains
from card_experience import experience
from card_parkomate import parkomate
from design import Svg, THEMES, chip, crop_marks, dot_grid, live_dot, measure, wrap

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

NAME = "Sumeet Dube"
EYEBROW = "SOFTWARE ENGINEER · TECH LEAD · MUMBAI"
STATUS = "Open to paid open source & contract work"
TAGLINE = "I own products end to end, from the first sketch to the server they run on."
PIPELINE = [
    ("01", "IDEATE", "scope the problem"),
    ("02", "ARCHITECT", "design the system"),
    ("03", "BUILD", "backend, mobile, web"),
    ("04", "SHIP", "deploy and run it"),
]

SECTIONS = {  # README order
    "about": ("01", "ABOUT", "About me"),
    "now": ("02", "EXPERIENCE", "Where I've worked"),
    "focus": ("03", "DOMAINS", "Experience by domain"),
    "stack": ("04", "STACK", "What I build with"),
    "oss": ("05", "UPSTREAM", "Open source"),
    "skills": ("06", "CLAUDE SKILLS", "Agents I've published"),
    "work": ("07", "PROJECTS", "Projects, client work and research"),
    "activity": ("08", "ACTIVITY", "On GitHub"),
}

BUTTONS = [
    ("portfolio", "Portfolio", "globe", True),
    ("linkedin", "LinkedIn", "linkedin", False),
    ("email", "Email", "mail", False),
]


# Full-width card above the 2-up grid: a project with a pipeline worth drawing.
FEATURED = dict(
    slug="jobhunt",
    kicker="OPEN SOURCE · CLAUDE SKILL",
    title="Job Hunt Agent",
    desc="A Claude skill that turns a CV into a verified, ranked list of 100+ jobs. Six search "
         "agents work in parallel across job boards and career pages, and every posting is "
         "checked before it lands in an Excel workbook.",
    tags=["Python", "Claude skill", "Multi-agent", "Excel"],
    # the fan-out stage of the pipeline, one row per search agent
    agents=["Greenhouse", "Lever · Ashby", "Remote boards", "LinkedIn", "Indeed · YC · HN", "Career sites"],
)
PROJECTS = [
    dict(
        slug="interview",
        kicker="LIVE · SELF-HOSTED",
        title="Portfolio + AI interview bot",
        desc="My React portfolio, with an interactive Three.js game and an AI interview bot "
             "that handles sessions, prompt orchestration and streamed replies. Runs on my NAS.",
        tags=["React", "Three.js", "Docker"],
    ),
    dict(
        slug="ayurom",
        kicker="FREELANCE",
        title="ayurom.com",
        desc="Next.js site for an Ayurvedic clinic, self-hosted on my NAS with managed DNS, "
             "HTTPS and Umami analytics. A companion desktop app is in progress.",
        tags=["Next.js", "Cloudflare Tunnel", "Umami"],
    ),
    dict(
        slug="eeg",
        kicker="RESEARCH · ICCIIOT 2023",
        title="EEG eye-state detection",
        desc="Benchmarked Random Forest, XGBoost, CatBoost and LightGBM on 14,980 EEG "
             "samples. LightGBM reached about 95% accuracy.",
        tags=["LightGBM", "XGBoost", "CatBoost"],
    ),
    dict(
        slug="waste",
        kicker="COLLEGE · DEEP LEARNING",
        title="Waste Classifier",
        desc="Transfer learning on VGG16 to sort waste images into recyclable "
             "and organic.",
        tags=["PyTorch", "VGG16", "CNN"],
    ),
]

STACK = [
    ("LANGUAGES", ["TypeScript", "JavaScript", "Dart", "Python", "Java", "PHP", "C++"]),
    ("BACKEND", ["Node.js", "NestJS", "Express", "WebSockets", "JWT", "MySQL", "SQLite"]),
    ("WEB", ["React", "Next.js", "Three.js", "HTML", "CSS"]),
    ("MOBILE", ["Flutter", "React Native", "Firebase", "WebRTC", "ML Kit"]),
    ("INFRA", ["Linux", "Docker", "AWS RDS", "DigitalOcean", "Cloudflare Tunnel", "Sentry"]),
    ("ML", ["PyTorch", "LightGBM", "XGBoost", "CatBoost", "VGG16", "CNNs"]),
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
    s.add(f'<g class="{s.rise(0.05)}">')
    s.rect(48, 52, 7, 7, fill=t["accent"])
    s.text(64, 60, EYEBROW, font="mono", size=12, fill=t["text3"], tracking=0.14)
    s.add("</g>")
    sw = measure(STATUS, "mono", 12) + 44
    px = 812 - sw
    s.add(f'<g class="{s.rise(0.25)}">')
    s.rect(px, 41, sw, 28, rx=14, fill=t["sunken"], stroke=t["line2"])
    live_dot(s, px + 16, 55)
    s.text(px + 30, 59.5, STATUS, font="mono", size=12, fill=t["text2"])
    s.add("</g>")

    # name + tagline
    s.add(f'<g class="{s.rise(0.12, dur=0.9, dy=14)}">')
    s.text(45, 142, NAME, font="sans6", size=70, tracking=-0.03)
    s.add("</g>")
    s.add(f'<g class="{s.rise(0.3)}">')
    s.text(48, 182, TAGLINE, font="sans", size=19, fill=t["text2"])
    s.add("</g>")
    s.add(f'<g class="{s.rise(0.45)}">')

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
    s.add("</g>")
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
    order = list(SECTIONS).index(key)
    top = 36  # breathing room above the rule, baked in so spacing never depends on the renderer
    s = Svg(W, top + 76, f"{num}. {title}", theme)
    t = s.t
    s.add(f'<line x1="0" y1="{top + 0.5}" x2="{W}" y2="{top + 0.5}" stroke="{t["line2"]}"/>')
    s.css.append(
        "@keyframes draw{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:draw .8s cubic-bezier(.2,.7,.2,1) .1s both}"
        # a short signal travels the rule, then rests; sections are offset so they cascade
        "@keyframes signal{0%{transform:translateX(-80px);opacity:0}4%{opacity:1}"
        "34%{transform:translateX(880px);opacity:1}36%,100%{transform:translateX(880px);opacity:0}}"
        f".signal{{animation:signal 7s linear {1.2 + order * 0.45:.2f}s infinite both}}"
    )
    s.defs.append(f'<linearGradient id="sig" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
                  f'<stop offset="1" stop-color="{t["accent"]}"/></linearGradient>')
    s.add(f'<rect class="bar" x="0" y="{top}" width="28" height="2" fill="{t["accent"]}"/>')
    s.add(f'<rect class="signal motion" x="0" y="{top}" width="72" height="1.5" fill="url(#sig)"/>')
    s.add(f'<g class="{s.rise(0.15)}">')
    nw = s.text(0, top + 30, num, font="mono5", size=12, fill=t["accent_text"], tracking=0.14)
    s.text(nw + 10, top + 30, label, font="mono", size=12, fill=t["text3"], tracking=0.14)
    s.add("</g>")
    s.add(f'<g class="{s.rise(0.25)}">')
    s.text(-1, top + 64, title, font="sans6", size=28, tracking=-0.015)
    s.add("</g>")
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
    kx = 24
    if p["kicker"].startswith("LIVE"):
        live_dot(s, 27, 36, r=3)
        kx = 38
    s.text(kx, 40, p["kicker"], font="mono5", size=11.5, fill=t["accent_text"], tracking=0.12)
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


def featured(theme: str, p: dict) -> Svg:
    """Full-width project card: copy on the left, an animated pipeline on the right
    (CV -> brief -> parallel search agents -> verify -> workbook)."""
    ch = 248
    s = Svg(W, ch + 8, f"{p['title']}: {p['desc']}", theme)
    t = s.t
    s.rect(0.5, 0.5, W - 1, ch - 1, rx=12, fill=t["panel"], stroke=t["line"])
    dot_grid(s, "fg", fade_cx=0.78, fade_cy=0.5, fade_r=0.5)
    s.text(24, 40, p["kicker"], font="mono5", size=11.5, fill=t["accent_text"], tracking=0.12)
    s.add(f'<path d="M{W - 34} 44l9-9m-6.5 0h6.5v6.5" fill="none" stroke="{t["text3"]}" stroke-width="1.5" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')
    s.text(23, 74, p["title"], font="sans6", size=21, tracking=-0.01)
    text_w = 372
    lines = wrap(p["desc"], "sans", 14.5, text_w)
    assert len(lines) <= 4, lines
    for i, line in enumerate(lines):
        s.text(24, 102 + i * 22, line, font="sans", size=14.5, fill=t["text2"])
    x = 24
    for tag in p["tags"]:
        x += chip(s, x, 198, tag, size=11, h=26) + 6
    assert x <= 24 + text_w + 6, "featured tags overflow"

    # ---- pipeline diagram
    cy, row = 128, 27
    n = len(p["agents"])
    ys = [cy + (i - (n - 1) / 2) * row for i in range(n)]
    nh = 20

    def node(x, y, w, label, accent=False):
        s.rect(x, y - nh / 2, w, nh, rx=5, fill=t["sunken"],
               stroke=t["accent"] if accent else t["line2"])
        s.text(x + w / 2, y + 3.4, label, font="mono", size=9.5,
               fill=t["accent_text"] if accent else t["text2"], anchor="middle")

    cv_x, cv_w = 424, 34
    br_x, br_w = 476, 52
    ag_x, ag_w = 566, 116
    vf_x, vf_w = 716, 58
    xl_x, xl_w = 792, 44
    for label in p["agents"]:
        assert measure(label, "mono", 9.5) + 14 <= ag_w, label
    s.text(ag_x + ag_w / 2, ys[0] - 22, f"{n} AGENTS IN PARALLEL", font="mono", size=9.5,
           fill=t["text3"], anchor="middle", tracking=0.1)

    edge = f'fill="none" stroke="{t["line2"]}" stroke-width="1.2"'
    paths_in, paths_out = [], []
    s.add(f'<path d="M{cv_x + cv_w} {cy}H{br_x}" {edge}/>')
    for y in ys:
        a = f"M{br_x + br_w} {cy}C{br_x + br_w + 22} {cy} {ag_x - 22} {y} {ag_x} {y}"
        b = f"M{ag_x + ag_w} {y}C{ag_x + ag_w + 20} {y} {vf_x - 20} {cy} {vf_x} {cy}"
        paths_in.append(a)
        paths_out.append(b)
        s.add(f'<path d="{a}" {edge}/><path d="{b}" {edge}/>')
    s.add(f'<path d="M{vf_x + vf_w} {cy}H{xl_x}" {edge}/>')

    node(cv_x, cy, cv_w, "CV")
    node(br_x, cy, br_w, "BRIEF")
    for y, label in zip(ys, p["agents"]):
        node(ag_x, y, ag_w, label)
    node(vf_x, cy, vf_w, "VERIFY")
    node(xl_x, cy, xl_w, "XLSX", accent=True)

    # one 6s cycle: the brief fans out, each agent reports back at its own pace,
    # then the checked results land in the workbook
    acc, dur = t["accent"], 6

    def dot(path, start, length):
        k0, k1 = start / dur, (start + length) / dur
        s.add(f'<circle class="motion" r="2.2" fill="{acc}" opacity="0"><animateMotion dur="{dur}s" '
              f'repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="0;{k0:.3f};{k1:.3f};1" '
              f'calcMode="linear"/><animate attributeName="opacity" values="0;0;1;1;0;0" '
              f'keyTimes="0;{k0:.3f};{k0 + .005:.3f};{k1 - .005:.3f};{k1:.3f};1" dur="{dur}s" '
              f'repeatCount="indefinite"/></circle>')

    dot(f"M{cv_x + cv_w} {cy}H{br_x}", 0.0, 0.4)
    for i, (a, b) in enumerate(zip(paths_in, paths_out)):
        dot(a, 0.5, 0.6)
        dot(b, 1.6 + (i * 7 % n) * 0.35, 0.6)
    dot(f"M{vf_x + vf_w} {cy}H{xl_x}", 4.2, 0.4)
    return s


def stack(theme: str) -> Svg:
    row_h, gap, top = 46, 8, 24
    h = top * 2 + len(STACK) * row_h + (len(STACK) - 1) * gap
    s = Svg(W, h, "Stack. " + ". ".join(f"{k.title()}: {', '.join(v)}" for k, v in STACK), theme)
    t = s.t
    s.panel()
    spine_x = 52
    y_top, y_bot = top + row_h / 2, h - top - row_h / 2
    s.add(f'<line x1="{spine_x}" y1="{y_top}" x2="{spine_x}" y2="{y_bot}" stroke="{t["line2"]}"/>')
    s.css.append(
        f"@keyframes down{{0%{{transform:translateY(0);opacity:0}}8%{{opacity:1}}"
        f"60%{{transform:translateY({y_bot - y_top}px);opacity:1}}66%,100%{{transform:translateY({y_bot - y_top}px);opacity:0}}}}"
        ".down{animation:down 6s cubic-bezier(.45,0,.55,1) 1.5s infinite both}"
    )
    for i, (label, items) in enumerate(STACK):
        y = top + i * (row_h + gap)
        cy = y + row_h / 2
        s.add(f'<g class="{s.rise(0.1 + i * 0.08)}">')
        s.rect(32, y, 796, row_h, rx=10, fill=t["raised"] if i else t["sunken"], stroke=t["line"])
        s.add(f'<circle cx="{spine_x}" cy="{cy}" r="4" fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.5"/>')
        s.text(70, cy + 4.2, label, font="mono5", size=11.5, fill=t["text3"], tracking=0.14)
        x = 196
        for item in items:
            x += chip(s, x, cy - 14, item, font="sans5", size=13.5, h=28, pad=11,
                      color=t["text"], fill=t["panel"]) + 8
        assert x < 828, (label, x)
        s.add("</g>")
    s.add(f'<g class="down motion"><circle cx="{spine_x}" cy="{y_top}" r="7" fill="{t["accent"]}" fill-opacity=".2"/>'
          f'<circle cx="{spine_x}" cy="{y_top}" r="2.5" fill="{t["accent"]}"/></g>')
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
        written.append(about(theme).save("about"))
        written.append(parkomate(theme).save("parkomate"))
        written.append(experience(theme).save("experience"))
        written.append(domains(theme).save("domains"))
        written.append(featured(theme, FEATURED).save(f"project-{FEATURED['slug']}"))
        for i, p in enumerate(PROJECTS):
            written.append(project(theme, p, "lr"[i % 2]).save(f"project-{p['slug']}"))
        written.append(stack(theme).save("stack"))
        written.append(footer(theme).save("footer"))
    for path in written:
        print(f"{path.stat().st_size / 1024:6.1f} KB  {path.name}")


if __name__ == "__main__":
    main()
