-- One row per game in the data.
select
    game_pk,
    min(game_date)       as game_date,
    min(game_type)       as game_type,
    min(home_team)       as home_team,
    min(away_team)       as away_team,
    count(*)             as pitches,
    max(inning)          as innings
from {{ ref('stg_statcast__pitches') }}
group by game_pk
