"""Run dbt against the pipeline's warehouse. The same project serves both targets: dbt-duckdb locally and in CI,
dbt-bigquery when GCP_PROJECT is set."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .config import DBT_DIR, Settings


def dbt_executable() -> str:
    exe = Path(sys.executable).with_name("dbt")
    return str(exe) if exe.exists() else (shutil.which("dbt") or "dbt")


def env(settings: Settings) -> dict:
    e = dict(os.environ)
    e["DBT_TARGET"] = settings.target
    e["PIPELINE_DUCKDB"] = str(settings.duckdb_path.resolve())
    if settings.gcp_project:
        e["GCP_PROJECT"] = settings.gcp_project
        e["BQ_DATASET"] = settings.bq_dataset
        e["BQ_LOCATION"] = settings.bq_location
    e.setdefault("DBT_SEND_ANONYMOUS_USAGE_STATS", "false")
    return e


def run(settings: Settings, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    cmd = [dbt_executable(), *args, "--project-dir", str(DBT_DIR), "--profiles-dir", str(DBT_DIR),
           "--target", settings.target]
    if "--target-path" not in args:   # dbt's build and log folders go with the run's data, not into the repo
        cmd += ["--target-path", str((settings.home / "dbt-target").resolve())]
    cmd += ["--log-path", str((settings.home / "dbt-logs").resolve())]
    out = subprocess.run(cmd, env=env(settings), capture_output=True, text=True)
    if check and out.returncode != 0:
        raise RuntimeError(f"dbt {' '.join(args)} failed:\n{out.stdout[-4000:]}\n{out.stderr[-2000:]}")
    return out


def build(settings: Settings) -> subprocess.CompletedProcess:
    """dbt build runs every model and its tests in order; a failing test stops the models downstream of it."""
    return run(settings, "build")


def freshness(settings: Settings) -> subprocess.CompletedProcess:
    return run(settings, "source", "freshness")
