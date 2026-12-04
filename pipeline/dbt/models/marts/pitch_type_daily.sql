-- League-wide shape and results by pitch type and day.
with p as (select * from {{ ref('int_pitches__outcomes') }} where pitch_type is not null)

select
    game_date,
    pitch_type,
    count(*)                                                    as pitches,
    count(distinct pitcher_id)                                  as pitchers,
    avg(release_speed)                                          as avg_velo,
    avg(spin_rate)                                              as avg_spin,
    avg(induced_vert_break_in)                                  as avg_ivb_in,
    avg(horz_break_in)                                          as avg_hb_in,
    sum(case when is_swing then 1 else 0 end)                   as swings,
    sum(case when is_whiff then 1 else 0 end)                   as whiffs,
    {{ dbt.safe_cast("sum(case when is_whiff then 1 else 0 end)", dbt.type_float()) }}
        / nullif(sum(case when is_swing then 1 else 0 end), 0)  as whiff_rate,
    avg(case when is_in_zone then 1.0 else 0.0 end)             as zone_rate
from p
group by game_date, pitch_type
