# Airflow 3.4 with the pipeline package, dbt-duckdb and dbt-bigquery. Build from the repo root:
#   docker compose -f pipeline/docker-compose.yml up --build
FROM apache/airflow:3.4.0-python3.12

ARG GIT_SHA=unknown

ENV PIPELINE_HOME=/opt/airflow/pipeline-data \
    DBT_SEND_ANONYMOUS_USAGE_STATS=false \
    AIRFLOW__CORE__LOAD_EXAMPLES=False \
    AIRFLOW__CORE__DAGS_FOLDER=/opt/repo/pipeline/dags \
    PIPELINE_GIT_SHA=${GIT_SHA}

USER root
RUN mkdir -p /opt/repo /opt/airflow/pipeline-data && chown -R airflow:root /opt/repo /opt/airflow/pipeline-data
USER airflow

# The dependencies the pipeline needs, pinned beside Airflow so pip can't move Airflow's own version. The package
# itself goes in without its research dependencies (notebooks, models), which the pipeline never imports.
RUN pip install --no-cache-dir "apache-airflow==3.4.0" "dbt-core==1.12.7" "dbt-duckdb==1.11.1" "dbt-bigquery==1.12.3" \
        "google-cloud-bigquery>=3.40" "db-dtypes>=1.3" duckdb pyarrow pandas requests matplotlib pyyaml

COPY --chown=airflow:root pyproject.toml README.md /opt/repo/
COPY --chown=airflow:root baseball /opt/repo/baseball
COPY --chown=airflow:root pipeline /opt/repo/pipeline
RUN pip install --no-cache-dir --no-deps -e /opt/repo
