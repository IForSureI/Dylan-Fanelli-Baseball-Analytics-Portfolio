<sub>[← Portfolio](../README.md)</sub>

# The daily Statcast pipeline

One game date of Statcast per run, the way a club's data team would run it:

- **Extract:** the day is pulled from Baseball Savant, with the schedule from the MLB Stats API.
- **Validate:** the file is checked before anything is loaded.
- **Load:** the day goes into the warehouse, partitioned by game date.
- **dbt:** the staging, intermediate and mart models are built and tested.
- **Report:** a one-page run report is published.

It runs under Airflow 3.4 (`dags/statcast_daily.py`) or with one command (`bb pipeline run --date`). Both use the same stage functions (`baseball/pipeline/stages.py`).

DuckDB is the default target. BigQuery is used when `GCP_PROJECT` is set; the same dbt models run on both. It runs fully offline on the saved fixture days, and CI runs it on every change.

*Written 2026-12-03; Dylan Fanelli. Fixture data: Baseball Savant's Statcast search export and the MLB Stats API schedule for Sept. 27, 2026 (3,928 pitches, 14 games) and Dec. 1, 2026 (no games), both pulled Dec. 3, 2026. Code: `baseball/pipeline/`, `pipeline/`. Tests: `tests/test_pipeline.py` (15), `tests/test_pipeline_dag.py` (4, under Airflow).*

```mermaid
flowchart LR
    S[(Baseball Savant<br>Statcast CSV)] --> E
    M[(MLB Stats API<br>schedule)] --> E
    E[extract<br>land the file untouched] --> V{validate_raw<br>schema, games, nulls,<br>ranges, duplicates}
    V -- fail --> Q[data-quality report<br>run_log: failed<br>load stopped]
    V -- pass or warn --> L[load_raw<br>replace the date's partition]
    L --> D[dbt_build<br>staging, intermediate, marts<br>+ every test, + freshness]
    D --> R[publish_report<br>run report + run_log]
```

## What a run does

| Task | What it does | Output |
|---|---|---|
| `extract` | Downloads one date (regular season and postseason, `player_type=pitcher`) and that day's schedule. Retries with backoff. | `raw/game_date=YYYY-MM-DD/`: the CSV exactly as downloaded (gzipped), `schedule.json`, and `manifest.json` (SHA-256 of the bytes, row and game counts) |
| `validate_raw` | The five checks below, before anything touches the warehouse. A retry downloads the day again first, because the usual cause of a failure is that Savant hasn't posted every game yet. | `dq.md` (data-quality report); on failure, a `failed` run_log row and the run stops |
| `load_raw` | Loads every column as text, plus `game_date`, `_loaded_at` and `_run_id`. It replaces that date's partition and nothing else. | DuckDB `raw.statcast_pitches`, or BigQuery `statcast_raw.statcast_pitches` |
| `dbt_build` | `dbt build` (every model, then its tests, in dependency order), then `dbt source freshness` | `staging`, `intermediate` and `marts` schemas |
| `publish_report` | Reads the day back from the marts and writes the run report | `reports/run-YYYY-MM-DD.md`, plus a `run_log` row |

**Schedule:** daily at 11:00 UTC. A run for logical date D loads game date D − 1.

**Retries:**
- Every task retries 3 times with exponential backoff (5, 10, 20 minutes, capped at an hour).
- `validate_raw` retries 4 times, 30 minutes apart.
- Each task has a 30-minute limit (dbt has 60), and the whole run has 2 hours.

**Backfill:** catchup is on, with at most 3 runs at once.

**Off-season days** succeed with zero rows. A day with Final games on the schedule but no pitches fails.

## The checks

Every check has a warning level and a failure level. A warning loads the day and flags it in the run report. A failure stops the load.

| Check | Fails when | Warns when |
|---|---|---|
| schema | A required column (42) is missing, or a numeric or ID column holds text | none |
| games | A Final game on the schedule has no pitches, a game in the file isn't Final on the schedule, or a game has under 50 or over 800 pitches | A game has under 100 or over 500 pitches |
| nulls | Any null in the pitch key, pitcher, batter or description; over 10% null release speed or plate location; over 20% null spin | Over 3% null release speed or plate location; over 5% null spin |
| ranges | Over 1% of pitches outside physical limits (release speed 20-110 mph, spin 0-4,000 rpm, plate x ±6 ft, plate z −3 to 10 ft, extension 2-10 ft) | Over 0.1% |
| duplicates | Any repeated game_pk + at_bat_number + pitch_number | none |

**How I set the levels:**
- I ran all 626 regular-season and postseason days of 2024-26 through these checks (`scripts/pipeline_dq_backtest.py`, run Dec. 3, 2026).
- The failure levels stop none of those days. The warning levels flag 21. Most are tracking outages (on May 23, 2024, 7.2% of pitches had no velocity), plus the 18-inning World Series Game 3 (633 pitches, Oct. 27, 2025).
- So a failure means something broke upstream, and a warning means a day worth a look.

**Tracking glitches:** Statcast carries a few, such as a plate_z of −57.6 ft in 2024-26. Staging sets those values to null and flags the pitch (`is_tracking_outlier`), so the dbt range tests on the typed layers are strict. The fixture day has one.

## The models

| Layer | Model | Grain | Tests |
|---|---|---|---|
| source | `statcast_raw.statcast_pitches` | one row per pitch as published | not_null on game_date, game_pk, _loaded_at; freshness (warn after 36 h, error after 72 h) |
| staging | `stg_statcast__pitches` | one row per game_pk + at_bat_number + pitch_number (the latest load wins) | unique key combination; not_null on keys and IDs; accepted_values on game_type, pitch_type, description; ranges on velocity, spin, extension, plate x/z, balls, strikes |
| staging | `stg_statcast__games` | one row per game | unique and not_null game_pk; pitches ≥ 1 |
| intermediate | `int_pitches__outcomes` | per pitch, with swing, whiff, called-strike, CSW, in-zone and in-play flags and a pitch family | unique key; not_null flags; accepted_values on family |
| mart | `pitcher_game` | pitcher × game | unique pair; relationship from game_pk to `stg_statcast__games`; ranges on pitches, whiff, CSW and velocity |
| mart | `pitch_type_daily` | day × pitch type | unique pair; ranges on velocity, spin, whiff |
| mart | `league_baselines` | day | unique date; ranges on games, four-seam velocity, whiff |

- **How swings and whiffs count:** the same as the rest of the repo. Bunt attempts are not swings, and foul tips are whiffs.
- **The test count:** a fixture run builds 53 dbt nodes (models and tests), and all 53 pass.
- **The docs:** the dbt docs (lineage, columns, tests) are published at [iforsurei.github.io/…/dbt/](https://iforsurei.github.io/Dylan-Fanelli-Baseball-Analytics-Portfolio/dbt/). They are rebuilt with `make dbt-docs`.

**The fixture day in the marts** (Sept. 27, 2026; Baseball Savant via this pipeline; pinned in `tests/test_pipeline.py`):

| Games | Pitches | Pitchers | Four-seam velo | Zone | Swing | Whiff per swing | CSW | wOBA | Tracking outliers |
|---|---|---|---|---|---|---|---|---|---|
| 14 | 3,928 | 126 | 94.6 | 47.9% | 49.3% | 25.3% | 27.6% | .322 | 1 |

The most whiffs that day were Max Scherzer's 19, on 114 pitches.

## Observability

- **`run_log`:** every run writes one row with these fields:
  - `run_id` and `game_date`
  - start and finish times
  - status: `success`, `warned` or `failed`
  - rows extracted and rows loaded
  - checks passed, warned and failed
  - duration, the git SHA and the target
- **Where it lives:** DuckDB keeps it in `pipeline.run_log`. BigQuery appends it with a load job to `statcast_pipeline.run_log`.
- **Run report:** each run writes one page, `reports/run-YYYY-MM-DD.md`. It covers rows, checks, the dbt summary, freshness, the day's league numbers and the five pitchers with the most whiffs. A failed day writes `reports/dq-YYYY-MM-DD.md` instead.

## Runbook

### Run it locally

```bash
uv sync
make demo
```

This runs one fixture day end to end on DuckDB with no network. The run report prints at the end.

To pull one real date from Savant into `data/pipeline/`:

```bash
uv run bb pipeline run --date 2026-09-27
```

### Backfill a date range

From the command line, one date at a time, oldest first. A failed date doesn't stop the rest, and the command exits non-zero if any date failed.

```bash
uv run bb pipeline run --date 2026-09-01 --to 2026-09-30
```

Under Airflow:

```bash
airflow backfill create --dag-id statcast_daily --from-date 2026-09-02 --to-date 2026-10-01
```

Logical dates are the day after the game dates.

### Rerun one date

Every task is idempotent for its date. Extract replaces the date's landing folder, and load replaces the date's partition. So rerunning a date gives one copy of it, never two.

```bash
uv run bb pipeline run --date 2026-09-27
```

Under Airflow, either trigger the date:

```bash
airflow dags trigger statcast_daily --conf '{"game_date": "2026-09-27"}'
```

Or clear the failed run's tasks in the UI, from the failed task downstream.

### What a failure looks like

| Where | What you see | What to do |
|---|---|---|
| `extract` | An HTTP error after the retries | Savant or the Stats API was down. The task retries on its own; rerun the date later. |
| `validate_raw`, games | "N final game(s) with no pitches" | Savant hasn't posted every game yet. The task re-downloads on each retry. If it still fails hours later, open the game on Savant; a game that never gets tracked data needs a decision. |
| `validate_raw`, schema | "missing columns: …" | Savant changed its export. Update `REQUIRED` in `baseball/pipeline/validate.py` and the staging model, then rerun. |
| `validate_raw`, nulls or ranges | Shares over the failure level | A tracking outage worse than anything in 2024-26. Read `dq-YYYY-MM-DD.md` before loading anything. |
| `dbt_build` | "dbt build failed" with the failing test's name | `dbt build` stops the models downstream of a failed test. Run `dbt test --select <model>` against the warehouse to see the rows. |
| `publish_report` | Missing report | The marts didn't build. Look at `dbt_build`. |

### Docker and Airflow

```bash
make airflow-up
```

This builds the image (Airflow 3.4.0, dbt-duckdb, dbt-bigquery and this package) and starts `airflow standalone` on http://localhost:8080, with fixture mode on. The admin password is printed in the container log.

```bash
make airflow-demo
```

This unpauses the DAG and triggers the fixture day.

```bash
make airflow-down
```

This stops the container. Set `PIPELINE_FIXTURE=0` in the compose environment to pull from Savant.

### BigQuery

Set `GCP_PROJECT` (my sandbox project is `fanelli-baseball`). You can also set `BQ_DATASET` (default `statcast`) and `BQ_LOCATION` (default `US`). Then sign in once with application-default credentials:

```bash
gcloud auth application-default login
```

No keys are kept in the repo. The pipeline then does three things:

- **Datasets:** it creates `statcast_raw` and `statcast_pipeline` with a 60-day default partition expiration. `pipeline/terraform/main.tf` declares the same two.
- **Loads:** each date is a load job with `WRITE_TRUNCATE` to the partition decorator (`statcast_pitches$20260927`).
- **dbt:** dbt runs with the `bigquery` target and builds `statcast_staging`, `statcast_intermediate` and `statcast_marts`.

### Cost and sandbox limits

- **No DML:** the BigQuery sandbox (no billing) allows none: no MERGE, INSERT, UPDATE or DELETE. That's why loads are WRITE_TRUNCATE load jobs, the run log is an appended load job, and the marts are full `create or replace` tables rather than incremental models.
- **Expiration:** tables and partitions expire after 60 days in the sandbox, so a season needs either billing or a re-backfill. The dataset defaults state the 60 days instead of leaving them implicit.
- **Free tier:** 10 GB of storage and 1 TB of queries a month are free. A regular season of Statcast is about 715,000 pitches (716,792 in 2026, data/raw); at the fixture day's 2.65 MB of CSV per 3,928 pitches, that's under 0.5 GB as text. Rebuilding the marts reads the staging view over all loaded dates, so each run's query cost grows with the season.
- **Savant's cap:** Savant caps an export at 25,000 rows. A full day is about 4,500, and a cut file would miss games, which the games check catches.

## CI

`.github/workflows/pipeline.yml` runs three jobs on every change to the pipeline:

| Job | What it runs |
|---|---|
| `dbt` | The validators (passing and failing cases), the idempotent reloads, the BigQuery job config, `dbt build` on the fixture with the headline numbers pinned, `make demo`, and dbt docs generation |
| `airflow` | Airflow 3.4.0 installed with its constraints file; the DAG imports with no errors; the task graph and retry settings are checked; and one fixture date runs through all five tasks with `dag.test()` |
| `docker` | The image builds, and Airflow inside it serializes and lists `statcast_daily` with no import errors |

The main test workflow also runs `tests/test_pipeline.py`.
