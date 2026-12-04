"""Validate a landed day before anything is loaded. Each check returns a Check; any failure stops the load and the
day's data-quality report says which check failed and by how much.

Checks have two levels. A warning loads the day and flags it in the run report; a failure stops the load. The
statistical checks (nulls, ranges, pitches per game) warn at what an unusual real day looks like and fail only past
what 2024-26 never reached: on all 626 regular-season and postseason days of 2024-26 (data/raw), the failure
limits stop no day and the warning limits flag 21 (scripts/pipeline_dq_backtest.py, run Dec. 3, 2026). Structural checks (schema, missing or extra games, duplicate pitch
keys) fail outright.

Statcast carries rare tracking glitches (2024-26 has a plate_z of -57.6 ft and a plate_x of 35.0 ft), so the range
check counts the share of pitches outside physical limits. Staging nulls those values and flags the row, which keeps
the dbt range tests on the typed layer strict."""
from __future__ import annotations

import gzip
import io
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

from .extract import final_games

PITCH_KEY = ["game_pk", "at_bat_number", "pitch_number"]

# The columns the models read. A missing one is a schema change upstream and stops the run.
REQUIRED = [
    "game_pk", "game_date", "game_type", "at_bat_number", "pitch_number", "pitcher", "batter", "player_name",
    "home_team", "away_team", "inning", "inning_topbot", "balls", "strikes", "outs_when_up", "stand", "p_throws",
    "pitch_type", "pitch_name", "description", "events", "type", "zone",
    "release_speed", "release_spin_rate", "spin_axis", "release_extension", "release_pos_x", "release_pos_z",
    "pfx_x", "pfx_z", "plate_x", "plate_z", "sz_top", "sz_bot",
    "launch_speed", "launch_angle", "bb_type", "estimated_woba_using_speedangle", "woba_value", "woba_denom",
    "delta_run_exp",
]
INTEGER = ["game_pk", "at_bat_number", "pitch_number", "pitcher", "batter", "inning", "balls", "strikes", "outs_when_up"]
NUMERIC = ["release_speed", "release_spin_rate", "spin_axis", "release_extension", "release_pos_x", "release_pos_z",
           "pfx_x", "pfx_z", "plate_x", "plate_z", "launch_speed", "launch_angle", "zone"]

# Physical limits. The same numbers drive the staging model's outlier flag (pipeline/dbt/dbt_project.yml vars).
RANGES = {
    "release_speed": (20.0, 110.0),     # mph; position-player eephus pitches reach the low 20s
    "release_spin_rate": (0.0, 4000.0),  # rpm
    "plate_x": (-6.0, 6.0),             # ft from the middle of the plate
    "plate_z": (-3.0, 10.0),            # ft above the ground
    "release_extension": (2.0, 10.0),    # ft
}
OUT_OF_RANGE = (0.001, 0.01)   # (warn, fail) share of a day's pitches outside a limit

# (warn, fail) share of nulls per column. Pitches the system didn't track (automatic balls, some intentional walks)
# carry no velocity: about 0.4% of 2024-26 pitches lack release_speed, and the worst day (May 23, 2024) lacked 7.2%.
MAX_NULL = {"game_pk": (0.0, 0.0), "at_bat_number": (0.0, 0.0), "pitch_number": (0.0, 0.0), "pitcher": (0.0, 0.0),
            "batter": (0.0, 0.0), "description": (0.0, 0.0), "release_speed": (0.03, 0.10),
            "plate_x": (0.03, 0.10), "plate_z": (0.03, 0.10), "release_spin_rate": (0.05, 0.20)}

# Pitches per game: warn outside the first pair, fail outside the second. 2024-26 ran from 143 (a shortened game,
# Apr. 25, 2024) to 633 (the 18-inning World Series Game 3, Oct. 27, 2025).
PITCHES_PER_GAME = (100, 500)
PITCHES_PER_GAME_FAIL = (50, 800)


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool      # False stops the load
    detail: str
    warn: bool = False


def read_landed(folder: Path) -> tuple[pd.DataFrame, dict]:
    raw = gzip.decompress((folder / "statcast.csv.gz").read_bytes())
    text = raw.decode("utf-8-sig", errors="replace").strip()
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False, na_values=[""]) if text else pd.DataFrame()
    return df, json.loads((folder / "schedule.json").read_text())


def check_schema(df: pd.DataFrame) -> Check:
    if df.empty and not len(df.columns):
        return Check("schema", True, "empty file (no games)")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        return Check("schema", False, f"missing columns: {', '.join(missing)}")
    bad = []
    for c in INTEGER + NUMERIC:
        s = df[c].dropna()
        n = pd.to_numeric(s, errors="coerce").isna().sum()
        if n:
            bad.append(f"{c} ({n} unparseable)")
        elif c in INTEGER and len(s) and (pd.to_numeric(s) % 1 != 0).any():
            bad.append(f"{c} (non-integer)")
    return Check("schema", not bad, "; ".join(bad) or f"{len(REQUIRED)} required columns present and typed")


def check_games(df: pd.DataFrame, schedule: dict) -> Check:
    want = set(final_games(schedule))
    have = set(pd.to_numeric(df["game_pk"]).astype(int)) if len(df) else set()
    if not want and not have:
        return Check("games", True, "no games scheduled; 0 rows")
    problems = []
    if want - have:
        problems.append(f"{len(want - have)} final game(s) with no pitches: {sorted(want - have)}")
    if have - want:
        problems.append(f"{len(have - want)} game(s) not final on the schedule: {sorted(have - want)}")
    warn = False
    if len(df):
        per = df.groupby("game_pk").size()
        lo, hi = PITCHES_PER_GAME_FAIL
        bad = per[(per < lo) | (per > hi)]
        if len(bad):
            problems.append("pitches per game outside %d-%d: %s" % (lo, hi, {int(k): int(v) for k, v in bad.items()}))
        lo, hi = PITCHES_PER_GAME
        odd = per[((per < lo) | (per > hi)) & ~per.index.isin(bad.index)]
        if len(odd):
            warn = True
            problems.append("warning, pitches per game outside %d-%d: %s" % (lo, hi, {int(k): int(v) for k, v in odd.items()}))
    failed = any(not p.startswith("warning") for p in problems)
    detail = "; ".join(problems) or f"{len(have)} games, {len(df)} pitches ({len(df) / max(1, len(have)):.1f} per game)"
    return Check("games", not failed, detail, warn=warn and not failed)


def check_nulls(df: pd.DataFrame) -> Check:
    if not len(df):
        return Check("nulls", True, "0 rows")
    rates = {c: float(df[c].isna().mean()) for c in MAX_NULL}
    fail = {c: round(r, 4) for c, r in rates.items() if r > MAX_NULL[c][1]}
    warn = {c: round(r, 4) for c, r in rates.items() if MAX_NULL[c][0] < r <= MAX_NULL[c][1]}
    parts = ([f"over the failure limit: {fail}"] if fail else []) + ([f"warning: {warn}"] if warn else [])
    return Check("nulls", not fail, "; ".join(parts) or f"{len(MAX_NULL)} columns within limits",
                 warn=bool(warn) and not fail)


def check_ranges(df: pd.DataFrame) -> Check:
    if not len(df):
        return Check("ranges", True, "0 rows")
    notes, failed, warned = [], False, False
    for c, (lo, hi) in RANGES.items():
        v = pd.to_numeric(df[c], errors="coerce")
        n = int(((v < lo) | (v > hi)).sum())
        if n:
            share = n / len(df)
            failed |= share > OUT_OF_RANGE[1]
            warned |= share > OUT_OF_RANGE[0]
            notes.append(f"{c}: {n} outside [{lo}, {hi}] ({share:.2%})")
    return Check("ranges", not failed, "; ".join(notes) or "all values within physical limits",
                 warn=warned and not failed)


def check_duplicates(df: pd.DataFrame) -> Check:
    if not len(df):
        return Check("duplicates", True, "0 rows")
    n = int(df.duplicated(PITCH_KEY).sum())
    return Check("duplicates", n == 0, f"{n} duplicate pitch keys" if n else "pitch keys unique")


def run_checks(df: pd.DataFrame, schedule: dict) -> list[Check]:
    schema = check_schema(df)
    if not schema.passed:   # the other checks need the columns
        return [schema]
    return [schema, check_games(df, schedule), check_nulls(df), check_ranges(df), check_duplicates(df)]


def dq_report(game_date: str, checks: list[Check], rows: int) -> str:
    ok = all(c.passed for c in checks)
    lines = [f"# Data quality: Statcast {game_date}", "",
             f"**Result:** {'passed' if ok else 'FAILED, load stopped'} ({rows} rows)", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {c.name} | {status(c)} | {c.detail} |" for c in checks]
    return "\n".join(lines) + "\n"


def status(c: Check) -> str:
    return "FAIL" if not c.passed else "warn" if c.warn else "pass"


def as_dicts(checks: list[Check]) -> list[dict]:
    return [asdict(c) for c in checks]
