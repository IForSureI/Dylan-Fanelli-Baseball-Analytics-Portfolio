# Pitcher Arsenal Board (Power BI)

A one-page Power BI board for scouting a pitcher's arsenal. Pick a pitcher and season, and it shows every pitch he throws: how much he uses it, its velocity and movement, what hitters do against it, and where it ranks against every other pitch of its type that season.

![Pitcher Arsenal Board, Tarik Skubal 2025](pitcher-arsenal-board.png)

*Tarik Skubal, 2025. His changeup (31.4% usage, 88.0 mph, 15.0 in of arm-side run) drew a 46.8% whiff rate, 96th percentile among changeups thrown 100 or more times that season.*

## What's on the page

| Visual | What it answers |
|---|---|
| Pitcher and pitch-type slicers | Who and which pitches. Every visual follows both. |
| KPI row | Pitches, average velocity, whiff, chase, CSW and run value per 100 for the selection. |
| Arsenal table | Usage, velocity, spin, induced vertical break, arm-side run, extension, whiff, chase, zone, CSW, hard-hit, xwOBA on contact and run value per 100, by pitch. Velocity, whiff and run value also get league percentiles, colored blue (low) to red (high). |
| Movement plot | Induced vertical break against arm-side run, bubble size = pitches thrown. |
| Velocity by month | Each pitch's average velocity, March to October. |
| Location | Share of pitches and whiff rate in each Statcast zone (1-9 in the strike zone, 11-14 outside). |

## Data

- Source: public Statcast pitch data (Baseball Savant), MLB regular season 2024, 2025 and 2026: 2,127,589 pitches after dropping pitchouts, intentional and automatic balls, eephus and slow curves, and pitches Statcast tags only as "other" (FA, mostly position players pitching).
- The board keeps pitcher-seasons with 800 or more pitches: 1,042 pitcher-seasons, 583 pitchers, 1,671,351 pitches.
- Percentiles rank a pitch against every pitch of the same type thrown 100 or more times that season, across all pitchers. A pitch thrown fewer than 100 times gets no percentile.
- `data/pitcher_arsenal_2024_2026.xlsx` holds the four tables the model reads. `scripts/build_extract.py` builds them from the raw Statcast files with DuckDB, and `scripts/make_workbook.py` writes the workbook.

## Definitions

- **Whiff %**: swinging strikes (including foul tips) over swings.
- **Chase %**: swings at pitches outside the zone over pitches outside the zone.
- **CSW %**: called strikes plus whiffs, over pitches.
- **RV/100**: run value per 100 pitches from the pitcher's side, so positive is good for the pitcher (Statcast `delta_run_exp`, sign flipped).
- **Arm-side run**: horizontal break in inches, flipped for left-handers so arm side is positive for everyone.
- **Velocity, spin, movement, extension**: averages weighted by pitches thrown.

## The model

Star schema with five tables:

- `Pitchers`: one row per pitcher-season (key `ps_key` = pitcher id and season), with team and pitch count.
- `Arsenal`: one row per pitcher-season and pitch type, with the counts behind every rate and the league percentiles.
- `Monthly`: pitcher-season, month and pitch type.
- `Zones`: pitcher-season, pitch type and zone.
- `Pitch Types`: a calculated dimension, so one pitch-type filter reaches Arsenal, Monthly and Zones.

All rates are DAX measures built from summed counts (for example `Whiff % = DIVIDE(SUM(Arsenal[whiffs]), SUM(Arsenal[swings]))`), so totals and filtered views stay correct instead of averaging averages. `Usage %` divides a pitch's count by the pitcher's total with the pitch-type filter removed. Percentile measures return blank on the total row.

## Checks

- Tarik Skubal's 2025 changeup in the model (895 pitches, 88.0 mph, 252 whiffs on 538 swings, 46.8%) matches the same numbers computed straight from the raw pitch files in Python.
- For one pitcher-season, the Arsenal, Monthly and Zones tables return the same pitch count for every pitch type through the shared Pitch Types table.

## Open it

The board is saved as a Power BI Project (PBIP), Microsoft's text format for version control.

1. Download and unzip `Pitcher-Arsenal-Board-PBIP.zip`, and download `data/pitcher_arsenal_2024_2026.xlsx`.
2. Open `Pitcher Arsenal Board.pbip` in Power BI Desktop (Windows).
3. In Transform data > Manage parameters, set `DataFile` to the full path of the workbook, then refresh.

The model's measures and table definitions are plain TMDL files inside `Pitcher Arsenal Board.SemanticModel/definition/`, and each visual is a JSON file inside `Pitcher Arsenal Board.Report/definition/pages/`.
