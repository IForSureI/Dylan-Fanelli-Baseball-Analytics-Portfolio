"""Pitch-level Statcast for Triple-A (and the matching MLB seasons) from Baseball Savant's search CSVs, one day a file.

Sources (public pages; plain HTTP GETs, a few at a time, with retries):
- Triple-A: Baseball Savant Minors Search, pitch detail CSV
  https://baseballsavant.mlb.com/statcast-search-minors/csv?all=true&type=details&minors=true&hfLevel=AAA|&hfGT=R|
      &hfSea=Y|&player_type=pitcher&game_date_gt=D&game_date_lt=D
  The query returns rows only with `minors=true` and the season in `hfSea`; without them it answers 200 with a header
  and no pitches. The Triple-A file covers every park from 2023 (2,224 games with pitches that season), which is why the study starts there.
- MLB: Baseball Savant Statcast Search, the same CSV for the same days
  https://baseballsavant.mlb.com/statcast_search/csv?all=true&type=details&hfGT=R|&hfSea=Y|&player_type=pitcher
      &game_date_gt=D&game_date_lt=D

One row is one pitch. One request is one day (4,000 to 5,000 pitches), well under Savant's cap on rows per query.
Regular season only (game type R). I keep the columns the translation study uses and drop the rest.

    uv run python -m baseball.ingest.savant_minors 2023 2024 2025 2026            (both levels, missing days only)
    uv run python -m baseball.ingest.savant_minors 2026 --level AAA --workers 3

Files: data/minors/<LEVEL>/<date>.parquet (not committed; re-pullable) and market/savant/minors/manifest.json
(URL pattern, pull dates, days and pitch counts per level and season; committed).
"""
from __future__ import annotations

import argparse
import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "minors"
MANIFEST = ROOT / "market" / "savant" / "minors" / "manifest.json"
UA = {"User-Agent": "Mozilla/5.0"}
LEVELS = ("AAA", "MLB")
URLS = {
    "AAA": ("https://baseballsavant.mlb.com/statcast-search-minors/csv?all=true&type=details&minors=true&hfLevel=AAA%7C"
            "&hfGT=R%7C&hfSea={y}%7C&player_type=pitcher&game_date_gt={d}&game_date_lt={d}"),
    "MLB": ("https://baseballsavant.mlb.com/statcast_search/csv?all=true&type=details&hfGT=R%7C&hfSea={y}%7C"
            "&player_type=pitcher&game_date_gt={d}&game_date_lt={d}"),
}
# The window is wider than any regular season in 2023-26 (the earliest opener is Mar. 18, 2025 in Tokyo; Triple-A
# ends in late September). Days without games come back empty and are recorded as zero rows.
WINDOW = ((3, 15), (10, 6))
KEEP = ["game_date", "game_pk", "game_type", "home_team", "away_team", "inning", "inning_topbot", "at_bat_number",
        "pitch_number", "pitcher", "batter", "player_name", "stand", "p_throws", "age_pit", "age_bat",
        "pitch_type", "release_speed", "release_spin_rate", "release_extension", "pfx_x", "pfx_z", "arm_angle",
        "api_break_z_with_gravity", "plate_x", "plate_z", "sz_top", "sz_bot", "zone", "balls", "strikes",
        "description", "events", "type", "bb_type", "launch_speed", "launch_angle",
        "estimated_woba_using_speedangle", "woba_value", "woba_denom", "bat_speed", "swing_length"]
MAX_ROWS = 24_000  # a day at or above this would mean Savant cut the answer off


def days(season: int) -> list[str]:
    (m0, d0), (m1, d1) = WINDOW
    d, end, out = date(season, m0, d0), date(season, m1, d1), []
    while d <= end:
        out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def day_url(level: str, day: str) -> str:
    return URLS[level].format(y=day[:4], d=day)


def day_path(level: str, day: str) -> Path:
    return DATA / level / f"{day}.parquet"


def parse(text: str) -> pd.DataFrame:
    """The CSV text of one query as a frame with the kept columns (missing ones added empty)."""
    df = pd.read_csv(io.StringIO(text), low_memory=False)
    for c in KEEP:
        if c not in df.columns:
            df[c] = pd.NA
    df = df[KEEP].copy()
    num = [c for c in KEEP if c not in ("game_date", "game_type", "home_team", "away_team", "inning_topbot", "player_name",
                                         "stand", "p_throws", "pitch_type", "description", "events", "type", "bb_type")]
    for c in num:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")
    for c in set(KEEP) - set(num):
        df[c] = df[c].astype("object").where(df[c].notna(), None)
    return df


def _get(url: str, tries: int = 5) -> str:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read().decode("utf-8-sig")
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))
    return ""


def pull_day(level: str, day: str, refresh: bool = False) -> tuple[str, int, bool]:
    """Pull one day. Returns (day, rows, was_cached)."""
    path = day_path(level, day)
    if path.exists() and not refresh:
        return day, len(pd.read_parquet(path, columns=["game_pk"])), True
    df = parse(_get(day_url(level, day)))
    if len(df) >= MAX_ROWS:
        raise RuntimeError(f"{level} {day}: {len(df)} rows, at Savant's cap; split the day")
    if len(df) and set(df.game_type.dropna()) - {"R"}:
        raise RuntimeError(f"{level} {day}: game types {set(df.game_type.dropna())}, wanted R only")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    df.to_parquet(tmp, index=False)
    tmp.rename(path)
    return day, len(df), False


def pull(seasons: list[int], levels=LEVELS, workers: int = 3, refresh: bool = False, today: str | None = None) -> dict:
    today = today or date.today().isoformat()
    man = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for level in levels:
        for y in seasons:
            todo = [d for d in days(y) if d < today]
            with ThreadPoolExecutor(workers) as ex:
                res = list(ex.map(lambda d: pull_day(level, d, refresh), todo))
            new = [r for r in res if not r[2]]
            key = f"{level}_{y}"
            prev = man.get(key, {})
            man[key] = {
                "level": level, "season": y, "url": URLS[level].replace("{y}", str(y)).replace("{d}", "<date>"),
                "window": [todo[0], todo[-1]], "days_with_games": sum(r[1] > 0 for r in res),
                "pitches": int(sum(r[1] for r in res)),
                "pulled": today if new or "pulled" not in prev else prev["pulled"],
            }
            print(f"{key}: {man[key]['days_with_games']} days with games, {man[key]['pitches']:,} pitches "
                  f"({len(new)} days pulled now)", flush=True)
            MANIFEST.parent.mkdir(parents=True, exist_ok=True)
            MANIFEST.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    return man


def load(level: str, season: int, columns: list[str] | None = None) -> pd.DataFrame:
    """Every pulled day of one level and season as one frame."""
    files = sorted((DATA / level).glob(f"{season}-*.parquet"))
    if not files:
        raise FileNotFoundError(f"No {level} {season} days in {DATA / level}. Run: uv run python -m baseball.ingest.savant_minors {season}")
    parts = [pd.read_parquet(f, columns=columns) for f in files]
    parts = [p for p in parts if len(p)]
    df = pd.concat(parts, ignore_index=True)
    df["season"] = season
    df["level"] = level
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seasons", nargs="+", type=int)
    ap.add_argument("--level", choices=LEVELS)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    pull(a.seasons, levels=(a.level,) if a.level else LEVELS, workers=a.workers, refresh=a.refresh)
