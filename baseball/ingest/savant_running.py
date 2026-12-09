"""Running-game data from public sources, saved in the repo so the stolen-base study rebuilds without a network.

Sources (all public pages; pulled with a plain HTTP GET, one request at a time):
- Baseball Savant basestealing run value leaderboard, runners (every runner with an opportunity, one CSV per season):
  https://baseballsavant.mlb.com/leaderboard/basestealing-run-value?type=Batter&season_start=Y&season_end=Y&n=0&csv=true
  Columns used: n_init (times on base with the next base open, Savant's "opportunities"), n_sb, n_cs, n_pk (picked off),
  runs_stolen_on_running_act (Savant's run value of the runner's steals, caught stealings and pickoffs).
- Baseball Savant sprint speed leaderboard (ft/s on competitive runs): .../leaderboard/sprint_speed?year=Y&min=0&csv=true
- Baseball Savant catcher pop time leaderboard: .../leaderboard/poptime?year=Y&min2b=1&min3b=0&csv=true
- MLB Stats API team hitting by season (stolen bases, caught stealing, games):
  https://statsapi.mlb.com/api/v1/teams/stats?season=Y&group=hitting&stats=season&sportIds=1

    uv run python -m baseball.ingest.savant_running            (every season 2016-2026 that is missing)
    uv run python -m baseball.ingest.savant_running --refresh  (re-pull everything)

Files: market/savant/running/<source>_<year>.csv and manifest.json (URL, pull date and row count per file).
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
OUT = ROOT / "market" / "savant" / "running"
SEASONS = list(range(2016, 2027))
UA = {"User-Agent": "Mozilla/5.0"}
URLS = {
    "runners": ("https://baseballsavant.mlb.com/leaderboard/basestealing-run-value?game_type=Regular&n=0"
                "&season_end={y}&season_start={y}&split=no&team=&type=Batter&with_team_only=1&csv=true"),
    "sprint": "https://baseballsavant.mlb.com/leaderboard/sprint_speed?year={y}&position=&team=&min=0&csv=true",
    "poptime": "https://baseballsavant.mlb.com/leaderboard/poptime?year={y}&team=&min2b=1&min3b=0&csv=true",
}
STATSAPI = "https://statsapi.mlb.com/api/v1/teams/stats?season={y}&group=hitting&stats=season&sportIds=1"


def _get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8-sig")


def _team_rows(y: int) -> list[dict]:
    js = json.loads(_get(STATSAPI.format(y=y)))
    rows = []
    for s in js["stats"][0]["splits"]:
        st = s["stat"]
        rows.append({"season": y, "team": s["team"]["name"], "games": st["gamesPlayed"], "sb": st["stolenBases"],
                     "cs": st["caughtStealing"], "plate_appearances": st["plateAppearances"]})
    return rows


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
        f = OUT / f"teams_{y}.csv"
        if refresh or not f.exists():
            rows = _team_rows(y)
            with f.open("w", newline="") as h:
                w = csv.DictWriter(h, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            man[f.name] = {"url": STATSAPI.format(y=y), "pulled": date.today().isoformat(), "rows": len(rows)}
            time.sleep(1.0)
    mpath.write_text(json.dumps(dict(sorted(man.items())), indent=1))
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    m = pull(a.refresh)
    print(f"{len(m)} files in {OUT}")
