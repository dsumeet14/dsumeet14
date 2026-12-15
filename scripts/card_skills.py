"""Claude skills section: a lead card for Good First PR and slim cards for the rest.

The lead card's grid is the skill's own test run: 540 issues checked in full,
dropped one reason at a time until 145 are left and the top 10 are ranked.

    python scripts/card_skills.py
"""

from __future__ import annotations

import random

from design import THEMES, Svg, chip, measure, wrap

W = 860

LEAD = dict(
    slug="skill-goodfirstpr",
    url="https://dsumeet14.github.io/good-first-pr/",
    kicker="OPEN SOURCE · GSOC · LFX",
    title="Good First PR",
    desc="Finds open-source issues you can actually get merged. From a CV or GitHub username "
         "it returns about 10 unclaimed issues, in repos that merge outside PRs, each with a "
         "draft claim comment.",
    tags=["Python", "Multi-agent", "GitHub API", "Excel"],
    checked=540,
    # from the README's test run, in the order they are shown dropping out
    dropped=[(225, "open PR"), (72, "thread flags"), (50, "claimed"), (48, "stale")],
    ranked=10,
)

SKILLS = [
    dict(
        slug="skill-jobhunt",
        url="https://dsumeet14.github.io/job-hunt-agent/",
        kicker="JOB SEARCH · STEP 1",
        title="Job Hunt Agent",
        tagline="100+ verified jobs from one CV",
        desc="Six agents search job boards and career pages in parallel. Each posting is "
             "checked live, scored for fit and ranked in Excel.",
        tags=["Multi-agent", "Python", "Excel"],
    ),
    dict(
        slug="skill-jobapply",
        url="https://dsumeet14.github.io/job-apply-agent/",
        kicker="JOB SEARCH · STEP 2",
        title="Job Apply Agent",
        tagline="Tailored resumes, nothing made up",
        desc="Writes a resume for every job Job Hunt Agent finds. A script and a second agent "
             "trace each line to your CV. Forms stop before Submit.",
        tags=["Python", "Two-step verification", "PDF + DOCX"],
    ),
    dict(
        slug="skill-msabroad",
        url="https://dsumeet14.github.io/ms-abroad-agent/",
        kicker="HIGHER STUDIES",
        title="MS Abroad Agent",
        tagline="A master's shortlist, checked at source",
        desc="Turns a CV, test scores and a budget into ranked programs, with deadlines, fees "
             "and funding read from each university's own site.",
        tags=["Python", "Web research", "Excel + calendar"],
    ),
]

ARROW = ('<path d="M{x} 44l9-9m-6.5 0h6.5v6.5" fill="none" stroke="{c}" stroke-width="1.5" '
         'stroke-linecap="round" stroke-linejoin="round"/>')


def lead(theme: str, p: dict = LEAD) -> Svg:
    ch = 268
    n_drop = sum(n for n, _ in p["dropped"])
    kept = p["checked"] - n_drop
    reasons = ", ".join(f"{n} {label}" for n, label in p["dropped"])
    s = Svg(W, ch + 8, f"{p['title']}: {p['desc']} In its test run it checked {p['checked']} "
                       f"issues and dropped {n_drop} ({reasons}), leaving {kept}.", theme)
    t = s.t
    s.rect(0.5, 0.5, W - 1, ch - 1, rx=12, fill=t["panel"], stroke=t["line"])
    s.add(ARROW.format(x=W - 34, c=t["text3"]))

    # ---- copy
    s.add(f'<g class="{s.rise(0.05)}">')
    s.text(24, 40, p["kicker"], font="mono5", size=11.5, fill=t["accent_text"], tracking=0.12)
    s.text(23, 74, p["title"], font="sans6", size=21, tracking=-0.01)
    text_w = 372
    lines = wrap(p["desc"], "sans", 14.5, text_w)
    assert len(lines) <= 4, lines
    for i, line in enumerate(lines):
        s.text(24, 102 + i * 22, line, font="sans", size=14.5, fill=t["text2"])
    x = 24
    for tag in p["tags"]:
        x += chip(s, x, 198, tag, size=11, h=26) + 6
    assert x <= 24 + text_w + 6, "lead tags overflow"
    s.add("</g>")

    # ---- the test run as a grid: one dot per issue checked
    cols, rows, step = 36, 15, 10.2
    assert cols * rows == p["checked"]
    gx, gy = 444, 64
    rnd = random.Random(7)  # fixed seed: the layout must not change between builds
    order = list(range(p["checked"]))
    rnd.shuffle(order)
    groups: list[list[int]] = []
    at = 0
    for n, _ in p["dropped"]:
        groups.append(order[at:at + n])
        at += n
    keep = order[at:]
    top = keep[:p["ranked"]]
    rest = keep[p["ranked"]:]

    # One 11s loop: every dot starts neutral, each reason knocks its share out
    # in turn, the survivors light up, then the top 10. With reduced motion the
    # base styles below are the end state.
    T = 11.0
    neutral = f"fill:{t['text3']};opacity:.85"
    out = f"fill:{t['line2']};opacity:1"
    kept_on = f"fill:{t['accent']};opacity:.45"
    top_on = f"fill:{t['accent']};opacity:1"

    def loop(name: str, start: float, off: str, on: str) -> None:
        a, b = start / T * 100, (start + 0.45) / T * 100
        s.css.append(f"@keyframes {name}{{0%,{a:.1f}%{{{off}}}{b:.1f}%,92%{{{on}}}100%{{{off}}}}}"
                     f".{name}{{{on};animation:{name} {T}s ease-in-out infinite}}")

    steps = [1.2 + i * 0.8 for i in range(len(groups))]
    for i, st in enumerate(steps):
        loop(f"g{i}", st, neutral, out)
    reveal = steps[-1] + 1.0
    loop("gk", reveal, neutral, kept_on)
    loop("gt", reveal + 0.8, neutral, top_on)

    s.text(gx - 2.6, 40, f"{p['checked']} ISSUES CHECKED IN FULL", font="mono", size=9.5,
           fill=t["text3"], tracking=0.1)

    def pos(k: int) -> tuple[float, float]:
        return gx + (k % cols) * step, gy + (k // cols) * step

    for cls, members in [*((f"g{i}", g) for i, g in enumerate(groups)), ("gk", rest), ("gt", top)]:
        s.add(f'<g class="{cls}">' + "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5"/>' for x, y in map(pos, sorted(members))
        ) + "</g>")

    # a ring pings around each of the top 10 as they light up
    a = (reveal + 0.8) / T * 100
    s.css.append(
        f"@keyframes ring{{0%,{a:.1f}%{{transform:scale(1);opacity:0}}{a + 0.5:.1f}%{{opacity:.8}}"
        f"{a + 9:.1f}%,100%{{transform:scale(3.2);opacity:0}}}}"
        f".ring{{transform-box:fill-box;transform-origin:center;animation:ring {T}s ease-out infinite}}"
    )
    for x, y in map(pos, top):
        s.add(f'<circle class="ring motion" cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="none" '
              f'stroke="{t["accent"]}" stroke-width="1"/>')

    # ---- legend: each reason brightens as its share drops out
    ly = gy + (rows - 1) * step + 24
    col = gx - 2.6 + max(measure(w, "mono", 9.5, 0.1) for w in ("DROPPED", "KEPT")) + 12
    s.text(gx - 2.6, ly, "DROPPED", font="mono", size=9.5, fill=t["text3"], tracking=0.1)
    x = col
    for i, ((n, label), st) in enumerate(zip(p["dropped"], steps)):
        a, b = st / T * 100, (st + 0.45) / T * 100
        s.css.append(f"@keyframes l{i}{{0%,{a:.1f}%{{opacity:.35}}{b:.1f}%,92%{{opacity:1}}100%{{opacity:.35}}}}"
                     f".l{i}{{animation:l{i} {T}s ease-in-out infinite}}")
        item = f"{n} {label}"
        s.add(f'<g class="l{i}">')
        x += s.text(x, ly, item, font="mono", size=9.5, fill=t["text2"])
        s.add("</g>")
        if i < len(p["dropped"]) - 1:
            sp = measure(" ", "mono", 9.5)
            s.text(x + sp, ly, "·", font="mono", size=9.5, fill=t["text3"])
            x += measure(" · ", "mono", 9.5)
    assert x <= W - 24, ("legend overflows", x)

    ky = ly + 17
    s.css.append(
        f"@keyframes lk{{0%,{reveal / T * 100:.1f}%{{opacity:.35}}{(reveal + .45) / T * 100:.1f}%,92%{{opacity:1}}"
        f"100%{{opacity:.35}}}}.lk{{animation:lk {T}s ease-in-out infinite}}"
    )
    s.text(gx - 2.6, ky, "KEPT", font="mono", size=9.5, fill=t["text3"], tracking=0.1)
    s.add('<g class="lk">')
    x = col + s.text(col, ky, f"{kept} passed every check · {p['ranked']} ranked with a claim draft",
                font="mono", size=9.5, fill=t["accent_text"])
    s.add("</g>")
    assert x <= W - 24, ("kept line overflows", x)
    assert ky + 20 <= ch
    return s


def row(theme: str, p: dict) -> Svg:
    """A slim full-width card, in the same frame as the open-source rows."""
    ch = 124
    s = Svg(W, ch + 10, f"{p['title']}, a Claude skill: {p['tagline']}. {p['desc']}", theme)
    t = s.t
    s.rect(0.5, 0.5, W - 1, ch - 1, rx=12, fill=t["panel"], stroke=t["line"])
    cy = ch / 2

    s.add(f'<g class="{s.rise(0.05)}">')
    s.text(24, cy - 21, p["kicker"], font="mono", size=11, fill=t["text3"], tracking=0.1)
    s.text(23, cy + 5, p["title"], font="sans6", size=20, tracking=-0.01)
    assert measure(p["tagline"], "sans", 13.5) <= 250, p["tagline"]
    s.text(24, cy + 27, p["tagline"], font="sans", size=13.5, fill=t["text2"])
    s.add("</g>")
    s.add(f'<line x1="290.5" y1="20" x2="290.5" y2="{ch - 20}" stroke="{t["line"]}"/>')

    s.add(f'<g class="{s.rise(0.18)}">')
    lines = wrap(p["desc"], "sans", 14.5, 470)
    assert len(lines) <= 2, (p["slug"], lines)
    for i, line in enumerate(lines):
        s.text(312, cy - 22 + i * 22, line, font="sans", size=14.5)
    x = 312
    for tag in p["tags"]:
        x += chip(s, x, cy + 12, tag, size=11, h=24) + 6
    assert x <= 800, (p["slug"], "tags overflow")
    s.add("</g>")
    s.add(ARROW.format(x=W - 34, c=t["text3"]).replace(" 44l", " 33l"))
    return s


def main() -> None:
    for theme in THEMES:
        print(lead(theme).save(LEAD["slug"]))
        for p in SKILLS:
            print(row(theme, p).save(p["slug"]))


if __name__ == "__main__":
    main()
