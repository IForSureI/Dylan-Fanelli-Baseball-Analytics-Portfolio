{#- DuckDB: staging, intermediate, marts. BigQuery: statcast_staging, statcast_intermediate, statcast_marts
    (datasets can't nest, so the target dataset is the prefix). -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- elif target.type == 'bigquery' -%}
        {{ target.schema }}_{{ custom_schema_name | trim }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
