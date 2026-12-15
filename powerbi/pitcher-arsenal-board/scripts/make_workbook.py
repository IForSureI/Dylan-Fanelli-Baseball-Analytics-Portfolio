"""Combine the extract CSVs into one Excel workbook for Power BI.
Adds keys so the tables relate: ps_key = pitcher_id-season."""
import duckdb, sys
d = sys.argv[1]; out = sys.argv[2]; MIN = int(sys.argv[3]) if len(sys.argv)>3 else 0
c = duckdb.connect()
c.execute(f"create view keep as select pitcher_id, season from '{d}/pitchers.csv' where pitches >= {MIN}")
pit = c.execute(f"""select pitcher_id||'-'||season as ps_key, pitcher_id, pitcher_name,
   pitcher_name||' ('||team||', '||season||')' as pitcher_label, season, throws, team, pitches, games
   from '{d}/pitchers.csv' where pitches >= {MIN} order by pitcher_name, season""").df()
ars = c.execute(f"""select a.pitcher_id||'-'||a.season as ps_key, a.*, l.velo_pct, l.whiff_pct, l.chase_pct, l.rv100_pct, l.pool_size
   from '{d}/arsenal.csv' a left join '{d}/league.csv' l using (pitcher_id, season, pitch_type) semi join keep k on a.pitcher_id=k.pitcher_id and a.season=k.season""").df()
mon = c.execute(f"select pitcher_id||'-'||season as ps_key, month, pitch_type, pitches, velo, swings, whiffs from '{d}/monthly.csv' semi join keep using (pitcher_id, season)").df()
zon = c.execute(f"select pitcher_id||'-'||season as ps_key, pitch_type, zone, sum(pitches) as pitches, sum(swings) as swings, sum(whiffs) as whiffs from '{d}/zones.csv' semi join keep using (pitcher_id, season) group by all").df()
import pandas as pd
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
with pd.ExcelWriter(out, engine='openpyxl') as w:
    for name, df in [('Pitchers',pit),('Arsenal',ars),('Monthly',mon),('Zones',zon)]:
        df.to_excel(w, sheet_name=name, index=False); print(name, len(df))
        ws = w.sheets[name]
        ref = f"A1:{get_column_letter(df.shape[1])}{len(df)+1}"
        t = Table(displayName=name, ref=ref); t.tableStyleInfo = TableStyleInfo(name='TableStyleLight1', showRowStripes=False)
        ws.add_table(t)
