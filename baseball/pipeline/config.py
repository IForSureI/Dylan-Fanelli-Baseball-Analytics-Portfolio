"""Paths and targets for the pipeline. Everything is overridable by environment variable, so the Airflow container,
CI and a laptop all run the same code."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PIPELINE_DIR = REPO / "pipeline"
FIXTURES = PIPELINE_DIR / "fixtures"
DBT_DIR = PIPELINE_DIR / "dbt"

# Regular season and postseason. Spring training is left out: Statcast tracks it only in Hawk-Eye parks.
GAME_TYPES = ("R", "F", "D", "L", "W")


@dataclass(frozen=True)
class Settings:
    home: Path                 # landing area, reports and the DuckDB warehouse
    duckdb_path: Path
    gcp_project: str | None    # set -> BigQuery target
    bq_dataset: str
    bq_location: str
    use_fixtures: bool = False   # PIPELINE_FIXTURE=1: extract copies pipeline/fixtures instead of downloading

    @property
    def target(self) -> str:
        return "bigquery" if self.gcp_project else "duckdb"

    @property
    def raw_dir(self) -> Path:
        return self.home / "raw"

    @property
    def reports_dir(self) -> Path:
        return self.home / "reports"

    def landing(self, game_date: str) -> Path:
        """One folder per game date, holding the file exactly as downloaded."""
        return self.raw_dir / f"game_date={game_date}"


def settings(home: str | Path | None = None) -> Settings:
    h = Path(home or os.environ.get("PIPELINE_HOME") or REPO / "data" / "pipeline")
    return Settings(
        home=h,
        duckdb_path=Path(os.environ.get("PIPELINE_DUCKDB") or h / "statcast.duckdb"),
        gcp_project=os.environ.get("GCP_PROJECT") or None,
        bq_dataset=os.environ.get("BQ_DATASET", "statcast"),
        bq_location=os.environ.get("BQ_LOCATION", "US"),
        use_fixtures=os.environ.get("PIPELINE_FIXTURE", "") in ("1", "true", "yes"),
    )
