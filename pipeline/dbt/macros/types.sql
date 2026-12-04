{#- Raw columns arrive as text. These cast them the same way on DuckDB (try_cast) and BigQuery (safe_cast). -#}
{% macro as_float(col) -%}{{ dbt.safe_cast(col, dbt.type_float()) }}{%- endmacro %}
{% macro as_int(col) -%}{{ dbt.safe_cast(dbt.safe_cast(col, dbt.type_float()), dbt.type_int()) }}{%- endmacro %}

{#- A value inside its physical limits, else null. -#}
{% macro within(expr, lo, hi) -%}
    case when {{ expr }} between {{ var(lo) }} and {{ var(hi) }} then {{ expr }} end
{%- endmacro %}

{% macro outside(expr, lo, hi) -%}
    coalesce({{ expr }} not between {{ var(lo) }} and {{ var(hi) }}, false)
{%- endmacro %}
