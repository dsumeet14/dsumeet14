"""Render the GitHub activity card from the contribution calendar.

Runs daily in .github/workflows/activity.yml:

    GITHUB_TOKEN=... python scripts/activity.py dsumeet14

For a local preview without a token:

    python scripts/activity.py dsumeet14 --fixture calendar.json

where calendar.json is a list of {"date": "YYYY-MM-DD", "contributionCount": n}.
On any API error the script exits non-zero and leaves the existing cards alone.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timezone

from design import THEMES, Svg, live_dot, measure

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(login: str, token: str) -> list[dict]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-activity-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors") or not payload.get("data", {}).get("user"):
        raise RuntimeError(f"GraphQL error: {payload.get('errors') or 'user not found'}")
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [d for w in weeks for d in w["contributionDays"]]


def summarize(days: list[dict], today: date) -> dict:
    days = sorted((d for d in days if date.fromisoformat(d["date"]) <= today), key=lambda d: d["date"])
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    # The current streak survives a quiet "today": count back from yesterday.
    i = len(counts) - 1
    if counts and counts[i] == 0:
        i -= 1
    current = 0
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return dict(total=sum(counts), active=sum(1 for c in counts if c), longest=longest,
                current=current)


def card(theme: str, stats: dict | None, today: date | None) -> Svg:
    """`stats=None` renders a placeholder (dashes) until the first workflow run."""
    if stats is None:
        tiles = [(label, "\u2014", "") for label in
                 ("CONTRIBUTIONS", "ACTIVE DAYS", "LONGEST STREAK", "CURRENT STREAK")]
    else:
        tiles = [
            ("CONTRIBUTIONS", f"{stats['total']:,}", ""),
            ("ACTIVE DAYS", f"{stats['active']:,}", ""),
            ("LONGEST STREAK", f"{stats['longest']:,}", "days" if stats["longest"] != 1 else "day"),
            ("CURRENT STREAK", f"{stats['current']:,}", "days" if stats["current"] != 1 else "day"),
        ]
    s = Svg(860, 150, "GitHub activity, last 12 months: " + ", ".join(
        f"{label.lower()} {num} {unit}".strip() for label, num, unit in tiles), theme)
    t = s.t
    s.panel()
    col = 796 / 4
    for i, (label, num, unit) in enumerate(tiles):
        x = 32 + i * col + (0 if i == 0 else 24)
        if i:
            s.add(f'<line x1="{32 + i * col}" y1="28" x2="{32 + i * col}" y2="96" stroke="{t["line"]}"/>')
        s.add(f'<g class="{s.rise(0.1 + i * 0.1)}">')
        s.text(x, 44, label, font="mono", size=11.5, fill=t["text3"], tracking=0.14)
        nw = s.text(x - 1, 88, num, font="sans6", size=36, tracking=-0.02)
        if unit:
            s.text(x + nw + 6, 88, unit, font="sans", size=14, fill=t["text2"])
        if i == 3 and stats and stats["current"]:
            live_dot(s, x + measure(label, "mono", 11.5, 0.14) + 8, 40, r=3)
        s.add("</g>")
    s.add(f'<line x1="32" y1="114.5" x2="828" y2="114.5" stroke="{t["line"]}"/>')
    s.text(32, 136, "LAST 12 MONTHS", font="mono", size=11.5, fill=t["text3"], tracking=0.14)
    stamp = f"UPDATED {today.strftime('%d %b %Y').upper()}" if today else "UPDATES DAILY"
    s.text(828, 136, stamp, font="mono", size=11.5,
           fill=t["text3"], anchor="end", tracking=0.14)
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("login")
    ap.add_argument("--fixture")
    ap.add_argument("--placeholder", action="store_true", help="render dashes, no API call")
    args = ap.parse_args()
    today = datetime.now(timezone.utc).date()
    if args.placeholder:
        for theme in THEMES:
            print("wrote", card(theme, None, None).save("activity"))
        return 0
    try:
        if args.fixture:
            with open(args.fixture) as fh:
                days = json.load(fh)
        else:
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                raise RuntimeError("GITHUB_TOKEN is not set")
            days = fetch(args.login, token)
    except Exception as exc:  # keep the last good card on any failure
        print(f"activity: {exc}", file=sys.stderr)
        return 1
    stats = summarize(days, today)
    print(f"activity: {stats}")
    for theme in THEMES:
        print("wrote", card(theme, stats, today).save("activity"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
