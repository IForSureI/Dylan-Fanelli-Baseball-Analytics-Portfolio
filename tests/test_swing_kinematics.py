"""Signal handling for the 2D swing series (baseball/video/kinematics.py): the filter math on made-up signals with
known answers, then the report's headline numbers against its saved output."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from baseball.video import kinematics as K
from baseball.video.pose import IDX, KP
from baseball.video.retrack import unmirror

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "outputs"
REPORT = ROOT / "reports" / "2026-swing-kinematics.md"
FS = 59.94


def test_gap_fill_fills_short_gaps_and_leaves_long_ones():
    t = np.arange(120) / FS
    x = 50 * np.sin(2 * np.pi * 1.5 * t)
    conf = np.ones(120)
    conf[38:41] = 0.1                    # 3 frames: filled
    conf[60:70] = 0.1                    # 10 frames: left open
    conf[:2] = 0.1                       # at the edge: nothing to anchor on, left open
    y, n = K.gap_fill(x, conf)
    assert n == 3
    assert np.abs(y[38:41] - x[38:41]).max() < 0.5        # a smooth curve is recovered inside a short gap
    assert np.isnan(y[60:70]).all() and np.isnan(y[:2]).all()
    assert np.array_equal(y[np.isfinite(y) & (conf > 0.3)], x[np.isfinite(y) & (conf > 0.3)])


def test_gap_fill_does_not_overshoot():
    x = np.array([0, 0, 0, 0, np.nan, np.nan, 10, 10, 10, 10.0])
    y, n = K.gap_fill(x)
    assert n == 2 and (y[4:6] >= 0).all() and (y[4:6] <= 10).all()


def test_lowpass_is_zero_lag_and_cuts_at_the_stated_frequency():
    t = np.arange(600) / FS
    for f, lo, hi in ((1.0, 0.97, 1.0), (6.0, 0.68, 0.74), (18.0, 0.0, 0.03)):
        x = np.sin(2 * np.pi * f * t)
        y = K.lowpass(x, FS, 6.0)
        gain = np.std(y[100:-100]) / np.std(x[100:-100])
        assert lo <= gain <= hi                              # -3 dB (0.707) at the cutoff after both passes
    x = np.sin(2 * np.pi * 2.0 * t)
    y = K.lowpass(x, FS, 6.0)
    lag = np.argmax(np.correlate(y[100:-100], x[100:-100], "full")) - (len(x) - 201)
    assert lag == 0


def test_lowpass_filters_each_side_of_a_gap_on_its_own():
    t = np.arange(200) / FS
    x = np.sin(2 * np.pi * 2 * t) + 0.2 * np.sin(2 * np.pi * 20 * t)
    x[100:110] = np.nan
    y = K.lowpass(x, FS, 6.0)
    assert np.isnan(y[100:110]).all() and np.isfinite(y[:100]).all() and np.isfinite(y[110:]).all()
    assert np.abs(y[20:80] - np.sin(2 * np.pi * 2 * t[20:80])).max() < 0.06


def test_residual_analysis_follows_the_signal_band():
    rng = np.random.default_rng(3)
    t = np.arange(600) / FS
    found = []
    for top in (2.0, 5.0):               # a signal with content up to `top` Hz under the same white noise
        clean = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate(np.linspace(0.5, top, 4))) * 20
        x = clean + rng.normal(0, 1.5, len(t))
        rc = K.residual_cutoff(x, FS)
        found.append(rc["cutoff"])
        assert top < rc["cutoff"] < top + 6.5                # above the signal, not out in the noise
        assert rc["noise_rms"] == pytest.approx(1.5, abs=0.5)  # the line's intercept is the noise the signal carries
        err_raw = np.sqrt(np.mean((x - clean)[60:-60] ** 2))
        err_fil = np.sqrt(np.mean((K.lowpass(x, FS, rc["cutoff"]) - clean)[60:-60] ** 2))
        assert err_fil < 0.9 * err_raw                       # the chosen cutoff brings the series closer to the truth
    assert found[1] > found[0] + 1.5


def test_angle_math():
    a, b = np.array([[0.0, 1.0]]), np.array([[0.0, 0.0]])
    assert K.angle(a, b, np.array([[1.0, 0.0]]))[0] == pytest.approx(90)
    assert K.angle(a, b, np.array([[0.0, -2.0]]))[0] == pytest.approx(180)
    assert K.angle(a, b, np.array([[1.0, 1.0]]))[0] == pytest.approx(45)


def test_peak_time_finds_a_peak_between_frames():
    k = np.arange(60, dtype=float)
    v = -((k - 30.3) ** 2)                # a parabola peaking between frames 30 and 31
    t, _ = K.peak_time(v + 1000, 10, 50)
    assert t == pytest.approx(30.3, abs=0.01)


def test_cycle_resamples_to_101_points():
    x = np.arange(200, dtype=float) * 2
    c = K.cycle(x, 50.5, 80.5)
    assert len(c) == 101 and c[0] == pytest.approx(101) and c[-1] == pytest.approx(161) and c[50] == pytest.approx(131)


def test_typical_error():
    rng = np.random.default_rng(0)
    truth = rng.normal(0, 10, 4000)
    e = K.typical_error(truth + rng.normal(0, 2, 4000), truth + rng.normal(0, 2, 4000))
    assert e["typical_error"] == pytest.approx(2.0, abs=0.1)             # each pass's own error is recovered
    assert e["smallest_real_change"] == pytest.approx(1.96 * np.sqrt(2) * e["typical_error"])


def test_unmirror_puts_a_mirrored_pose_back():
    rng = np.random.default_rng(1)
    kp = rng.uniform(0, 1279, (5, 17, 3))
    mirrored = kp.copy()
    mirrored[..., 0] = 1279 - mirrored[..., 0]       # what the camera's mirror image shows ...
    swap = [KP.index(("r" if n[0] == "l" else "l") + n[1:]) if n[:2] in ("l_", "r_") else i for i, n in enumerate(KP)]
    mirrored = mirrored[:, swap, :]                  # ... where the model calls his left side his right
    assert np.allclose(unmirror(mirrored, 1280), kp)
    assert np.allclose(unmirror(unmirror(kp, 1280), 1280), kp)
    assert swap[IDX["l_knee"]] == IDX["r_knee"] and swap[IDX["nose"]] == IDX["nose"]


def _synthetic_swing(stand="R", noise=0.0, seed=0):
    """A stick figure that stands, lifts its lead foot, plants it and turns: hips first, shoulders 2 frames later."""
    n, fs = 200, FS
    rng = np.random.default_rng(seed)
    kp = np.zeros((n, 17, 3))
    kp[..., 2] = 0.9
    lead, rear = ("l", "r") if stand == "R" else ("r", "l")
    turn = lambda k0: 1 / (1 + np.exp(-(np.arange(n) - k0) / 2.0))          # 0 -> 1 around frame k0
    lift = np.clip(1 - np.abs(np.arange(n) - 95) / 20, 0, 1)                # ankle up from frame 75, down by 115
    base = {"shoulder": 300.0, "hip": 400.0, "knee": 470.0, "ankle": 540.0}
    for part, y in base.items():
        gap = 40 * (2 * turn(140 if part == "shoulder" else 138) - 1) if part in ("shoulder", "hip") else 12
        kp[:, IDX[f"{lead}_{part}"], 0] = 640 + gap / 2
        kp[:, IDX[f"{rear}_{part}"], 0] = 640 - gap / 2
        kp[:, IDX[f"{lead}_{part}"], 1] = kp[:, IDX[f"{rear}_{part}"], 1] = y
    kp[:, IDX[f"{lead}_ankle"], 1] -= 30 * lift
    kp[:, IDX[f"{lead}_knee"], 0] += 25 * lift
    for j in range(5):
        kp[:, j, 0], kp[:, j, 1] = 640, 260
    kp[..., :2] += rng.normal(0, noise, kp[..., :2].shape)
    return kp, fs


def test_swing_measures_on_a_stick_figure():
    kp, fs = _synthetic_swing()
    s = K.swing(kp, fs, "R", cutoffs={}, smooth=True)
    assert s is not None
    assert s["contact_frame"] == pytest.approx(146, abs=1)                  # shoulders pass at 140, plus 6 frames
    assert s["hip_to_shoulder_ms"] == pytest.approx(2 * 1000 / fs, abs=6)   # hips 2 frames ahead of the shoulders
    assert s["plant_frame"] == pytest.approx(114, abs=2)
    # foot down, hips turned: hip (660, 400), knee (646, 470), ankle (646, 540), so 180 - atan(14 / 70) degrees
    assert s["knee_at_contact"] == pytest.approx(180 - np.degrees(np.arctan(14 / 70)), abs=1)
    assert s["knee_at_plant"] > 150


def test_filtering_steadies_a_noisy_stick_figure():
    clean = K.swing(_synthetic_swing()[0], FS, "R", cutoffs={}, smooth=True)
    raw_err, fil_err = [], []
    for seed in range(8):
        kp, fs = _synthetic_swing(noise=2.0, seed=seed)
        r, f = K.swing(kp, fs, "R", cutoffs={}, smooth=False), K.swing(kp, fs, "R", cutoffs={}, smooth=True)
        if r and f:
            raw_err.append(abs(r["shoulder_peak_rate"] - clean["shoulder_peak_rate"]))
            fil_err.append(abs(f["shoulder_peak_rate"] - clean["shoulder_peak_rate"]))
    assert len(fil_err) >= 6 and np.mean(fil_err) < np.mean(raw_err)
# ---------------------------------------------------------------- the report against its saved output
@pytest.fixture(scope="module")
def summary():
    return json.loads((OUT / "swing_kinematics_summary.json").read_text())


def test_saved_output_is_whole(summary):
    rows = json.loads((OUT / "swing_kinematics_swings.json").read_text())
    assert len(rows) == summary["swings"] == sum(summary["by_hitter"].values())
    assert summary["measured_filtered_both"] <= summary["measured_filtered_pass1"] <= summary["swings"]
    assert summary["fps"] == pytest.approx(59.94, abs=0.01)
    for m, e in summary["repeatability"].items():
        f = e["filtered"]
        assert f["smallest_real_change"] == pytest.approx(1.96 * np.sqrt(2) * f["typical_error"])
    curves = json.loads((OUT / "swing_kinematics_curves.json").read_text())
    assert all(len(c["shoulder_sep"]["mean"]) == 101 for c in curves["cycle"].values())
    assert sum(c["shoulder_sep"]["n"] for c in curves["cycle"].values()) == summary["with_foot_plant"]


def test_report_quotes_the_saved_numbers(summary):
    text = REPORT.read_text()
    s, rep = summary, summary["repeatability"]
    assert f"{s['swings']} swings" in text
    assert f"{s['measured_filtered_both']} of the {s['swings']}" in text
    lo, hi = s["cutoff_range"]
    assert f"{lo:.1f} to {hi:.1f} Hz" in text
    for m, e in rep.items():
        row = next(line for line in text.splitlines() if line.startswith(f"| {K_LABELS[m]} "))
        cells = [c.strip() for c in row.strip("|").split("|")]
        fmt = lambda v: f"{v:.1f}"
        assert cells[2] == fmt(e["raw"]["typical_error"]) and cells[3] == fmt(e["filtered"]["typical_error"])
        assert cells[4] == fmt(e["filtered"]["smallest_real_change"]) and cells[5] == fmt(e["between_swing_sd"])
    assert re.search(r"not lab capture", text) and "blind to depth" in text


K_LABELS = {"hip_to_shoulder_ms": "Hip-to-shoulder peak timing", "shoulder_peak_rate": "Peak shoulder-line rate",
            "hip_peak_rate": "Peak hip-line rate", "knee_at_plant": "Lead-knee angle at foot plant",
            "knee_at_contact": "Lead-knee angle at contact", "knee_change": "Lead-knee change, plant to contact"}
