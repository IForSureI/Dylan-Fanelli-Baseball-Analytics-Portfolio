"""The Statcast pipeline (baseball/pipeline, pipeline/dbt) on its saved fixtures, with no network:

- every validator passes on a real day (Sept. 27, 2026) and an off-season day (Dec. 1, 2026), and fails or warns on
  the case it exists for;
- a failed check stops the load and leaves a data-quality report and a failed run-log row;
- loading is idempotent by date, and the BigQuery load is a WRITE_TRUNCATE job to the date's partition (no DML);
- dbt builds every model with every test passing, and the marts' numbers for the fixture day are pinned here."""
from __future__ import annotations

import inspect
import json
import sys
import types
from pathlib import Path

import duckdb
import pandas as pd
import pytest

from baseball.pipeline import config, extract, load, runlog, stages
from baseball.pipeline import validate as v

FIX = config.FIXTURES
DAY, OFF = "2026-09-27", "2026-12-01"


@pytest.fixture(scope="module")
def day():
    return v.read_landed(FIX / DAY)


def _settings(tmp_path) -> config.Settings:
    return config.Settings(home=tmp_path, duckdb_path=tmp_path / "w.duckdb", gcp_project=None,
                           bq_dataset="statcast", bq_location="US")


def _status(checks):
    return {c.name: v.status(c) for c in checks}


# ----------------------------------------------------------------------------------------------- validators
def test_fixture_days_pass(day):
    df, sched = day
    assert len(df) == 3928 and len(extract.final_games(sched)) == 14
    assert _status(v.run_checks(df, sched)) == {
        "schema": "pass", "games": "pass", "nulls": "pass", "ranges": "pass", "duplicates": "pass"}
    off, off_sched = v.read_landed(FIX / OFF)
    assert len(off) == 0 and all(c.passed and not c.warn for c in v.run_checks(off, off_sched))


def test_schema_fails_on_missing_or_unparseable_column(day):
    df, sched = day
    assert _status(v.run_checks(df.drop(columns=["release_speed"]), sched)) == {"schema": "FAIL"}
    bad = df.copy()
    bad.loc[bad.index[0], "plate_x"] = "left"
    assert _status(v.run_checks(bad, sched))["schema"] == "FAIL"


def test_games_fail_when_a_final_game_is_missing_or_extra(day):
    df, sched = day
    missing = df[df.game_pk != df.game_pk.iloc[0]]
    c = v.check_games(missing, sched)
    assert not c.passed and "no pitches" in c.detail
    extra = df.copy()
    extra.loc[extra.game_pk == extra.game_pk.iloc[0], "game_pk"] = "999999"
    assert not v.check_games(extra, sched).passed


def test_games_fail_when_scheduled_games_have_no_rows(day):
    _, sched = day
    c = v.check_games(pd.DataFrame(columns=v.REQUIRED), sched)
    assert not c.passed   # a late Savant update, not an off day


def test_pitches_per_game_warn_then_fail(day):
    df, sched = day
    g = df.game_pk.iloc[0]
    keep = df[df.game_pk == g].head(90).index.union(df[df.game_pk != g].index)
    assert v.status(v.check_games(df.loc[keep], sched)) == "warn"      # 90 pitches: under 100, over 50
    keep = df[df.game_pk == g].head(40).index.union(df[df.game_pk != g].index)
    assert v.status(v.check_games(df.loc[keep], sched)) == "FAIL"      # 40 pitches


def test_null_rates_warn_then_fail(day):
    df, _ = day
    x = df.copy()
    x.loc[x.index[: int(0.05 * len(x))], "release_speed"] = None
    assert v.status(v.check_nulls(x)) == "warn"
    x.loc[x.index[: int(0.12 * len(x))], "release_speed"] = None
    assert v.status(v.check_nulls(x)) == "FAIL"
    y = df.copy()
    y.loc[y.index[0], "pitcher"] = None
    assert v.status(v.check_nulls(y)) == "FAIL"


def test_physical_ranges_warn_then_fail(day):
    df, _ = day
    assert v.status(v.check_ranges(df)) == "pass"    # the one real plate_z glitch is 0.03% of the day
    x = df.copy()
    x.loc[x.index[:10], "release_speed"] = "140"      # 0.25%
    assert v.status(v.check_ranges(x)) == "warn"
    x.loc[x.index[:60], "release_speed"] = "140"      # 1.5%
    assert v.status(v.check_ranges(x)) == "FAIL"


def test_duplicates_fail(day):
    df, _ = day
    assert not v.check_duplicates(pd.concat([df, df.head(1)])).passed


# ----------------------------------------------------------------------------------------- stop the load
def test_failed_check_stops_the_load(tmp_path):
    s = _settings(tmp_path)
    stages.stage_extract(s, DAY, fixture=True)
    folder = s.landing(DAY)
    df, sched = v.read_landed(folder)
    df = pd.concat([df, df.head(5)])   # duplicate pitch keys
    import gzip
    (folder / "statcast.csv.gz").write_bytes(gzip.compress(df.to_csv(index=False).encode()))
    with pytest.raises(stages.DataQualityError, match="duplicates"):
        stages.stage_validate(s, DAY)
    with pytest.raises(stages.DataQualityError):
        stages.stage_load(s, DAY)
    assert "FAILED, load stopped" in (s.reports_dir / f"dq-{DAY}.md").read_text()
    log = runlog.read(s)
    assert list(log.status) == ["failed"] and int(log.rows_loaded.iloc[0]) == 0
    assert not s.duckdb_path.exists() or duckdb.connect(str(s.duckdb_path)).execute(
        "select count(*) from information_schema.tables where table_name = 'statcast_pitches'").fetchone()[0] == 0


# --------------------------------------------------------------------------------------------------- load
def test_load_is_idempotent_by_date(tmp_path, day):
    s = _settings(tmp_path)
    df, _ = day
    assert load.load_duckdb(s, df, DAY, "r1") == 3928
    assert load.load_duckdb(s, df.head(100), "2026-09-26", "r2") == 100
    assert load.load_duckdb(s, df, DAY, "r3") == 3928          # re-run replaces the partition
    con = duckdb.connect(str(s.duckdb_path))
    rows = dict(con.execute("select game_date::varchar, count(*) from raw.statcast_pitches group by 1").fetchall())
    assert rows == {DAY: 3928, "2026-09-26": 100}
    assert con.execute(f"select distinct _run_id from raw.statcast_pitches where game_date = '{DAY}'").fetchall() == [("r3",)]
    con.close()
    assert load.load_duckdb(s, pd.DataFrame(), "2026-09-26", "r4") == 0   # a date that now has no games is cleared


class _Rec:
    def __init__(self, *a, **kw):
        self.args, self.kw = a, kw
        for k, val in kw.items():
            setattr(self, k, val)


def _fake_bigquery():
    bq = types.SimpleNamespace(
        SchemaField=_Rec, LoadJobConfig=_Rec, TimePartitioning=_Rec, Dataset=_Rec,
        WriteDisposition=types.SimpleNamespace(WRITE_TRUNCATE="WRITE_TRUNCATE", WRITE_APPEND="WRITE_APPEND"),
        TimePartitioningType=types.SimpleNamespace(DAY="DAY"),
        SchemaUpdateOption=types.SimpleNamespace(ALLOW_FIELD_ADDITION="ALLOW_FIELD_ADDITION"))
    calls = []

    class Client:
        def create_dataset(self, ds, exists_ok=False):
            calls.append(("dataset", ds.args[0], ds.default_partition_expiration_ms, exists_ok))

        def load_table_from_dataframe(self, df, dest, job_config=None):
            calls.append(("load", dest, job_config, len(df)))
            return types.SimpleNamespace(result=lambda: None)

    return bq, Client(), calls


def test_bigquery_load_truncates_one_partition_without_dml(monkeypatch, day):
    bq, client, calls = _fake_bigquery()
    monkeypatch.setitem(sys.modules, "google.cloud.bigquery", bq)
    monkeypatch.setitem(sys.modules, "google.cloud", types.SimpleNamespace(bigquery=bq))
    s = config.Settings(home=Path("."), duckdb_path=Path("x"), gcp_project="fanelli-baseball", bq_dataset="statcast",
                        bq_location="US")
    df, _ = day
    assert load.load_bigquery(s, df, DAY, "r1", client=client) == 3928
    datasets = [c for c in calls if c[0] == "dataset"]
    assert {c[1] for c in datasets} == {"fanelli-baseball.statcast_raw", "fanelli-baseball.statcast_pipeline"}
    assert all(c[2] == 60 * 24 * 3600 * 1000 and c[3] for c in datasets)   # the sandbox's 60 days, stated
    (_, dest, cfg, n), = [c for c in calls if c[0] == "load"]
    assert dest == "fanelli-baseball.statcast_raw.statcast_pitches$20260927" and n == 3928
    assert cfg.write_disposition == "WRITE_TRUNCATE" and cfg.time_partitioning.field == "game_date"
    src = inspect.getsource(load.load_bigquery).lower()
    assert not any(w in src for w in ("merge ", "insert ", "update ", "delete "))


# ------------------------------------------------------------------------------------------- end to end
@pytest.fixture(scope="module")
def built(tmp_path_factory):
    s = _settings(tmp_path_factory.mktemp("pipeline"))
    first = stages.run_day(s, DAY, fixture=True)
    off = stages.run_day(s, OFF, fixture=True)
    again = stages.run_day(s, DAY, fixture=True)
    return s, first, off, again


def test_dbt_builds_every_model_and_test(built):
    s, first, off, again = built
    assert first.steps["dbt"]["dbt"].startswith("PASS=53 WARN=0 ERROR=0 SKIP=0")
    assert [r.status for r in (first, off, again)] == ["success"] * 3
    st = json.loads((s.landing(DAY) / "state.json").read_text())
    assert st["freshness_ok"] is True


def test_rerun_leaves_one_copy(built):
    s, *_ = built
    con = duckdb.connect(str(s.duckdb_path), read_only=True)
    assert con.execute("select count(*) from raw.statcast_pitches").fetchone()[0] == 3928
    assert con.execute("select count(*) from staging.stg_statcast__pitches").fetchone()[0] == 3928
    assert con.execute("select count(*), count(distinct (pitcher_id, game_pk)) from marts.pitcher_game").fetchone() \
        == (con.execute("select count(distinct (pitcher_id, game_pk)) from staging.stg_statcast__pitches").fetchone()[0],) * 2
    log = con.execute("select game_date::varchar, status, rows_loaded from pipeline.run_log order by started_at").fetchall()
    assert log == [(DAY, "success", 3928), (OFF, "success", 0), (DAY, "success", 3928)]


def test_staging_nulls_and_flags_the_tracking_glitch(built):
    s, *_ = built
    con = duckdb.connect(str(s.duckdb_path), read_only=True)
    raw_z = con.execute("select plate_z_raw from (select try_cast(plate_z as double) plate_z_raw, game_pk, "
                        "at_bat_number, pitch_number from raw.statcast_pitches) where plate_z_raw < -3 or plate_z_raw > 10").fetchall()
    assert len(raw_z) == 1
    assert con.execute("select count(*) from staging.stg_statcast__pitches where is_tracking_outlier").fetchone()[0] == 1
    assert con.execute("select count(*) from staging.stg_statcast__pitches where plate_z < -3 or plate_z > 10").fetchone()[0] == 0


def test_headline_numbers(built):
    """The fixture day's numbers as the marts give them; pipeline/README.md quotes these."""
    s, first, *_ = built
    con = duckdb.connect(str(s.duckdb_path), read_only=True)
    b = con.execute(f"select * from marts.league_baselines where game_date = '{DAY}'").df().iloc[0]
    assert (int(b.games), int(b.pitches), int(b.pitchers), int(b.tracking_outliers)) == (14, 3928, 126, 1)
    assert round(b.ff_velo, 1) == 94.6
    assert (round(100 * b.zone_rate, 1), round(100 * b.swing_rate, 1), round(100 * b.whiff_rate, 1),
            round(100 * b.csw_rate, 1)) == (47.9, 49.3, 25.3, 27.6)
    assert round(b.woba, 3) == 0.322
    top = con.execute(f"select pitcher_name, pitches, whiffs from marts.pitcher_game where game_date = '{DAY}' "
                      "order by whiffs desc, pitches desc limit 1").fetchone()
    assert top == ("Scherzer, Max", 114, 19)
    assert "| 14 | 3928 | 126 | 94.6 |" in Path(first.report).read_text()
