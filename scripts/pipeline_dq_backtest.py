"""The pipeline's data-quality limits against every 2024-26 regular-season and postseason day in data/raw.

Each day goes through the same run_checks the pipeline uses; the schedule is the day's own game list, so the games
check tests pitches per game. Prints the days that would fail (stop the load) and the days that would warn.
Run: uv run python scripts/pipeline_dq_backtest.py"""
from __future__ import annotations

import duckdb

from baseball.pipeline import validate as v


def main() -> None:
    cols = ", ".join(v.REQUIRED)
    df = duckdb.sql(f"select {cols} from read_parquet('data/raw/league_202*.parquet', union_by_name=true) "
                    "where game_type in ('R','F','D','L','W')").df()
    fails, warns = [], []
    days = df.groupby(df.game_date.astype(str).str[:10])
    for d, g in days:
        sched = {"dates": [{"games": [{"gamePk": int(k), "status": {"abstractGameState": "Final",
                                                                      "detailedState": "Final"}}
                                      for k in g.game_pk.unique()]}]}
        text = g.astype(object).where(g.notna(), None).astype(str).where(g.notna(), None)
        checks = v.run_checks(text, sched)
        if not all(c.passed for c in checks):
            fails.append((d, [f"{c.name}: {c.detail}" for c in checks if not c.passed]))
        if any(c.warn for c in checks):
            warns.append((d, [f"{c.name}: {c.detail}" for c in checks if c.warn]))
    print(f"{len(days)} days; {len(fails)} would fail; {len(warns)} would warn")
    for d, why in fails + warns:
        print(d, "|", "; ".join(why))


if __name__ == "__main__":
    main()
