"""Redraws every profile graphic in one colour theme.

Usage: python scripts/theme.py [theme-name]
With no name it picks a random theme that differs from the current one.
Set GITHUB_TOKEN to refresh the contribution numbers as well.
"""
import json
import os
import random
import sys
from pathlib import Path

import art
import cards
import contributions
import game

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "assets" / "theme.json"

# A deep ground, a near-white and four soft pastels (a leads). One is picked at random every night.
KEYS = ("ground", "panel", "line", "paper", "muted", "a", "b", "c", "d")
THEMES = {name: dict(zip(KEYS, ("#" + h for h in row.split()))) for name, row in {
    "royal":    "10182B 1A2540 33426A F4F6FB A9B4CE 7FA6FF FF9F8F 7FD1C0 C3A9F5",
    "graphite": "17181B 232529 3C3F47 F5F5F4 ABAEB6 F2B880 E98F82 8CC7A6 8FB4E8",
    "forest":   "0F2420 19342E 32544C F3F7F0 A8BFB6 92D6AA F2AA80 F1D38A 8CC4D9",
    "berry":    "231829 34253D 554162 F8F1F7 BFAEC6 F29FB9 F5B98C A6D6B8 B6ACF0",
}.items()}


def main():
    current = json.loads(STATE.read_text())["name"] if STATE.exists() else None
    name = sys.argv[1] if len(sys.argv) > 1 else random.choice([n for n in THEMES if n != current])
    if name not in THEMES:
        raise SystemExit(f"Unknown theme {name!r}. Choose from: {', '.join(THEMES)}")
    theme = THEMES[name]

    files = art.draw_all(theme) | cards.draw_all(theme)
    login = os.environ.get("GITHUB_REPOSITORY_OWNER", "Yash-041")
    days = contributions.load(login, ROOT / "assets" / "contributions.json")
    files |= game.draw(theme, days)
    for filename, svg in files.items():
        (ROOT / "assets" / filename).write_text(svg, encoding="utf-8", newline="\n")

    STATE.write_text(json.dumps({"name": name}) + "\n", newline="\n")
    print(current, "->", name)


if __name__ == "__main__":
    main()
