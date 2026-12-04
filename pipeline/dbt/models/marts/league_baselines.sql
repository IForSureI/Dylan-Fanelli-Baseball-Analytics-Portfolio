-- One row per day: the league's baseline rates, the reference every pitcher and pitch type is read against.
with p as (select * from {{ ref('int_pitches__outcomes') }})

select
    game_date,
    count(distinct game_pk)                                     as games,
    count(*)                                                    as pitches,
    count(distinct pitcher_id)                                  as pitchers,
    avg(case when pitch_type = 'FF' then release_speed end)     as ff_velo,
    avg(case when is_in_zone then 1.0 else 0.0 end)             as zone_rate,
    avg(case when is_swing then 1.0 else 0.0 end)               as swing_rate,
    {{ dbt.safe_cast("sum(case when is_whiff then 1 else 0 end)", dbt.type_float()) }}
        / nullif(sum(case when is_swing then 1 else 0 end), 0)  as whiff_rate,
    avg(case when is_csw then 1.0 else 0.0 end)                 as csw_rate,
    sum(woba_value) / nullif(sum(woba_denom), 0)                as woba,
    sum(case when is_tracking_outlier then 1 else 0 end)        as tracking_outliers
from p
group by game_date
