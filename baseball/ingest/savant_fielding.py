"""Outfield defense leaderboards from Baseball Savant, pulled one CSV per season for the outfield defense study.

Sources (all public pages; a plain HTTP GET, one request at a time):
- Catch probability leaderboard (outfielders; Outs Above Average and the outs and opportunities in each star band):
  https://baseballsavant.mlb.com/leaderboard/catch_probability?type=player&min=0&year=Y&total=&csv=true
  Columns used: oaa, n_fieldout_Nstars, n_opp_Nstars for N = 1..5 (5 stars = 0-25% catch probability,
  4 = 26-50%, 3 = 51-75%, 2 = 76-90%, 1 = 91-95%; Savant's bands).
- Outfield jump leaderboard (feet covered in the right direction in the first 3 seconds, against the league, split
  into reaction 0-1.5 s, burst 1.5-3 s and route; plays of 2 stars or harder):
  https://baseballsavant.mlb.com/leaderboard/outfield_jump?year=Y&min=0&csv=true
- Outs Above Average leaderboard (every fielder; primary position and Savant's fielding runs prevented):
  https://baseballsavant.mlb.com/leaderboard/outs_above_average?type=Fielder&startYear=Y&endYear=Y&...&csv=true
- Sprint speed leaderboard (ft/s on competitive runs, with the player's age and position):
  https://baseballsavant.mlb.com/leaderboard/sprint_speed?year=Y&min=0&csv=true

    uv run python -m baseball.ingest.savant_fielding            (every season 2016-2026 that is missing)
    uv run python -m baseball.ingest.savant_fielding --refresh  (re-pull everything)

Files: market/savant/fielding/<source>_<year>.csv (not committed; re-pullable) and manifest.json (URL, pull date and
row count per file; committed).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "market" / "savant" / "fielding"
SEASONS = list(range(2016, 2027))
UA = {"User-Agent": "Mozilla/5.0"}
URLS = {
    "catch_prob": "https://baseballsavant.mlb.com/leaderboard/catch_probability?type=player&min=0&year={y}&total=&csv=true",
    "jump": "https://baseballsavant.mlb.com/leaderboard/outfield_jump?year={y}&min=0&csv=true",
    "oaa": ("https://baseballsavant.mlb.com/leaderboard/outs_above_average?type=Fielder&startYear={y}&endYear={y}"
            "&split=no&team=&range=year&min=0&pos=&roles=&viz=hide&csv=true"),
    "sprint": "https://baseballsavant.mlb.com/leaderboard/sprint_speed?year={y}&position=&team=&min=0&csv=true",
}


def _get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8-sig")


def pull(refresh: bool = False, seasons=SEASONS) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    mpath = OUT / "manifest.json"
    man = json.loads(mpath.read_text()) if mpath.exists() else {}
    for y in seasons:
        for name, url in URLS.items():
            f = OUT / f"{name}_{y}.csv"
            if f.exists() and not refresh:
                continue
            text = _get(url.format(y=y))
            if not text.lstrip().startswith('"'):
                raise RuntimeError(f"{name} {y}: not a CSV")
            f.write_text(text)
            n = sum(1 for _ in csv.reader(io.StringIO(text))) - 1
            man[f.name] = {"url": url.format(y=y), "pulled": date.today().isoformat(), "rows": n}
            time.sleep(1.5)
    mpath.write_text(json.dumps(dict(sorted(man.items())), indent=1))
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    m = pull(a.refresh)
    print(f"{len(m)} files in {OUT}")
