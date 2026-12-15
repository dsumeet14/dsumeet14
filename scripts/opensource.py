"""Render one clickable row per open-source repository I have contributed to.

Runs daily in .github/workflows/stats.yml:

    GITHUB_TOKEN=... python scripts/opensource.py dsumeet14

Local preview from a saved search response (gh api search/issues ... > file):

    python scripts/opensource.py dsumeet14 --from-json search.json
    python scripts/opensource.py dsumeet14 --from-json search.json --readme

Only repositories listed in REPOS below are shown, in that order. Pull requests
count when merged or still open; closed-unmerged ones are dropped. On any API
error the script exits non-zero and leaves the existing rows alone.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request
from html import escape

from design import THEMES, Svg, measure

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

REPOS = [
    ("medusajs/medusa", "Open-source commerce platform"),
    ("home-assistant/core", "Open-source home automation"),
    ("Workday/canvas-kit", "Workday's React design system"),
    ("OneBusAway/wayfinder", "Transit web app"),
    ("LibrePhotos/librephotos", "Self-hosted photo management"),
    ("vendurehq/vendure", "Headless commerce framework"),
]

W = 860
GAP = 10  # transparent space under each row so stacked rows breathe

# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------


def search(kind: str, params: dict, token: str) -> dict:
    url = f"https://api.github.com/search/{kind}?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": f"bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-opensource-rows",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "items" not in payload:
        raise RuntimeError(f"unexpected search response: {payload.get('message', payload)}")
    return payload


def fetch(login: str, token: str) -> list[dict]:
    q = f"author:{login} type:pr is:public -user:{login}"
    items: list[dict] = []
    for page in range(1, 4):
        payload = search("issues", {"q": q, "per_page": 100, "page": page}, token)
        items += payload["items"]
        if len(items) >= payload.get("total_count", 0) or not payload["items"]:
            break
    return items


def fetch_stats(token: str) -> list[dict]:
    """Star and fork counts for every repo in REPOS, in one search call."""
    q = " ".join(f"repo:{r}" for r, _ in REPOS)
    return search("repositories", {"q": q, "per_page": 100}, token)["items"]


def stats_by_repo(items: list[dict]) -> dict[str, tuple[int, int]]:
    return {i["full_name"].lower(): (i["stargazers_count"], i["forks_count"]) for i in items}


def compact(n: int) -> str:
    """92870 -> 92.9k, 372 -> 372."""
    if n < 1000:
        return str(n)
    return f"{n / 1000:.1f}".removesuffix(".0") + "k"


PREFIX = re.compile(r"^[a-z]+(\([^)]*\))?!?:\s*", re.I)


def clean_title(title: str) -> str:
    t = PREFIX.sub("", title.strip())
    return t[:1].upper() + t[1:]


def group(items: list[dict]) -> dict[str, list[dict]]:
    """{repo: [pr, ...]} for curated repos, merged first, newest first."""
    wanted = {r.lower(): r for r, _ in REPOS}
    out: dict[str, list[dict]] = {r: [] for r, _ in REPOS}
    for it in items:
        repo = it["repository_url"].split("/repos/", 1)[1]
        key = wanted.get(repo.lower())
        if not key:
            continue
        merged = bool((it.get("pull_request") or {}).get("merged_at"))
        if not merged and it["state"] != "open":
            continue  # closed without merging
        out[key].append(dict(number=it["number"], title=clean_title(it["title"]),
                             status="merged" if merged else "open",
                             created=it["created_at"], url=it["html_url"]))
    for prs in out.values():
        prs.sort(key=lambda p: p["created"], reverse=True)
        prs.sort(key=lambda p: p["status"] != "merged")
    return out


def slug(repo: str) -> str:
    return "oss-" + repo.lower().replace("/", "-")


# --------------------------------------------------------------------------
# Drawing
# --------------------------------------------------------------------------


def fit(s: str, font: str, size: float, max_w: float) -> str:
    if measure(s, font, size) <= max_w:
        return s
    words = s.rstrip("…").split()
    while words and measure(" ".join(words) + "…", font, size) > max_w:
        words.pop()
    return (" ".join(words) or s[:10]).rstrip(".,;:") + "…"


def merge_icon(x, y, colour) -> str:
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{colour}" stroke-width="1.5" '
            f'stroke-linecap="round"><circle cx="4" cy="3" r="1.9"/><circle cx="4" cy="13" r="1.9"/>'
            f'<circle cx="12" cy="10" r="1.9"/><path d="M4 4.9v6.2M4 4.9c0 3.3 3 5.1 6.1 5.1"/></g>')


def open_icon(x, y, colour) -> str:
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{colour}" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round"><circle cx="4" cy="3" r="1.9"/>'
            f'<circle cx="4" cy="13" r="1.9"/><circle cx="12" cy="13" r="1.9"/>'
            f'<path d="M4 4.9v6.2M12 11.1V7a2.5 2.5 0 0 0-2.5-2.5H7.2M8.9 2.8 7.2 4.5l1.7 1.7"/></g>')


def star_icon(x, y, colour) -> str:
    pts = []
    for k in range(10):
        r = 6.2 if k % 2 == 0 else 2.7
        a = math.radians(-90 + k * 36)
        pts.append(f"{6.5 + r * math.cos(a):.2f},{6.8 + r * math.sin(a):.2f}")
    return (f'<polygon transform="translate({x} {y})" points="{" ".join(pts)}" fill="none" '
            f'stroke="{colour}" stroke-width="1.3" stroke-linejoin="round"/>')


def fork_icon(x, y, colour) -> str:
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{colour}" stroke-width="1.3" '
            f'stroke-linecap="round"><circle cx="2.5" cy="2" r="1.6"/><circle cx="10.5" cy="2" r="1.6"/>'
            f'<circle cx="6.5" cy="12" r="1.6"/>'
            f'<path d="M2.5 3.6v1.2a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V3.6M6.5 6.8v3.6"/></g>')


def row(theme: str, repo: str, desc: str, prs: list[dict],
        stats: tuple[int, int] | None = None) -> Svg:
    if not prs:
        raise ValueError("row() needs at least one pull request")
    n = len(prs)
    ch = max(124 if stats else 104, n * 30 + 52)
    summary = ", ".join(f"{p['title']} (#{p['number']}, {p['status']})" for p in prs)
    counts = f", {compact(stats[0])} stars and {compact(stats[1])} forks" if stats else ""
    s = Svg(W, ch + GAP, f"{repo}, {desc}{counts}. My pull requests: {summary}", theme)
    t = s.t
    s.rect(0.5, 0.5, W - 1, ch - 1, rx=12, fill=t["panel"], stroke=t["line"])
    s.css.append(
        "@keyframes oss-ping{0%{transform:scale(1);opacity:.6}80%,100%{transform:scale(3);opacity:0}}"
        ".oss-ping{transform-box:fill-box;transform-origin:center;"
        "animation:oss-ping 2.4s cubic-bezier(0,0,.2,1) infinite}"
    )
    cy = ch / 2

    # left column: owner / repo / what it is
    owner, name = repo.split("/")
    # with a stats line the three text lines move up so the block stays centred
    dy = -10 if stats else 0
    s.add(f'<g class="{s.rise(0.05)}">')
    ow = s.text(24, cy - 21 + dy, owner, font="mono", size=12, fill=t["text3"], tracking=0.04)
    s.text(24 + ow + 4, cy - 21 + dy, "/", font="mono", size=12, fill=t["text3"])
    s.text(23, cy + 5 + dy, fit(name, "sans6", 20, 250), font="sans6", size=20, tracking=-0.01)
    s.text(24, cy + 27 + dy, fit(desc, "sans", 13.5, 250), font="sans", size=13.5, fill=t["text2"])
    s.add("</g>")
    if stats:
        sy = cy + 40
        s.add(f'<g class="{s.rise(0.14)}">')
        x = 24
        for icon, value in ((star_icon, stats[0]), (fork_icon, stats[1])):
            s.add(icon(x, sy - 11, t["text3"]))
            x += 19
            x += s.text(x, sy, compact(value), font="mono", size=12, fill=t["text2"]) + 18
        s.add("</g>")
    s.add(f'<line x1="290.5" y1="20" x2="290.5" y2="{ch - 20}" stroke="{t["line"]}"/>')

    # right column: one line per pull request. The status pill has one fixed
    # width so PR numbers line up across every row.
    right = 800
    lw = max(measure(w, "mono5", 10, 0.1) for w in ("MERGED", "OPEN")) + 14
    px = right - lw
    for i, p in enumerate(prs):
        by = cy - (n - 1) * 15 + i * 30 + 5
        s.add(f'<g class="{s.rise(0.18 + i * 0.12)}">')
        is_merged = p["status"] == "merged"
        if is_merged:
            s.add(merge_icon(312, by - 13, t["accent"]))
        else:
            s.add(open_icon(312, by - 13, t["text2"]))
            s.add(f'<circle class="oss-ping motion" cx="{326}" cy="{by - 12}" r="2.2" fill="{t["accent"]}"/>')
            s.add(f'<circle cx="{326}" cy="{by - 12}" r="2.2" fill="{t["accent"]}"/>')
        label = "MERGED" if is_merged else "OPEN"
        s.rect(px, by - 13, lw, 18, rx=9,
               fill=t["accent"] if is_merged else t["sunken"],
               stroke=None if is_merged else t["line2"],
               extra=' fill-opacity=".14"' if is_merged else "")
        s.text(px + lw / 2 + 0.5, by - 0.5, label, font="mono5", size=10, anchor="middle",
               fill=t["accent_text"] if is_merged else t["text2"], tracking=0.1)
        num = f"#{p['number']}"
        nw = measure(num, "mono", 12)
        s.text(px - 10, by, num, font="mono", size=12, fill=t["text3"], anchor="end")
        title_x = 340
        max_w = px - 10 - nw - 16 - title_x
        s.text(title_x, by, fit(p["title"], "sans", 14.5, max_w), font="sans", size=14.5)
        s.add("</g>")

    s.add(f'<path d="M{W - 34} {33}l9-9m-6.5 0h6.5v6.5" fill="none" stroke="{t["text3"]}" '
          f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    return s


def readme(login: str, grouped: dict[str, list[dict]], base: str = "assets") -> str:
    """README snippet. `base` should be a full URL: GitHub does not resolve relative
    paths in <source srcset>, so a relative base breaks the dark version."""
    lines = ["<p>"]
    for repo, desc in REPOS:
        prs = grouped[repo]
        if not prs:
            continue
        sl = slug(repo)
        # Kept generic: the README is static, so naming PRs or their status here
        # would go stale as soon as one merges or a new one opens.
        alt = escape(f"My pull requests to {repo} ({desc}).").replace("&#x27;", "'")
        href = f"https://github.com/{repo}/pulls?q=is%3Apr+author%3A{login}"
        lines.append(
            f'  <a href="{href}"><picture><source media="(prefers-color-scheme: dark)" '
            f'srcset="{base}/{sl}-dark.svg"><source media="(prefers-color-scheme: light)" '
            f'srcset="{base}/{sl}-light.svg"><img src="{base}/{sl}-light.svg" width="100%" '
            f'alt="{alt}"></picture></a>')
    lines.append("</p>")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("login")
    ap.add_argument("--from-json", help="raw search/issues response saved to a file")
    ap.add_argument("--stats-json", help="raw search/repositories response saved to a file")
    ap.add_argument("--readme", action="store_true", help="print the README snippet")
    ap.add_argument("--base", default="https://raw.githubusercontent.com/dsumeet14/dsumeet14/main/assets",
                    help="URL the README snippet loads the cards from")
    args = ap.parse_args()
    try:
        if args.from_json:
            with open(args.from_json) as fh:
                items = json.load(fh)["items"]
            repo_items = []
            if args.stats_json:
                with open(args.stats_json) as fh:
                    repo_items = json.load(fh)["items"]
        else:
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                raise RuntimeError("GITHUB_TOKEN is not set")
            items = fetch(args.login, token)
            repo_items = fetch_stats(token)
        grouped = group(items)
        stats = stats_by_repo(repo_items)
    except Exception as exc:  # keep the last good rows on any failure
        print(f"opensource: {exc}", file=sys.stderr)
        return 1

    if args.readme:
        print(readme(args.login, grouped, args.base))
        return 0
    for repo, desc in REPOS:
        prs = grouped[repo]
        if not prs:
            print(f"opensource: {repo}: no merged or open pull requests, nothing rendered")
            continue
        for theme in THEMES:
            path = row(theme, repo, desc, prs, stats.get(repo.lower())).save(slug(repo))
        print(f"opensource: {repo}: " + ", ".join(f"#{p['number']} {p['status']}" for p in prs)
              + f" -> {path.name.replace('-light', '-{dark,light}')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
