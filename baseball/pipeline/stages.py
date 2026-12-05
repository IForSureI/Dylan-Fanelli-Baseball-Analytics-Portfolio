"""The pipeline's stages. Airflow runs each as its own task (pipeline/dags/statcast_daily.py); `bb pipeline run`
runs them in the same order in one process. Stages hand off through the landing folder, so any one of them can be
re-run for a date on its own.

    extract -> validate raw -> load raw -> dbt build -> publish run report
"""
from __future__ import annotations

import json
import re
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

import duckdb
import pandas as pd

from . import dbt, extract as ex, load as ld, runlog, validate as va
from .config import Settings


ANSI = re.compile(r"\x1b\[[0-9;]*m")


class DataQualityError(RuntimeError):
    """A check failed: the day was not loaded. The data-quality report says which check and by how much."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_run_id(game_date: str) -> str:
    return f"{game_date}-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:6]}"


def _state(settings: Settings, game_date: str) -> dict:
    p = settings.landing(game_date) / "state.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _save_state(settings: Settings, game_date: str, **kw) -> dict:
    st = _state(settings, game_date) | kw
    (settings.landing(game_date) / "state.json").write_text(json.dumps(st, indent=1, default=str))
    return st


# ------------------------------------------------------------------------------------------------------- stages
def current_run_id(settings: Settings, game_date: str) -> str | None:
    return _state(settings, game_date).get("run_id")


def stage_extract(settings: Settings, game_date: str, fixture: bool = False, run_id: str | None = None) -> dict:
    prior = _state(settings, game_date) if run_id and run_id == current_run_id(settings, game_date) else {}
    landed = ex.extract(settings, game_date, fixture=fixture or settings.use_fixtures)   # replaces the date's folder
    st = _save_state(settings, game_date, run_id=run_id or new_run_id(game_date),
                     started_at=prior.get("started_at", _now()), t0=prior.get("t0", time.time()),
                     rows_extracted=landed.rows, final_games=landed.games, target=settings.target)
    return {"game_date": game_date, "rows": landed.rows, "games": landed.games, "run_id": st["run_id"]}


def stage_validate(settings: Settings, game_date: str) -> dict:
    df, schedule = va.read_landed(settings.landing(game_date))
    checks = va.run_checks(df, schedule)
    report = va.dq_report(game_date, checks, len(df))
    (settings.landing(game_date) / "dq.md").write_text(report)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    (settings.reports_dir / f"dq-{game_date}.md").write_text(report)
    st = _save_state(settings, game_date, checks=va.as_dicts(checks))
    if not all(c.passed for c in checks):
        _log(settings, game_date, st, status="failed", rows_loaded=0)
        failed = [f"{c.name}: {c.detail}" for c in checks if not c.passed]
        raise DataQualityError(f"{game_date} not loaded; " + "; ".join(failed))
    return {"passed": sum(c.passed and not c.warn for c in checks), "warned": sum(c.warn for c in checks)}


def stage_load(settings: Settings, game_date: str) -> dict:
    st = _state(settings, game_date)
    checks = st.get("checks")
    if not checks or not all(c["passed"] for c in checks):
        raise DataQualityError(f"{game_date}: no passing validation on record; run validate first")
    df, _ = va.read_landed(settings.landing(game_date))
    n = ld.load(settings, df, game_date, st["run_id"])
    _save_state(settings, game_date, rows_loaded=n)
    return {"rows_loaded": n}


def stage_dbt(settings: Settings, game_date: str) -> dict:
    out = dbt.build(settings)
    fresh = dbt.freshness(settings)
    summary = [ANSI.sub("", ln).split("Done. ", 1)[1].strip() for ln in out.stdout.splitlines() if "Done. PASS=" in ln]
    _save_state(settings, game_date, dbt_summary=summary[-1] if summary else "", freshness_ok=fresh.returncode == 0)
    return {"dbt": summary[-1] if summary else ""}


def stage_report(settings: Settings, game_date: str) -> dict:
    st = _state(settings, game_date)
    heads = headline(settings, game_date)
    status = "warned" if any(c.get("warn") for c in st.get("checks", [])) else "success"
    rec = _log(settings, game_date, st, status=status, rows_loaded=int(st.get("rows_loaded", 0)))
    text = run_report(game_date, rec, st, heads)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    path = settings.reports_dir / f"run-{game_date}.md"
    path.write_text(text)
    return {"report": str(path), "status": status}


# ------------------------------------------------------------------------------------------------------ helpers
def _log(settings: Settings, game_date: str, st: dict, status: str, rows_loaded: int) -> runlog.RunRecord:
    checks = st.get("checks", [])
    rec = runlog.RunRecord(
        run_id=st.get("run_id", new_run_id(game_date)), game_date=game_date,
        started_at=st.get("started_at", _now()), finished_at=_now(), status=status,
        rows_extracted=int(st.get("rows_extracted", 0)), rows_loaded=rows_loaded,
        checks_passed=sum(1 for c in checks if c["passed"] and not c.get("warn")),
        checks_warned=sum(1 for c in checks if c.get("warn")),
        checks_failed=sum(1 for c in checks if not c["passed"]),
        duration_s=round(time.time() - float(st.get("t0", time.time())), 1),
        git_sha=runlog.git_sha(), target=st.get("target", settings.target))
    runlog.write(settings, rec)
    return rec


HEADLINE_SQL = """
select b.games, b.pitches, b.pitchers, b.ff_velo, b.zone_rate, b.swing_rate, b.whiff_rate, b.csw_rate, b.woba,
       b.tracking_outliers
from {marts}.league_baselines b where b.game_date = {d}
"""
TOP_SQL = """
select pitcher_name, pitches, whiffs, whiff_rate, fastball_velo
from {marts}.pitcher_game where game_date = {d}
order by whiffs desc, pitches desc, pitcher_name limit 5
"""


def headline(settings: Settings, game_date: str) -> dict:
    """The day's numbers, read back from the marts dbt just built."""
    if settings.target == "bigquery":
        from google.cloud import bigquery
        client = bigquery.Client(project=settings.gcp_project, location=settings.bq_location)
        marts = f"`{settings.gcp_project}.{settings.bq_dataset}_marts`"
        d = f"date '{game_date}'"
        base = client.query(HEADLINE_SQL.format(marts=marts, d=d)).to_dataframe()
        top = client.query(TOP_SQL.format(marts=marts, d=d)).to_dataframe()
    else:
        con = duckdb.connect(str(settings.duckdb_path), read_only=True)
        try:
            d = f"date '{game_date}'"
            base = con.execute(HEADLINE_SQL.format(marts="marts", d=d)).df()
            top = con.execute(TOP_SQL.format(marts="marts", d=d)).df()
        finally:
            con.close()
    return {"baseline": base.iloc[0].to_dict() if len(base) else {}, "top": top}


def _pct(x) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{100 * float(x):.1f}%"


def run_report(game_date: str, rec: runlog.RunRecord, st: dict, heads: dict) -> str:
    b = heads["baseline"]
    lines = [
        f"# Statcast pipeline run: {game_date}", "",
        f"**Status:** {rec.status} &nbsp;|&nbsp; **Target:** {rec.target} &nbsp;|&nbsp; **Run:** `{rec.run_id}` "
        f"&nbsp;|&nbsp; **Code:** `{rec.git_sha}` &nbsp;|&nbsp; **Duration:** {rec.duration_s:.1f} s", "",
        f"Source: Baseball Savant Statcast search export and the MLB Stats API schedule for {game_date} "
        f"(landed {rec.started_at[:10]}).", "",
        "## Rows", "",
        "| Extracted | Loaded | Final games on the schedule |", "|---|---|---|",
        f"| {rec.rows_extracted} | {rec.rows_loaded} | {st.get('final_games', 0)} |", "",
        "## Checks", "", "| Check | Result | Detail |", "|---|---|---|",
    ]
    for c in st.get("checks", []):
        res = "FAIL" if not c["passed"] else "warn" if c.get("warn") else "pass"
        lines.append(f"| {c['name']} | {res} | {c['detail']} |")
    lines += ["", f"dbt: {st.get('dbt_summary') or 'not run'}; source freshness "
                  f"{'ok' if st.get('freshness_ok') else 'not ok'}.", ""]
    if b:
        lines += ["## The day in the marts", "",
                  "| Games | Pitches | Pitchers | Four-seam velo | Zone | Swing | Whiff per swing | CSW | wOBA | Tracking outliers |",
                  "|---|---|---|---|---|---|---|---|---|---|",
                  f"| {int(b['games'])} | {int(b['pitches'])} | {int(b['pitchers'])} | {float(b['ff_velo']):.1f} | "
                  f"{_pct(b['zone_rate'])} | {_pct(b['swing_rate'])} | {_pct(b['whiff_rate'])} | {_pct(b['csw_rate'])} | "
                  f"{float(b['woba']):.3f} | {int(b['tracking_outliers'])} |", ""]
        top = heads["top"]
        if len(top):
            lines += ["**Most whiffs:**", "", "| Pitcher | Pitches | Whiffs | Whiff per swing | Fastball velo |",
                      "|---|---|---|---|---|"]
            for r in top.itertuples():
                v = "n/a" if pd.isna(r.fastball_velo) else f"{r.fastball_velo:.1f}"
                lines.append(f"| {r.pitcher_name} | {int(r.pitches)} | {int(r.whiffs)} | {_pct(r.whiff_rate)} | {v} |")
            lines.append("")
    else:
        lines += ["No games that day: nothing to summarize.", ""]
    return "\n".join(lines)


@dataclass
class DayResult:
    game_date: str
    status: str
    rows_loaded: int
    report: str
    steps: dict = field(default_factory=dict)


def run_day(settings: Settings, game_date: str, fixture: bool = False, skip_dbt: bool = False) -> DayResult:
    """Every stage for one date, in order, in this process. A failed check raises DataQualityError after writing
    the data-quality report and the run-log row."""
    steps = {"extract": stage_extract(settings, game_date, fixture=fixture)}
    steps["validate"] = stage_validate(settings, game_date)
    steps["load"] = stage_load(settings, game_date)
    if not skip_dbt:
        steps["dbt"] = stage_dbt(settings, game_date)
        steps["report"] = stage_report(settings, game_date)
        return DayResult(game_date, steps["report"]["status"], steps["load"]["rows_loaded"],
                         steps["report"]["report"], steps)
    return DayResult(game_date, "loaded", steps["load"]["rows_loaded"], "", steps)
