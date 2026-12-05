"""The run log: one row per run (date, rows extracted and loaded, checks passed, warned and failed, duration, git
sha, status). DuckDB keeps it in pipeline.run_log; BigQuery appends it with a load job (no DML)."""
from __future__ import annotations

import os
import subprocess
from dataclasses import asdict, dataclass

import duckdb
import pandas as pd

from .config import REPO, Settings

COLUMNS = ["run_id", "game_date", "started_at", "finished_at", "status", "rows_extracted", "rows_loaded",
           "checks_passed", "checks_warned", "checks_failed", "duration_s", "git_sha", "target"]


@dataclass
class RunRecord:
    run_id: str
    game_date: str
    started_at: str
    finished_at: str
    status: str          # success | warned | failed
    rows_extracted: int
    rows_loaded: int
    checks_passed: int
    checks_warned: int
    checks_failed: int
    duration_s: float
    git_sha: str
    target: str


def git_sha() -> str:
    """The commit the code came from: PIPELINE_GIT_SHA in the Docker image (it has no .git), else git."""
    if os.environ.get("PIPELINE_GIT_SHA", "unknown") != "unknown":
        return os.environ["PIPELINE_GIT_SHA"]
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def write(settings: Settings, rec: RunRecord, client=None) -> None:
    row = pd.DataFrame([asdict(rec)])[COLUMNS]
    if settings.target == "bigquery":
        from google.cloud import bigquery
        client = client or bigquery.Client(project=settings.gcp_project, location=settings.bq_location)
        cfg = bigquery.LoadJobConfig(write_disposition=bigquery.WriteDisposition.WRITE_APPEND, autodetect=True)
        client.load_table_from_dataframe(row, f"{settings.gcp_project}.{settings.bq_dataset}_pipeline.run_log",
                                         job_config=cfg).result()
        return
    settings.duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(settings.duckdb_path))
    try:
        con.execute("create schema if not exists pipeline")
        con.execute("""create table if not exists pipeline.run_log (
            run_id varchar, game_date date, started_at timestamptz, finished_at timestamptz, status varchar,
            rows_extracted integer, rows_loaded integer, checks_passed integer, checks_warned integer,
            checks_failed integer, duration_s double, git_sha varchar, target varchar)""")
        con.register("r", row)
        con.execute(f"insert into pipeline.run_log select {', '.join(COLUMNS)} from r")
    finally:
        con.close()


def read(settings: Settings) -> pd.DataFrame:
    con = duckdb.connect(str(settings.duckdb_path), read_only=True)
    try:
        return con.execute("select * from pipeline.run_log order by started_at").df()
    finally:
        con.close()
