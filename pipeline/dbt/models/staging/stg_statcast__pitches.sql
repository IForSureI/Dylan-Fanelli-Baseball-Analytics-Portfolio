-- Typed, renamed and deduplicated pitches: one row per game_pk + at_bat_number + pitch_number.
-- Values outside physical limits (tracking glitches) are nulled and the pitch is flagged.
with source as (
    select * from {{ source('statcast_raw', 'statcast_pitches') }}
),

typed as (
    select
        {{ as_int('game_pk') }}                       as game_pk,
        game_date,
        game_type,
        {{ as_int('at_bat_number') }}                 as at_bat_number,
        {{ as_int('pitch_number') }}                  as pitch_number,
        {{ as_int('pitcher') }}                       as pitcher_id,
        player_name                                   as pitcher_name,
        {{ as_int('batter') }}                        as batter_id,
        home_team,
        away_team,
        {{ as_int('inning') }}                        as inning,
        lower(inning_topbot)                          as inning_half,
        {{ as_int('balls') }}                         as balls,
        {{ as_int('strikes') }}                       as strikes,
        {{ as_int('outs_when_up') }}                  as outs,
        stand                                         as batter_side,
        p_throws                                      as pitcher_hand,
        pitch_type,
        pitch_name,
        description,
        events,
        type                                          as result_type,
        {{ as_int('zone') }}                          as zone,
        {{ as_float('release_speed') }}               as release_speed_raw,
        {{ as_float('release_spin_rate') }}           as spin_rate_raw,
        {{ as_float('spin_axis') }}                   as spin_axis,
        {{ as_float('release_extension') }}           as extension_raw,
        {{ as_float('release_pos_x') }}               as release_pos_x,
        {{ as_float('release_pos_z') }}               as release_pos_z,
        {{ as_float('pfx_x') }} * 12                  as horz_break_in,
        {{ as_float('pfx_z') }} * 12                  as induced_vert_break_in,
        {{ as_float('plate_x') }}                     as plate_x_raw,
        {{ as_float('plate_z') }}                     as plate_z_raw,
        {{ as_float('sz_top') }}                      as sz_top,
        {{ as_float('sz_bot') }}                      as sz_bot,
        {{ as_float('launch_speed') }}                as exit_velo,
        {{ as_float('launch_angle') }}                as launch_angle,
        bb_type                                       as batted_ball_type,
        {{ as_float('estimated_woba_using_speedangle') }} as xwoba,
        {{ as_float('woba_value') }}                  as woba_value,
        {{ as_float('woba_denom') }}                  as woba_denom,
        {{ as_float('delta_run_exp') }}               as run_value,
        _loaded_at,
        _run_id
    from source
),

deduped as (
    select *
    from typed
    qualify row_number() over (
        partition by game_pk, at_bat_number, pitch_number
        order by _loaded_at desc
    ) = 1
)

select
    game_pk, game_date, game_type, at_bat_number, pitch_number,
    pitcher_id, pitcher_name, batter_id, home_team, away_team,
    inning, inning_half, balls, strikes, outs, batter_side, pitcher_hand,
    pitch_type, pitch_name, description, events, result_type, zone,
    {{ within('release_speed_raw', 'release_speed_min', 'release_speed_max') }} as release_speed,
    {{ within('spin_rate_raw', 'spin_rate_min', 'spin_rate_max') }}             as spin_rate,
    spin_axis,
    {{ within('extension_raw', 'extension_min', 'extension_max') }}             as extension,
    release_pos_x, release_pos_z, horz_break_in, induced_vert_break_in,
    {{ within('plate_x_raw', 'plate_x_min', 'plate_x_max') }}                   as plate_x,
    {{ within('plate_z_raw', 'plate_z_min', 'plate_z_max') }}                   as plate_z,
    sz_top, sz_bot, exit_velo, launch_angle, batted_ball_type, xwoba, woba_value, woba_denom, run_value,
    (
        {{ outside('release_speed_raw', 'release_speed_min', 'release_speed_max') }}
        or {{ outside('spin_rate_raw', 'spin_rate_min', 'spin_rate_max') }}
        or {{ outside('extension_raw', 'extension_min', 'extension_max') }}
        or {{ outside('plate_x_raw', 'plate_x_min', 'plate_x_max') }}
        or {{ outside('plate_z_raw', 'plate_z_min', 'plate_z_max') }}
    ) as is_tracking_outlier,
    _loaded_at,
    _run_id
from deduped
