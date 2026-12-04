"""Load a validated day into the warehouse's raw layer, partitioned by game date. Re-running a date replaces that
date's partition and nothing else.

Raw keeps every Savant column as text, plus game_date (DATE), _loaded_at and _run_id; typing happens in dbt
staging. DuckDB: delete-then-insert for the date inside one transaction. BigQuery: a load job with WRITE_TRUNCATE
to the partition decorator (table$YYYYMMDD), so no DML runs, which keeps it inside the BigQuery sandbox."""
from __future__ import annotations

from datetime import datetime, timezone

import duckdb
import pandas as pd

from .config import Settings
from .validate import REQUIRED

RAW_SCHEMA = "raw"
RAW_TABLE = "statcast_pitches"
META_COLS = ["game_date", "_loaded_at", "_run_id"]


def _prepare(df: pd.DataFrame, game_date: str, run_id: str) -> pd.DataFrame:
    """Text columns plus the metadata. Every required column is present even on a day with no games, so staging
    always finds the columns it reads."""
    out = df.drop(columns=["game_date"], errors="ignore").astype("string")
    out.columns = [c.strip().lower() for c in out.columns]
    for c in REQUIRED:
        if c != "game_date" and c not in out.columns:
            out[c] = pd.Series(dtype="string")
    out.insert(0, "game_date", pd.Series([pd.Timestamp(game_date).date()] * len(out), dtype="object"))
    out["_loaded_at"] = datetime.now(timezone.utc)
    out["_run_id"] = run_id
    return out


# ---------------------------------------------------------------------------------------------------------- DuckDB
def load_duckdb(settings: Settings, df: pd.DataFrame, game_date: str, run_id: str) -> int:
    settings.duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(settings.duckdb_path))
    try:
        con.execute(f"create schema if not exists {RAW_SCHEMA}")
        fq = f"{RAW_SCHEMA}.{RAW_TABLE}"
        exists = con.execute("select count(*) from information_schema.tables where table_schema = ? and table_name = ?",
                             [RAW_SCHEMA, RAW_TABLE]).fetchone()[0]
        if not exists:
            con.execute(f"create table {fq} (game_date date, _loaded_at timestamptz, _run_id varchar)")
        data = _prepare(df, game_date, run_id)
        have = {r[0] for r in con.execute("select column_name from information_schema.columns "
                                          "where table_schema = ? and table_name = ?", [RAW_SCHEMA, RAW_TABLE]).fetchall()}
        for c in data.columns:   # Savant adds columns now and then; raw takes them as they come
            if c not in have:
                con.execute(f'alter table {fq} add column "{c}" varchar')
        con.execute("begin transaction")
        con.execute(f"delete from {fq} where game_date = ?", [game_date])
        if len(df):
            con.register("incoming", data)
            cols = ", ".join(f'"{c}"' for c in data.columns)
            con.execute(f"insert into {fq} ({cols}) select {cols} from incoming")
            con.unregister("incoming")
        con.execute("commit")
        return int(con.execute(f"select count(*) from {fq} where game_date = ?", [game_date]).fetchone()[0])
    except Exception:
        try:
            con.execute("rollback")
        except duckdb.Error:
            pass
        raise
    finally:
        con.close()


# -------------------------------------------------------------------------------------------------------- BigQuery
SANDBOX_EXPIRATION_MS = 60 * 24 * 3600 * 1000   # the BigQuery sandbox expires tables and partitions at 60 days


def ensure_datasets(client, settings: Settings) -> None:
    """The raw and pipeline datasets, with the sandbox's 60-day partition expiration set as the default so it's
    stated, not a surprise. dbt creates the staging, intermediate and marts datasets itself."""
    from google.cloud import bigquery
    for suffix in (RAW_SCHEMA, "pipeline"):
        ds = bigquery.Dataset(f"{settings.gcp_project}.{settings.bq_dataset}_{suffix}")
        ds.location = settings.bq_location
        ds.default_partition_expiration_ms = SANDBOX_EXPIRATION_MS
        client.create_dataset(ds, exists_ok=True)


def bq_partition(table: str, game_date: str) -> str:
    return f"{table}${game_date.replace('-', '')}"


def bq_job_config(bigquery, schema_cols: list[str]):
    """A WRITE_TRUNCATE load into one day partition. Field addition is allowed for new Savant columns."""
    schema = [bigquery.SchemaField("game_date", "DATE", mode="REQUIRED"),
              bigquery.SchemaField("_loaded_at", "TIMESTAMP"),
              bigquery.SchemaField("_run_id", "STRING")]
    schema += [bigquery.SchemaField(c, "STRING") for c in schema_cols if c not in META_COLS]
    return bigquery.LoadJobConfig(
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(type_=bigquery.TimePartitioningType.DAY, field="game_date"),
        schema_update_options=[bigquery.SchemaUpdateOption.ALLOW_FIELD_ADDITION],
    )


def load_bigquery(settings: Settings, df: pd.DataFrame, game_date: str, run_id: str, client=None) -> int:
    """Credentials come from application-default credentials (gcloud auth application-default login); no keys are
    kept in the repo."""
    from google.cloud import bigquery   # optional dependency group "gcp"

    client = client or bigquery.Client(project=settings.gcp_project, location=settings.bq_location)
    ensure_datasets(client, settings)
    table = f"{settings.gcp_project}.{settings.bq_dataset}_{RAW_SCHEMA}.{RAW_TABLE}"
    data = _prepare(df, game_date, run_id)
    job = client.load_table_from_dataframe(data, bq_partition(table, game_date),
                                           job_config=bq_job_config(bigquery, list(data.columns)))
    job.result()
    return len(data)   # an empty frame truncates the partition: a re-run that now finds no games clears the date


def load(settings: Settings, df: pd.DataFrame, game_date: str, run_id: str) -> int:
    if settings.target == "bigquery":
        return load_bigquery(settings, df, game_date, run_id)
    return load_duckdb(settings, df, game_date, run_id)
