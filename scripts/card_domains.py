"""'Experience by domain': a 3x2 grid of domains, each with its tools and proof projects.

    python scripts/card_domains.py   # writes assets/domains-{dark,light}.svg
"""

from __future__ import annotations

from design import THEMES, Svg, measure

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

# (icon, domain, tools, [(proof project, where it was done)])
# Proof comes from current and past work, so each project carries its source.
DOMAINS = [
    ("browser", "Full-stack web", "Next.js · React · TypeScript",
     [("Parkomate site + CMS", "PARKOMATE"), ("Dashboards, live charts", "PARKOMATE"),
      ("ayurom.com", "FREELANCE"), ("Portfolio + Three.js game", "PERSONAL")]),
    ("server", "Backend & data", "Node.js · NestJS · Express · MySQL",
     [("Multi-tenant PMS API", "PARKOMATE"), ("RFID event ingestion", "WELCO"),
      ("Greenfield app backend", "VIBEBYTE"), ("Excel → SQLite pipeline", "DRDO")]),
    ("phone", "Mobile apps", "Flutter · React Native · Firebase",
     [("PMS and Valet apps", "PARKOMATE"), ("Sahay WebRTC calling", "PARKOMATE"),
      ("Offline plate scanning", "PARKOMATE"), ("Firebase push alerts", "PARKOMATE")]),
    ("net", "AI / ML", "LightGBM · CNNs · ML Kit · LLMs",
     [("EEG eye state, ~95% acc.", "PAPER"), ("PhotoSense, selfie search", "PERSONAL"),
      ("Waste classifier (VGG16)", "COLLEGE"), ("Multi-agent job search", "PERSONAL")]),
    ("nas", "DevOps & cloud", "Docker · Linux · RDS · DigitalOcean",
     [("Production VPS + RDS", "PARKOMATE"), ("Failover setup, in design", "PARKOMATE"),
      ("Self-hosted NAS services", "PERSONAL"), ("Domain, DNS, HTTPS", "FREELANCE")]),
    ("pulse", "Reliability & testing", "Sentry · logging · load tests",
     [("150 req/s, zero errors", "PARKOMATE"), ("Unit + integration tests", "PARKOMATE"),
      ("Sentry crash reporting", "PARKOMATE"), ("Duplicate-event handling", "WELCO")]),
]

ALT = ("Experience by domain, with the projects that prove it. "
       + " ".join(f"{name}: " + ", ".join(f"{p} ({ {'VIBEBYTE': 'VibeByte', 'DRDO': 'DRDO'}.get(src, src.title())})" for p, src in items) + "."
                  for _, name, _, items in DOMAINS))

# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------

W = 860
COLS, GAP = 3, 13
CW = (W - GAP * (COLS - 1)) / COLS   # 278
CH = 236
PAD = 20


def _icon(s: Svg, kind: str) -> None:
    """20x20 line icon with one slow micro-animation, drawn at the current origin."""
    t = s.t
    fg, a = t["text2"], t["accent"]
    stroke = (f'fill="none" stroke="{fg}" stroke-width="1.5" stroke-linecap="round" '
              f'stroke-linejoin="round"')
    if kind == "pulse":
        s.add(f'<g {stroke}><rect x="1" y="2" width="18" height="16" rx="2.5"/></g>')
        s.add(f'<path d="M3.5 10.5h3l1.6-3.6 2.6 7.2 1.8-3.6h4" fill="none" stroke="{a}" '
              f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" '
              f'pathLength="40" class="trace"/>')
    elif kind == "server":
        s.add(f'<g {stroke}><rect x="2" y="2" width="16" height="7" rx="2"/>'
              f'<rect x="2" y="11" width="16" height="7" rx="2"/><path d="M9 5.5h6M9 14.5h6"/></g>')
        s.add(f'<circle class="blink" cx="5.5" cy="5.5" r="1.1" fill="{a}"/>')
        s.add(f'<circle class="blink" cx="5.5" cy="14.5" r="1.1" fill="{a}" style="animation-delay:1.2s"/>')
    elif kind == "phone":
        s.add(f'<g {stroke}><rect x="5" y="1" width="10" height="18" rx="2.5"/><path d="M9 4h2"/></g>')
        s.add(f'<circle cx="10" cy="15.5" r=".9" fill="{fg}"/>')
        s.add(f'<circle class="dping" cx="15" cy="2.5" r="1.8" fill="{a}"/>')
        s.add(f'<circle cx="15" cy="2.5" r="1.8" fill="{a}"/>')
    elif kind == "browser":
        s.add(f'<g {stroke}><rect x="1" y="3" width="18" height="14" rx="2"/><path d="M1 7h18M5 11.5h5"/></g>')
        for cx in (3.6, 5.6, 7.6):
            s.add(f'<circle cx="{cx}" cy="5" r=".6" fill="{fg}"/>')
        s.add(f'<rect class="caret" x="11" y="9.8" width="1.3" height="3.4" fill="{a}"/>')
    elif kind == "nas":
        s.add(f'<g {stroke}><rect x="3" y="1" width="14" height="18" rx="2"/>'
              f'<path d="M6 5.5h5M6 10h5M6 14.5h5"/></g>')
        for i, cy in enumerate((5.5, 10, 14.5)):
            s.add(f'<circle class="blink" cx="13.8" cy="{cy}" r="1" fill="{a}" '
                  f'style="animation-delay:{i * 0.7:.1f}s"/>')
    elif kind == "net":
        nodes = [(3, 5), (3, 15), (10, 3), (10, 10), (10, 17), (17, 10)]
        edges = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5)]
        s.add(f'<g stroke="{fg}" stroke-width="1" stroke-opacity=".55">'
              + "".join(f'<path d="M{nodes[i][0]} {nodes[i][1]}L{nodes[j][0]} {nodes[j][1]}"/>' for i, j in edges)
              + "</g>")
        for x, y in nodes:
            s.add(f'<circle cx="{x}" cy="{y}" r="1.9" fill="{t["sunken"]}" stroke="{fg}" stroke-width="1.3"/>')
        s.add(f'<circle class="motion" r="1.3" fill="{a}"><animateMotion dur="3.6s" '
              f'repeatCount="indefinite" path="M3 5L10 10L17 10" keyPoints="0;1;1" keyTimes="0;.5;1" '
              f'calcMode="linear"/><animate attributeName="opacity" values="1;1;0;0" '
              f'keyTimes="0;.5;.55;1" dur="3.6s" repeatCount="indefinite"/></circle>')


def domains(theme: str) -> Svg:
    rows = (len(DOMAINS) + COLS - 1) // COLS
    s = Svg(W, rows * CH + (rows - 1) * GAP, ALT, theme)
    t = s.t
    s.css.append(
        "@keyframes blink{0%,100%{opacity:.25}50%{opacity:1}}.blink{animation:blink 2.6s ease-in-out infinite}"
        "@keyframes trace{0%{stroke-dashoffset:40}45%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-40}}"
        ".trace{stroke-dasharray:40;animation:trace 3s ease-in-out infinite}"
        "@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}.caret{animation:caret 1.1s step-end infinite}"
        "@keyframes dping{0%{transform:scale(1);opacity:.6}70%,100%{transform:scale(2.6);opacity:0}}"
        ".dping{transform-box:fill-box;transform-origin:center;animation:dping 2.8s cubic-bezier(0,0,.2,1) infinite}"
    )
    inner = CW - 2 * PAD
    for i, (icon, title, tools, items) in enumerate(DOMAINS):
        x = (i % COLS) * (CW + GAP)
        y = (i // COLS) * (CH + GAP)
        s.add(f'<g class="{s.rise(0.1 + i * 0.09)}"><g transform="translate({x:.1f} {y})">')
        s.rect(0.5, 0.5, CW - 1, CH - 1, rx=12, fill=t["panel"], stroke=t["line"])
        # icon tile
        s.rect(PAD, PAD, 38, 38, rx=9, fill=t["sunken"], stroke=t["line2"])
        s.add(f'<g transform="translate({PAD + 9} {PAD + 9})">')
        _icon(s, icon)
        s.add("</g>")
        s.text(CW - PAD, PAD + 14, f"{i + 1:02d}", font="mono", size=11, fill=t["text3"],
               anchor="end", tracking=0.1)
        # title + tools
        assert measure(title, "sans6", 17) <= inner, title
        assert measure(tools, "mono", 11) <= inner, tools
        s.text(PAD - 0.5, 86, title, font="sans6", size=17, tracking=-0.01)
        s.text(PAD, 106, tools, font="mono", size=11, fill=t["text3"])
        s.add(f'<line x1="{PAD}" y1="121.5" x2="{CW - PAD}" y2="121.5" stroke="{t["line"]}"/>')
        # projects
        # proof: project on the left, where it was done on the right
        for j, (item, src) in enumerate(items):
            iy = 147 + j * 23
            src_w = measure(src, "mono", 9.5, 0.08)
            assert measure(item, "sans", 13) <= inner - 14 - src_w - 10, item
            s.rect(PAD, iy - 6.5, 4, 4, rx=1, fill=t["accent"])
            s.text(PAD + 14, iy, item, font="sans", size=13, fill=t["text2"])
            s.text(CW - PAD, iy - 0.5, src, font="mono", size=9.5, fill=t["text3"],
                   anchor="end", tracking=0.08)
        s.add("</g></g>")
    return s


if __name__ == "__main__":
    for theme in THEMES:
        print("wrote", domains(theme).save("domains"))
