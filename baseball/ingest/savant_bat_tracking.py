"""Hitter-season bat tracking, batting lines and birth dates from public sources, saved as one small panel in the repo
so the bat-speed aging study rebuilds without a network.

Sources (public pages; a plain HTTP GET, one request at a time):
- Baseball Savant bat-tracking leaderboard, regular season, every hitter with a competitive swing, one CSV per season:
  https://baseballsavant.mlb.com/leaderboard/bat-tracking?gameType=Regular&minSwings=1&seasonStart=Y&seasonEnd=Y&type=batter&csv=true
  Columns used: swings_competitive, avg_bat_speed (mph, competitive swings), swing_length (ft).
- MLB Stats API season hitting lines (plate appearances, at-bats, hits, total bases, home runs):
  https://statsapi.mlb.com/api/v1/stats?stats=season&group=hitting&season=Y&sportId=1&playerPool=All&limit=3000&gameType=R
- MLB Stats API people (birth date), 100 ids per request: https://statsapi.mlb.com/api/v1/people?personIds=...

    uv run python -m baseball.ingest.savant_bat_tracking

Files: reports/outputs/bat-speed-aging-panel.json (one row per hitter-season with a competitive swing) and
market/savant/bat_tracking/manifest.json (URL, pull date and row count per source). The raw CSVs are not committed.
"""
from __future__ import annotations

import csv
import io
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "market" / "savant" / "bat_tracking"
PANEL = ROOT / "reports" / "outputs" / "bat-speed-aging-panel.json"
SEASONS = [2024, 2025, 2026]
UA = {"User-Agent": "Mozilla/5.0"}
SAVANT = ("https://baseballsavant.mlb.com/leaderboard/bat-tracking?attackZone=&batSide=&contactType=&count=&dateStart="
          "&dateEnd=&gameType=Regular&isHardHit=&minSwings=1&minGroupSwings=1&pitchType=&seasonStart={y}&seasonEnd={y}"
          "&team=&type=batter&csv=true")
STATS = "https://statsapi.mlb.com/api/v1/stats?stats=season&group=hitting&season={y}&sportId=1&playerPool=All&limit=3000&gameType=R"
PEOPLE = "https://statsapi.mlb.com/api/v1/people?personIds={ids}"


def _get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
        return r.read().decode("utf-8-sig")


def season_age(birth: str, season: int) -> int:
    """Age on June 30 of the season, the usual baseball season age. birth is YYYY-MM-DD."""
    y, m, d = (int(x) for x in birth.split("-"))
    return season - y - ((m, d) > (6, 30))


def pull() -> dict:
    RAW.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    man, rows = {}, {}
    for y in SEASONS:
        text = _get(SAVANT.format(y=y))
        if not text.lstrip().startswith('"'):
            raise RuntimeError(f"bat tracking {y}: not a CSV")
        (RAW / f"bat_tracking_{y}.csv").write_text(text)
        n = 0
        for r in csv.DictReader(io.StringIO(text)):
            n += 1
            rows[(int(r["id"]), y)] = dict(
                batter=int(r["id"]), name=r["name"], season=y, swings=int(r["swings_competitive"]),
                bat_speed=round(float(r["avg_bat_speed"]), 3), swing_length=round(float(r["swing_length"]), 3))
        man[f"bat_tracking_{y}.csv"] = {"url": SAVANT.format(y=y), "pulled": today, "rows": n}
        time.sleep(1.5)
        js = json.loads(_get(STATS.format(y=y)))
        splits = js["stats"][0]["splits"]
        for s in splits:
            k = (s["player"]["id"], y)
            if k in rows:
                st = s["stat"]
                rows[k].update(pa=st["plateAppearances"], ab=st["atBats"], hits=st["hits"], tb=st["totalBases"], hr=st["homeRuns"])
        man[f"hitting_{y}.json"] = {"url": STATS.format(y=y), "pulled": today, "rows": len(splits)}
        time.sleep(1.0)
    ids = sorted({k[0] for k in rows})
    birth = {}
    for i in range(0, len(ids), 100):
        js = json.loads(_get(PEOPLE.format(ids=",".join(str(x) for x in ids[i:i + 100]))))
        birth.update({p["id"]: p["birthDate"] for p in js["people"] if p.get("birthDate")})
        time.sleep(0.5)
    man["people.json"] = {"url": PEOPLE.format(ids="<the panel's ids, 100 per request>"), "pulled": today, "rows": len(birth)}
    out = []
    for (b, y), r in sorted(rows.items()):
        if b in birth and "pa" in r:
            r["birth"] = birth[b]
            r["age"] = season_age(birth[b], y)
            out.append(r)
    man["panel"] = {"file": "reports/outputs/bat-speed-aging-panel.json", "rows": len(out), "built": today}
    PANEL.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    (RAW / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    return man


if __name__ == "__main__":
    m = pull()
    print(json.dumps(m["panel"]))
