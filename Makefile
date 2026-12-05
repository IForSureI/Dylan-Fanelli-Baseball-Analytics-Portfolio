# The Statcast pipeline (pipeline/README.md). Everything here runs offline once `uv sync` has run.
.PHONY: demo test-pipeline dbt-docs airflow-up airflow-down airflow-demo

DEMO_HOME ?= data/pipeline-demo

# One fixture day end to end on DuckDB: extract (from the saved fixture), validate, load, dbt build, run report.
demo:
	UV_OFFLINE=1 uv run bb pipeline run --date 2026-09-27 --fixture --home $(DEMO_HOME)
	@cat $(DEMO_HOME)/reports/run-2026-09-27.md

test-pipeline:
	UV_OFFLINE=1 uv run pytest -q tests/test_pipeline.py

# dbt's static docs for GitHub Pages (docs/dbt/index.html)
dbt-docs:
	UV_OFFLINE=1 uv run python -m baseball.pipeline.docs

# Airflow in Docker with the DAG; runs use the fixtures until PIPELINE_FIXTURE=0
airflow-up:
	GIT_SHA=$$(git rev-parse --short HEAD) PIPELINE_FIXTURE=1 docker compose -f pipeline/docker-compose.yml up --build -d

airflow-down:
	docker compose -f pipeline/docker-compose.yml down

# Trigger the fixture day in the running container and wait for it
airflow-demo:
	docker compose -f pipeline/docker-compose.yml exec airflow airflow dags unpause statcast_daily
	docker compose -f pipeline/docker-compose.yml exec airflow airflow dags trigger statcast_daily --conf '{"game_date": "2026-09-27"}'
