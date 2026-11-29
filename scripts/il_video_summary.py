"""Counts behind finding 8 of the IL study, from reports/outputs/il-video-every-pitch-2026.json.

Per flag and per stint, the game-day split, the quiet flags' days to the IL, Fisher tests, and what the
sample implies for all 2026 flags (false alarms weighted by role to the full set). Writes "summary" into the JSON.
"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, fisher_exact


def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


OUT = Path(__file__).resolve().parents[1] / "reports" / "outputs"
P = OUT / "il-video-every-pitch-2026.json"
E = json.loads(P.read_text())
W = json.loads((OUT / "il-warning-2026.json").read_text())
o = E["outings"]
VIS, SAID, QUIET = "visibly hurt", "flagged in words that day or the next", "nothing on game-day video or posts"
cnt = {il: {r: sum(1 for x in o if x["arm_il_within_14_days"] == il and x["game_day_read"] == r) for r in (VIS, SAID, QUIET)}
       for il in (True, False)}
# per stint: a pitcher's flags in the 14 days before one stint count once, at their most visible read
order = {VIS: 0, SAID: 1, QUIET: 2}
stints = {}
for x in o:
    if x["arm_il_within_14_days"]:
        k = x["pitcher"]  # no pitcher in this sample has two true-flag stints; key by stint if one ever does
        stints[k] = min(stints.get(k, QUIET), x["game_day_read"], key=order.get)
per_stint = {r: sum(1 for v in stints.values() if v == r) for r in (VIS, SAID, QUIET)}
quiet_days = sorted(x["days_to_il"] for x in o if x["arm_il_within_14_days"] and x["game_day_read"] == QUIET)
# implied for all 2026 flags: true quiet flags are all of them (the 17 true flags are the full set)
rules = W["rules"]
fa_role = {"starter": rules["chosen_starter"]["test"]["alerts"] - rules["chosen_starter"]["test"]["true_alerts"],
           "reliever": rules["chosen_reliever"]["test"]["alerts"] - rules["chosen_reliever"]["test"]["true_alerts"]}
fa_quiet = 0.0
for role, n in fa_role.items():
    s = [x for x in o if not x["arm_il_within_14_days"] and x["role"] == role]
    fa_quiet += n * sum(1 for x in s if x["game_day_read"] == QUIET) / len(s)
tq = cnt[True][QUIET]
k_quiet = tq + fa_quiet
rate = tq / k_quiet
lo, hi = wilson(tq, round(k_quiet))
base = rules["velo_drop_2.0"]["test"]["base_rate"]


def implied(true_quiet, draws=20000, seed=2026):
    """Quiet-flag stint rate with the false-alarm shares drawn from Beta(1 + quiet, 1 + not quiet) by role,
    so the interval carries the uncertainty of projecting 17 coded false alarms onto all 147."""
    rng = np.random.default_rng(seed)
    fa = np.zeros(draws)
    for role, n in fa_role.items():
        s = [x for x in o if not x["arm_il_within_14_days"] and x["role"] == role]
        q = sum(1 for x in s if x["game_day_read"] == QUIET)
        share = rng.beta(1 + q, 1 + len(s) - q, draws)
        fa += rng.binomial(n, share)
    r = rng.beta(true_quiet + 0.5, fa + 0.5)  # Jeffreys on the stint rate given the quiet count
    return {"median": round(float(np.median(r)), 4), "lo": round(float(np.quantile(r, 0.025)), 4),
            "hi": round(float(np.quantile(r, 0.975)), 4), "p_rate_above_base": round(float(np.mean(r > base)), 3)}

E["summary"] = {
    "per_flag": {"arm_il": cnt[True], "false_alarm": cnt[False]},
    "per_stint": per_stint, "stints": len(stints),
    "quiet_days_to_il": {"values": quiet_days, "median": float(np.median(quiet_days))},
    "fisher_visible_p": round(float(fisher_exact([[cnt[True][VIS], 17 - cnt[True][VIS]], [cnt[False][VIS], 17 - cnt[False][VIS]]])[1]), 3),
    "fisher_quiet_p": round(float(fisher_exact([[tq, 17 - tq], [cnt[False][QUIET], 17 - cnt[False][QUIET]]])[1]), 3),
    "implied_all_flags": {"false_alarms_by_role": fa_role, "false_alarm_quiet_weighted": round(fa_quiet, 1),
                          "quiet_flags": round(k_quiet, 1), "quiet_true": tq, "rate": round(rate, 4),
                          "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "base_rate": round(base, 4),
                          "lift": round(rate / base, 2),
                          "p_vs_base": round(float(binomtest(tq, round(k_quiet), base, alternative="greater").pvalue), 3)},
    "implied_with_extrapolation_uncertainty": implied(tq),
    # common protocol: Cease Sept. 13 (case 26) is "raised out loud" only from the one full-broadcast watch;
    # with first and last innings only, as for the other 33, he would be quiet
    "common_protocol": {"arm_il": {VIS: cnt[True][VIS], SAID: cnt[True][SAID] - 1, QUIET: tq + 1},
                        "quiet_rate": round((tq + 1) / (tq + 1 + fa_quiet), 4),
                        "with_uncertainty": implied(tq + 1)},
    "blind_reads_called_hurt": {
        "arm_il_yes_both": sum(1 for x in o if x["arm_il_within_14_days"] and x["every_pitch_read1_viewer_call"] == "yes"
                               and x["every_pitch_read2_viewer_call"] == "yes"),
        "arm_il_any_maybe": sum(1 for x in o if x["arm_il_within_14_days"] and "maybe" in
                                (x["every_pitch_read1_viewer_call"], x["every_pitch_read2_viewer_call"])),
        "false_alarm_any_yes_or_maybe": sum(1 for x in o if not x["arm_il_within_14_days"] and {"yes", "maybe"} &
                                            {x["every_pitch_read1_viewer_call"], x["every_pitch_read2_viewer_call"]})},
    "clips": {"pitches": E["pitches"], "usable_view": E["pitches"] - len(E["clips_without_pitcher_view"]),
              "replay_or_wide": len(E["clips_without_pitcher_view"])},
}
P.write_text(json.dumps(E, indent=1, ensure_ascii=False))
print(json.dumps(E["summary"], indent=1))
