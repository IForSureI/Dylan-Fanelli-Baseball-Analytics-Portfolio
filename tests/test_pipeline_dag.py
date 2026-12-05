"""The Airflow DAG: it imports cleanly, its task graph is the five stages in order, its retry and backfill settings
are what pipeline/README.md says, and one fixture day runs through every task under Airflow itself.

These need Airflow, which is not in the project's own environment (it is pinned with Airflow's constraints file);
the pipeline-airflow CI job installs it and runs this file."""
import os
from pathlib import Path

import pytest

DAGS = Path(__file__).resolve().parents[1] / "pipeline" / "dags"
os.environ.setdefault("AIRFLOW__CORE__DAGS_FOLDER", str(DAGS))   # before Airflow reads its config
os.environ.setdefault("AIRFLOW__CORE__LOAD_EXAMPLES", "False")

pytest.importorskip("airflow")

from airflow.dag_processing.dagbag import DagBag  # noqa: E402


@pytest.fixture(scope="module")
def dag():
    bag = DagBag(dag_folder=str(DAGS))
    assert bag.import_errors == {}
    return bag.get_dag("statcast_daily")


def test_task_graph(dag):
    assert [t.task_id for t in dag.topological_sort()] == [
        "extract", "validate_raw", "load_raw", "dbt_build", "publish_report"]
    for up, down in [("extract", "validate_raw"), ("validate_raw", "load_raw"), ("load_raw", "dbt_build"),
                     ("dbt_build", "publish_report")]:
        assert dag.get_task(down).upstream_task_ids == {up}


def test_retries_timeouts_and_backfill(dag):
    assert dag.catchup is True and dag.max_active_runs == 3
    assert dag.dagrun_timeout.total_seconds() == 2 * 3600
    for t in dag.tasks:
        assert t.retries >= 1 and t.retry_exponential_backoff and t.execution_timeout is not None
    assert dag.get_task("validate_raw").retries == 4


def test_game_date_template(dag):
    t = dag.get_task("load_raw")
    assert "macros.ds_add(ds, -1)" in t.op_kwargs["game_date"] and "params.game_date" in t.op_kwargs["game_date"]


def test_fixture_day_runs_every_task(dag, tmp_path, monkeypatch):
    monkeypatch.setenv("PIPELINE_HOME", str(tmp_path))
    monkeypatch.setenv("PIPELINE_FIXTURE", "1")
    for t in dag.tasks:   # a failure should fail the test now, not wait out the retry delay
        monkeypatch.setattr(t, "retries", 0)
    run = dag.test(run_conf={"game_date": "2026-09-27"})
    assert str(run.state) in ("success", "DagRunState.SUCCESS")
    assert (tmp_path / "reports" / "run-2026-09-27.md").exists()
    import duckdb
    con = duckdb.connect(str(tmp_path / "statcast.duckdb"), read_only=True)
    assert con.execute("select count(*) from marts.pitcher_game").fetchone()[0] > 0
    assert con.execute("select status from pipeline.run_log").fetchall() == [("success",)]
