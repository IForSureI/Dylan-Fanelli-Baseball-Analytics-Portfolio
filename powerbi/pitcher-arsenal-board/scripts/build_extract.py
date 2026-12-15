"""Build the Power BI extract for the Pitcher Arsenal Board.
Source: public Statcast pitch data (Baseball Savant), regular season 2024-2026,
as stored in the portfolio repo's data/raw/league_*.parquet.
Output: one Excel workbook with five tables (Pitchers, Arsenal, Monthly, Zones, League)."""
import duckdb, sys, os
src = sys.argv[1]; out = sys.argv[2]
c = duckdb.connect()
c.execute(f"""
create view p as
select *,
  case when inning_topbot='Top' then home_team else away_team end as pit_team,
  description in ('swinging_strike','swinging_strike_blocked','foul_tip','missed_bunt') as is_whiff,
  description in ('swinging_strike','swinging_strike_blocked','foul_tip','foul','foul_bunt','missed_bunt','hit_into_play','foul_pitchout','bunt_foul_tip') as is_swing,
  description in ('called_strike') as is_called_strike,
  zone between 1 and 9 as in_zone,
  (case when p_throws='R' then -pfx_x else pfx_x end)*12 as hb_arm_in,
  pfx_z*12 as ivb_in
from read_parquet('{src}/league_*.parquet')
where game_type='R' and pitch_type is not null and pitch_type not in ('PO','IN','EP','FA','AB','CS')
""")
# Pitchers: one row per pitcher-season (team = team with most pitches that season)
c.execute("""
create table pitchers as
with t as (select pitcher, game_year, pit_team, count(*) as n from p group by all),
top as (select pitcher, game_year, arg_max(pit_team, n) as team from t group by all),
base as (select pitcher, game_year, any_value(player_name) as pitcher_name, any_value(p_throws) as throws,
                count(*) as pitches, count(distinct game_pk) as games from p group by all)
select b.pitcher as pitcher_id, b.pitcher_name, b.game_year as season, b.throws, top.team, b.pitches, b.games
from base b join top using (pitcher, game_year)
""")
c.execute("""
create table arsenal as
select pitcher as pitcher_id, game_year as season, pitch_type, any_value(pitch_name) as pitch_name,
  count(*) as pitches,
  round(avg(release_speed),1) as velo, round(max(release_speed),1) as max_velo,
  round(avg(release_spin_rate)) as spin, round(avg(ivb_in),1) as ivb_in, round(avg(hb_arm_in),1) as hb_arm_in,
  round(avg(release_extension),2) as extension, round(avg(arm_angle),1) as arm_angle,
  sum(is_swing::int) as swings, sum(is_whiff::int) as whiffs,
  sum((not in_zone)::int) as out_zone, sum((is_swing and not in_zone)::int) as chases,
  sum(in_zone::int) as in_zone, sum(is_called_strike::int) as called_strikes,
  round(-sum(delta_run_exp),2) as run_value,
  sum(case when type='X' then 1 else 0 end) as balls_in_play,
  sum(case when type='X' and launch_speed>=95 then 1 else 0 end) as hard_hit,
  round(sum(estimated_woba_using_speedangle) filter (where type='X'),3) as xwoba_con_sum
from p group by all
""")
c.execute("""
create table monthly as
select pitcher as pitcher_id, game_year as season, month(strptime(game_date,'%Y-%m-%d')) as month,
  pitch_type, count(*) as pitches, round(avg(release_speed),2) as velo,
  sum(is_swing::int) as swings, sum(is_whiff::int) as whiffs
from p group by all
""")
c.execute("""
create table zones as
select pitcher as pitcher_id, game_year as season, pitch_type, stand as batter_side, zone,
  count(*) as pitches, sum(is_swing::int) as swings, sum(is_whiff::int) as whiffs,
  round(-sum(delta_run_exp),2) as run_value
from p where zone is not null group by all
""")
# League percentiles per pitch type and season, among pitch types thrown 100+ times
c.execute("""
create table league as
with a as (select *, whiffs*1.0/nullif(swings,0) as whiff_rate, chases*1.0/nullif(out_zone,0) as chase_rate,
                  run_value*100.0/pitches as rv100 from arsenal where pitches>=100)
select pitcher_id, season, pitch_type,
  round(100*percent_rank() over (partition by season, pitch_type order by velo)) as velo_pct,
  round(100*percent_rank() over (partition by season, pitch_type order by whiff_rate)) as whiff_pct,
  round(100*percent_rank() over (partition by season, pitch_type order by chase_rate)) as chase_pct,
  round(100*percent_rank() over (partition by season, pitch_type order by rv100)) as rv100_pct,
  count(*) over (partition by season, pitch_type) as pool_size
from a
""")
os.makedirs(out, exist_ok=True)
for t in ['pitchers','arsenal','monthly','zones','league']:
    c.execute(f"copy {t} to '{out}/{t}.csv' (header, delimiter ',')")
    print(t, c.execute(f'select count(*) from {t}').fetchone()[0])
print('pitches', c.execute('select count(*) from p').fetchone()[0])
