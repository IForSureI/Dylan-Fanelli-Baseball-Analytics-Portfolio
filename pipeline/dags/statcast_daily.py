"""statcast_daily: one game date of Statcast per run, through five tasks.

    extract -> validate_raw -> load_raw -> dbt_build -> publish_report

A scheduled run for logical date D loads game date D - 1 (Savant has a day's games by morning). A manual run takes
the date from params: `airflow dags trigger statcast_daily --conf '{"game_date": "2026-09-27"}'`. A date range is a
backfill: `airflow backfill create --dag-id statcast_daily --from-date 2026-09-01 --to-date 2026-09-30`.

Every task is idempotent for its date: extract replaces the date's landing folder, load replaces the date's
partition, dbt rebuilds the marts. A validation failure stops the run before load and leaves a data-quality report.
Written for Airflow 3.4."""
from __future__ import annotations

from datetime import datetime, timedelta

from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG, Param

GAME_DATE = "{{ params.game_date if params.game_date else macros.ds_add(ds, -1) }}"


def _settings():
    from baseball.pipeline import config
    return config.settings()


def extract(game_date: str, run_id: str) -> dict:
    from baseball.pipeline import stages
    return stages.stage_extract(_settings(), game_date, run_id=run_id.replace(":", "").replace("+", ""))


def validate_raw(game_date: str, ti=None) -> dict:
    """On a retry, download the day again first: the usual reason a day fails is that Savant hasn't posted every
    game yet, and re-checking the same file wouldn't change that."""
    from baseball.pipeline import stages
    s = _settings()
    if ti is not None and ti.try_number > 1:
        stages.stage_extract(s, game_date, run_id=stages.current_run_id(s, game_date))
    return stages.stage_validate(s, game_date)


def load_raw(game_date: str) -> dict:
    from baseball.pipeline import stages
    return stages.stage_load(_settings(), game_date)


def dbt_build(game_date: str) -> dict:
    from baseball.pipeline import stages
    return stages.stage_dbt(_settings(), game_date)


def publish_report(game_date: str) -> dict:
    from baseball.pipeline import stages
    return stages.stage_report(_settings(), game_date)


default_args = {
    "owner": "baseball-analytics",
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,      # 5, 10, 20 minutes: covers a late Savant update or a dropped call
    "max_retry_delay": timedelta(hours=1),
    "execution_timeout": timedelta(minutes=30),
}

with DAG(
    dag_id="statcast_daily",
    description="Statcast, one game date per run: extract, validate, load, dbt build, run report",
    schedule="0 11 * * *",                  # 11:00 UTC: 6 or 7 a.m. ET, after the night's games are final
    start_date=datetime(2026, 3, 25),       # 2026 Opening Day
    catchup=True,                           # a gap in runs is filled date by date
    max_active_runs=3,
    dagrun_timeout=timedelta(hours=2),      # the run's time limit: a run that hasn't finished by then fails
    default_args=default_args,
    params={"game_date": Param(None, type=["null", "string"], format="date",
                               description="Load this game date instead of the day before the logical date")},
    tags=["statcast", "dbt", "warehouse"],
    doc_md=__doc__,
) as dag:
    kw = {"game_date": GAME_DATE}
    t_extract = PythonOperator(task_id="extract", python_callable=extract,
                               op_kwargs={**kw, "run_id": "{{ run_id }}"})
    t_validate = PythonOperator(task_id="validate_raw", python_callable=validate_raw, op_kwargs=kw,
                                retries=4, retry_delay=timedelta(minutes=30))   # missing games: Savant may be late
    t_load = PythonOperator(task_id="load_raw", python_callable=load_raw, op_kwargs=kw)
    t_dbt = PythonOperator(task_id="dbt_build", python_callable=dbt_build, op_kwargs=kw,
                           execution_timeout=timedelta(minutes=60))
    t_report = PythonOperator(task_id="publish_report", python_callable=publish_report, op_kwargs=kw, retries=1)

    t_extract >> t_validate >> t_load >> t_dbt >> t_report
