"""Extract: one game date of Statcast from Baseball Savant's CSV export, and the day's schedule from the MLB Stats
API, landed untouched. The landing folder keeps the exact bytes received (gzipped) and a manifest with their hash."""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests

from .config import FIXTURES, GAME_TYPES, Settings

SAVANT = "https://baseballsavant.mlb.com/statcast_search/csv"
SCHEDULE = "https://statsapi.mlb.com/api/v1/schedule"
HEADERS = {"User-Agent": "Mozilla/5.0 (statcast-daily pipeline)"}


@dataclass(frozen=True)
class Landed:
    game_date: str
    csv_gz: Path
    schedule: Path
    manifest: Path
    rows: int
    games: int


def savant_params(game_date: str) -> dict:
    """One date, regular season and postseason, one row per pitch. player_type=pitcher makes player_name the
    pitcher (the export's default names the batter). Savant caps an export at 25,000 rows; a full day is about
    4,500, and a cut file would miss games, which the games check stops."""
    return {"all": "true", "type": "details", "player_type": "pitcher", "game_date_gt": game_date,
            "game_date_lt": game_date, "hfGT": "|".join(GAME_TYPES) + "|"}


def _get(url: str, params: dict, tries: int = 4, timeout: int = 120) -> requests.Response:
    """GET with exponential backoff. Airflow retries the task as well; this covers a dropped connection mid-call."""
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(2 ** i * 5)
    raise RuntimeError("unreachable")


def fetch_statcast(game_date: str) -> bytes:
    return _get(SAVANT, savant_params(game_date)).content


def fetch_schedule(game_date: str) -> dict:
    return _get(SCHEDULE, {"sportId": 1, "date": game_date, "gameType": ",".join(GAME_TYPES)}).json()


def final_games(schedule: dict) -> list[int]:
    """game_pks that were played to a decision that day (completed early counts; postponed and suspended don't)."""
    out = []
    for d in schedule.get("dates", []):
        for g in d.get("games", []):
            st = g.get("status", {})
            if st.get("abstractGameState") == "Final" and st.get("detailedState") not in ("Postponed", "Cancelled"):
                out.append(int(g["gamePk"]))
    return sorted(set(out))


def _count_rows(raw: bytes) -> int:
    text = raw.decode("utf-8-sig", errors="replace").strip()
    return max(0, len(text.splitlines()) - 1) if text else 0


def land(settings: Settings, game_date: str, raw: bytes, schedule: dict, source: str) -> Landed:
    """Write the day's files. Re-landing a date replaces that date's folder and nothing else."""
    folder = settings.landing(game_date)
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    csv_gz = folder / "statcast.csv.gz"
    with gzip.open(csv_gz, "wb") as f:   # gzip of the exact bytes: decompressing gives back the download
        f.write(raw)
    sched = folder / "schedule.json"
    sched.write_text(json.dumps(schedule, indent=1))
    rows, games = _count_rows(raw), len(final_games(schedule))
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps({
        "game_date": game_date, "source": source, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
        "rows": rows, "final_games": games, "landed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }, indent=1))
    return Landed(game_date, csv_gz, sched, manifest, rows, games)


def extract(settings: Settings, game_date: str, fixture: bool = False) -> Landed:
    """Download (or, with fixture=True, copy the saved fixture for) one game date and land it."""
    if fixture:
        src = FIXTURES / game_date
        if not src.exists():
            raise FileNotFoundError(f"no fixture for {game_date} in {FIXTURES}")
        raw = gzip.decompress((src / "statcast.csv.gz").read_bytes())
        schedule = json.loads((src / "schedule.json").read_text())
        return land(settings, game_date, raw, schedule, source=f"fixture:{game_date}")
    raw = fetch_statcast(game_date)
    schedule = fetch_schedule(game_date)
    return land(settings, game_date, raw, schedule, source=SAVANT)
