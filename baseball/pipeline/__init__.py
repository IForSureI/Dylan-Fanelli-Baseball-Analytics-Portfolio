"""A daily Statcast pipeline: extract one day from Baseball Savant, validate it, land and load it partitioned by game
date, build the dbt models, and publish a run report. DuckDB by default; BigQuery when GCP_PROJECT is set.

The same stage functions run under Airflow (pipeline/dags/statcast_daily.py) and locally (`bb pipeline run --date`)."""
