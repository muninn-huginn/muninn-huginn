"""Print the profile art: python3 studio/build.py. Standard library only; needs GITHUB_TOKEN or a logged-in gh."""
import json
import math
import os
import subprocess
import urllib.request
from pathlib import Path

from cards import CARDS
from screen import Screen

USER = "muninn-huginn"
FACTS = [("name", "Arnon K."), ("does", "makes slow things fast"), ("gpu", "21.7 → 12.0 ms"),
         ("grep", "up to 41x faster"), ("writes", "hiddeneuron.com")]
ROOT = Path(__file__).resolve().parent.parent


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    query = (f'{{user(login:"{USER}"){{contributionsCollection{{contributionCalendar{{totalContributions '
             "weeks{contributionDays{contributionCount}}}}}}")
    request = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                     {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise SystemExit(f"GitHub refused the query: {answer['errors']}")
    calendar = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return calendar["totalContributions"], [sum(day["contributionCount"] for day in week["contributionDays"])
                                            for week in calendar["weeks"]]


def portrait(screen, left, top):
    """The profile picture in characters. A band of light crosses it, one diagonal at a time."""
    art = json.loads((ROOT / "studio/odin.json").read_text())
    size, cell, line, band, period = 100 / 6, 10, 20, 5, 9
    colors = {"d": "deep", "s": "slate", "g": "gold"}
    bands = {}
    for r, (row, tone) in enumerate(zip(art["rows"], art["tone"])):
        for key, color in colors.items():
            string = "".join(c if t == key else " " for c, t in zip(row, tone)).rstrip()
            start = len(string) - len(string.lstrip())
            if string:
                screen.put(left + start * cell, top + r * line, string[start:], size, color)
        for c, (char, t) in enumerate(zip(row, tone)):
            if t != " ":
                bands.setdefault((c + r) // band, {}).setdefault((r, t == "g"), []).append((c, char))
    for k, runs in sorted(bands.items()):
        screen.body.append(f'<g class="moving"><g{screen.during(1 + k * .09, 1 + k * .09 + .27, period)}>')
        for (r, golden), cells in runs.items():
            first = cells[0][0]
            string = [" "] * (cells[-1][0] - first + 1)
            for c, char in cells:
                string[c - first] = char
            screen.put(left + first * cell, top + r * line, "".join(string), size, "glow" if golden else "mist")
        screen.body.append("</g></g>")


def year(screen, weeks, left, bottom, width, rows=9):
    """One column of characters per week, denser towards the top; the busiest weeks are tipped in gold."""
    cell, peak = width / len(weeks), max(weeks)
    size, ramp = cell / .6, ".:-=+*#%@"
    heights = [math.ceil(math.sqrt(week / peak) * rows) for week in weeks]
    for level in range(rows):
        for color, chosen in (("slate", lambda h: h > level and not (h >= rows - 2 and level == h - 1)),
                              ("gold", lambda h: h >= rows - 2 and level == h - 1)):
            string = "".join(ramp[level] if chosen(h) else " " for h in heights).rstrip()
            if string:
                screen.put(left, bottom - level * size, string, size, color)


def header(total, weeks):
    screen = Screen(1520, 760, f"{USER}: {FACTS[0][1]} {FACTS[1][1]}")
    portrait(screen, 14, 38)
    left, size, line = 985, 25, 38
    screen.put(left, 118, USER, size, "gold")
    screen.put(left, 118 + line * .8, "─" * 34, size, "deep")
    for i, (key, value) in enumerate(FACTS):
        y = 118 + line * (2 + i)
        screen.put(left, y, key, size, "slate")
        screen.put(left + 8 * 15, y, value, size, "mist")
    year(screen, weeks, left, 628, 510)
    screen.put(left, 676, f"{total:,} contributions", size, "mist")
    screen.put(left + (len(f"{total:,} contributions") + 1) * 15, 676, "█", size, "gold", screen.during(0, .6, 1.2))
    return screen.render()


def main():
    total, weeks = fetch()
    if not any(weeks):
        raise SystemExit("GitHub returned an empty year; keeping the current art.")
    (ROOT / "art").mkdir(exist_ok=True)
    (ROOT / "art/header.svg").write_text(header(total, weeks))
    for name, draw in CARDS.items():
        (ROOT / f"art/{name}.svg").write_text(draw())


if __name__ == "__main__":
    main()
