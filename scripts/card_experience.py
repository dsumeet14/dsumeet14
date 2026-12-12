"""Experience timeline: the roles before Parkomate, plus education.

Sits under the Parkomate card, so its line runs in from the top edge as if it
continued from the current role above.

    python scripts/card_experience.py   # writes assets/experience-{dark,light}.svg
"""

from __future__ import annotations

from design import THEMES, Svg, chip, measure

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

EYEBROW = "BEFORE PARKOMATE"

# (when, how long, organisation, role, one line, tools, kind)
ROLES = [
    ("JUN – SEP 2024", "4 MOS", "Welco Systems", "Software Developer Intern",
     "Real-time RFID attendance and security backend, with validation and alerting.",
     ["Python", "MySQL"], "job"),
    ("JAN – MAR 2024", "3 MOS", "VibeByte Media", "Software Developer Intern",
     "Backend architecture for a greenfield app, with a team in Hungary and Nigeria.",
     ["System design"], "job"),
    ("JUN – JUL 2023", "2 MOS", "DRDL, DRDO", "Software Developer Intern",
     "A Python tool that turns structured Excel data into flowcharts, via SQLite and PDF.",
     ["Python", "SQLite"], "job"),
    ("2021 – 2025", "CGPA 9.26", "Bharati Vidyapeeth University", "B.Tech, CS (AI & ML)",
     "Two published ML papers: EEG eye-state detection and mammography CAD.",
     [], "edu"),
]

ALT = ("Experience before Parkomate. " + " ".join(
    f"{org}, {role}, {when.title()}: {line}" for when, _, org, role, line, _, _ in ROLES))

# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------

W = 860
PAD = 32
DATE_X = PAD          # date column
LINE_X = 196          # the timeline
TEXT_X = 222          # role text
TOP = 64              # first row
ROW = 66


def experience(theme: str) -> Svg:
    h = TOP + len(ROLES) * ROW + 6
    s = Svg(W, h, ALT, theme)
    t = s.t
    s.panel(rx=16)
    right = W - PAD

    s.add(f'<g class="{s.rise(0.05)}">')
    s.rect(PAD, 27, 7, 7, fill=t["accent"])
    s.text(PAD + 16, 34.5, EYEBROW, font="mono", size=11.5, fill=t["text3"], tracking=0.14)
    s.add("</g>")

    # the line fades in from the top edge: it continues from the Parkomate card above
    first, last = TOP + 13, TOP + (len(ROLES) - 1) * ROW + 13
    s.defs.append(
        f'<linearGradient id="xpfade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{t["line2"]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{t["line2"]}"/></linearGradient>')
    s.add(f'<rect x="{LINE_X - 0.5}" y="1" width="1" height="{first - 1}" fill="url(#xpfade)"/>')
    s.add(f'<line x1="{LINE_X}" y1="{first}" x2="{LINE_X}" y2="{last}" stroke="{t["line2"]}"/>')

    # a pulse runs down the line, the same motion as the stack card's spine
    travel = last - 1
    s.css.append(
        f"@keyframes xpdown{{0%{{transform:translateY(0);opacity:0}}8%{{opacity:1}}"
        f"60%{{transform:translateY({travel}px);opacity:1}}66%,100%{{transform:translateY({travel}px);opacity:0}}}}"
        ".xpdown{animation:xpdown 6s cubic-bezier(.45,0,.55,1) 1.8s infinite both}")

    for i, (when, span, org, role, line, tools, kind) in enumerate(ROLES):
        y = TOP + i * ROW
        cy = y + 13
        s.add(f'<g class="{s.rise(0.15 + i * 0.1)}">')
        # date column
        s.text(DATE_X, y + 17, when, font="mono5", size=11, fill=t["text2"], tracking=0.08)
        s.text(DATE_X, y + 35, span, font="mono", size=10.5, fill=t["text3"], tracking=0.08)
        # marker: a ring for a role, a square for education
        if kind == "edu":
            s.rect(LINE_X - 4.5, cy - 4.5, 9, 9, rx=2, fill=t["panel"], stroke=t["accent"], sw=1.5)
        else:
            s.add(f'<circle cx="{LINE_X}" cy="{cy}" r="4.5" fill="{t["panel"]}" '
                  f'stroke="{t["accent"]}" stroke-width="1.5"/>')
        # organisation · role, then one line, tools on the right
        nw = s.text(TEXT_X, y + 18, org, font="sans6", size=16.5, tracking=-0.01)
        rw = s.text(TEXT_X + nw + 10, y + 18, role, font="sans", size=13.5, fill=t["text3"])
        tools_w = sum(measure(x, "mono", 10.5) + 18 + 6 for x in tools)
        assert TEXT_X + nw + 10 + rw + 16 + tools_w <= right, org
        assert measure(line, "sans", 13.5) <= right - TEXT_X, line
        s.text(TEXT_X, y + 42, line, font="sans", size=13.5, fill=t["text2"])
        x = right - tools_w + 6
        for tool in tools:
            x += chip(s, x, y + 2, tool, size=10.5, h=22, pad=9) + 6
        if i < len(ROLES) - 1:
            s.add(f'<line x1="{TEXT_X}" y1="{y + ROW - 9.5}" x2="{right}" y2="{y + ROW - 9.5}" '
                  f'stroke="{t["line"]}"/>')
        s.add("</g>")

    s.add(f'<g class="xpdown motion"><circle cx="{LINE_X}" cy="1" r="7" fill="{t["accent"]}" fill-opacity=".2"/>'
          f'<circle cx="{LINE_X}" cy="1" r="2.5" fill="{t["accent"]}"/></g>')
    return s


if __name__ == "__main__":
    for theme in THEMES:
        print("wrote", experience(theme).save("experience"))
