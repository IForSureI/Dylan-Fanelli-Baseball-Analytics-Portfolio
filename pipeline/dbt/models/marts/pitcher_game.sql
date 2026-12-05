-- One row per pitcher per game: workload, velocity and bat-missing.
with p as (select * from {{ ref('int_pitches__outcomes') }})

select
    pitcher_id,
    game_pk,
    min(game_date)                                                         as game_date,
    min(pitcher_name)                                                      as pitcher_name,
    min(pitcher_hand)                                                      as pitcher_hand,
    count(*)                                                               as pitches,
    count(distinct at_bat_number)                                          as batters_faced,
    avg(case when pitch_type in ('FF', 'SI') then release_speed end)       as fastball_velo,
    max(release_speed)                                                     as max_velo,
    sum(case when is_swing then 1 else 0 end)                              as swings,
    sum(case when is_whiff then 1 else 0 end)                              as whiffs,
    {{ dbt.safe_cast("sum(case when is_whiff then 1 else 0 end)", dbt.type_float()) }}
        / nullif(sum(case when is_swing then 1 else 0 end), 0)             as whiff_rate,
    avg(case when is_csw then 1.0 else 0.0 end)                            as csw_rate,
    avg(case when is_in_zone then 1.0 else 0.0 end)                        as zone_rate,
    sum(run_value)                                                         as run_value_batting,
    sum(case when is_tracking_outlier then 1 else 0 end)                   as tracking_outliers
from p
group by pitcher_id, game_pk
