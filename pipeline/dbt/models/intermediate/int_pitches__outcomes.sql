-- Pitch outcomes as flags. Swings and whiffs follow the rest of the repo (baseball/edge/shape_exposure.py): bunt
-- attempts are not swings, and foul tips count as whiffs.
select
    p.*,
    description in ('swinging_strike', 'swinging_strike_blocked', 'foul', 'foul_tip', 'hit_into_play') as is_swing,
    description in ('swinging_strike', 'swinging_strike_blocked', 'foul_tip')                         as is_whiff,
    description = 'called_strike'                                                                       as is_called_strike,
    description in ('called_strike', 'swinging_strike', 'swinging_strike_blocked', 'foul_tip')          as is_csw,
    coalesce(zone between 1 and 9, false)                                                              as is_in_zone,
    description = 'hit_into_play'                                                                       as is_in_play,
    case
        when pitch_type in ('FF', 'SI', 'FC', 'FA') then 'fastball'
        when pitch_type in ('SL', 'ST', 'SV', 'CU', 'KC', 'CS', 'KN') then 'breaking'
        when pitch_type in ('CH', 'FS', 'FO', 'SC') then 'offspeed'
        else 'other'
    end as pitch_family
from {{ ref('stg_statcast__pitches') }} p
