"""Within-outing delivery check for the 34 outings in finding 8 of the IL study.

For each outing: his fastballs (four-seam, sinker, cutter) in pitch order, first third against last third,
change in arm angle, release height, extension and velocity. Then the 17 outings followed by an arm stint
against the 17 false alarms (mean difference, permutation p). Writes the result into
reports/outputs/il-video-every-pitch-2026.json under "statcast_first_vs_last".
"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "outputs"
cases = json.loads((OUT / "il-video-coding-2026.json").read_text())["cases"]
need = {(int(c["game_link"].rsplit("/", 1)[1]), int(c["pitcher_id"])): c for c in cases}
cols = ["game_pk", "pitcher", "at_bat_number", "pitch_number", "pitch_type", "release_speed", "arm_angle",
        "release_pos_z", "release_extension"]
parts = [pd.read_parquet(f, columns=cols) for f in sorted(glob.glob(str(ROOT / "data/seq/seq_2026_*.parquet")))]
d = pd.concat(parts)
d = d[d.set_index(["game_pk", "pitcher"]).index.isin(list(need))]
d = d[d.pitch_type.isin(["FF", "SI", "FC"])].sort_values(["game_pk", "pitcher", "at_bat_number", "pitch_number"])
METRICS = {"arm_angle": "arm angle (deg)", "release_pos_z": "release height (ft)",
           "release_extension": "extension (ft)", "release_speed": "velocity (mph)"}
rows = []
for (g, p), x in d.groupby(["game_pk", "pitcher"]):
    c = need[(g, p)]
    t = max(1, len(x) // 3)
    r = {"case": c["case"], "arm_il": bool(c["arm_il_within_14_days"]), "fastballs": int(len(x))}
    for m in METRICS:
        r[m] = round(float(x[m].iloc[-t:].mean() - x[m].iloc[:t].mean()), 3)
    rows.append(r)
R = pd.DataFrame(rows)
rng = np.random.default_rng(2026)
res = {}
for m, label in METRICS.items():
    v = R[m].to_numpy()
    lab = R.arm_il.to_numpy()
    ok = ~np.isnan(v)
    v, lab = v[ok], lab[ok]
    obs = v[lab].mean() - v[~lab].mean()
    perm = [(lambda s: v[s].mean() - v[~s].mean())(rng.permutation(lab)) for _ in range(10000)]
    res[m] = {"label": label, "arm_il_mean": round(float(v[lab].mean()), 3),
              "false_alarm_mean": round(float(v[~lab].mean()), 3), "diff": round(float(obs), 3),
              "p_perm": round(float(np.mean(np.abs(perm) >= abs(obs))), 3), "n": [int(lab.sum()), int((~lab).sum())]}
P = OUT / "il-video-every-pitch-2026.json"
E = json.loads(P.read_text())
E["statcast_first_vs_last"] = {"method": "first third vs last third of his fastballs in the outing; last minus first",
                               "outings": len(R), "by_metric": res,
                               "per_outing": R.sort_values("case").to_dict("records")}
P.write_text(json.dumps(E, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1))
