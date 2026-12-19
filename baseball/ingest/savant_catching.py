"""Catcher defense leaderboards from Baseball Savant, one CSV per season, for the catcher defense study.

Sources (all public pages; a plain HTTP GET, one request at a time):
- Catcher blocking (pitches received with a block chance, passed balls + wild pitches against the expected number by
  difficulty, blocks above average, blocking runs rounded to a whole run):
  https://baseballsavant.mlb.com/leaderboard/catcher-blocking?game_type=Regular&n=1&season_start=Y&season_end=Y&...&csv=true
- Catcher throwing (steal attempts, caught stealing above average, stealing runs, pop time, exchange, arm strength):
  https://baseballsavant.mlb.com/leaderboard/catcher-throwing?game_type=Regular&n=1&season_start=Y&season_end=Y&...&csv=true
- Catcher framing (called pitches, framing runs in total and by zone; Savant lists a catcher from its own minimum):
  https://baseballsavant.mlb.com/leaderboard/catcher-framing?type=catcher&seasonStart=Y&seasonEnd=Y&team=&min=1&...&csv=true

Savant has blocking and throwing from 2018 (earlier seasons come back as a header with no rows and are skipped).

    uv run python -m baseball.ingest.savant_catching            (every season 2018-2026 that is missing)
    uv run python -m baseball.ingest.savant_catching --refresh  (re-pull everything)

Files: market/savant/catching/<source>_<year>.csv (not committed; re-pullable) and manifest.json (URL, pull date and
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
OUT = ROOT / "market" / "savant" / "catching"
SEASONS = list(range(2018, 2027))
UA = {"User-Agent": "Mozilla/5.0"}
_LB = "game_type=Regular&n=1&season_end={y}&season_start={y}&split=no&team=&type=Cat&with_team_only=1&csv=true"
URLS = {
    "blocking": "https://baseballsavant.mlb.com/leaderboard/catcher-blocking?" + _LB,
    "throwing": "https://baseballsavant.mlb.com/leaderboard/catcher-throwing?" + _LB,
    "framing": ("https://baseballsavant.mlb.com/leaderboard/catcher-framing?type=catcher&seasonStart={y}&seasonEnd={y}"
                "&team=&min=1&sortColumn=rv_tot&sortDirection=desc&csv=true"),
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
            n = sum(1 for _ in csv.reader(io.StringIO(text))) - 1
            time.sleep(1.5)
            if n <= 0:
                continue
            f.write_text(text)
            man[f.name] = {"url": url.format(y=y), "pulled": date.today().isoformat(), "rows": n}
    mpath.write_text(json.dumps(dict(sorted(man.items())), indent=1))
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    m = pull(a.refresh)
    print(f"{len(m)} files in {OUT}")
