"""Filtered 2D joint series from broadcast pose, handled the way a motion lab handles marker data.

What this is, first: one center-field broadcast camera at 59.94 frames a second, joints from a pose model, in two
dimensions. It is not lab capture and not an in-stadium markerless system (several synchronized high-speed cameras).
The camera is blind to depth, so every "rotation" here is a projection: how far apart the two shoulders (or hips)
sit across the image, not an angle about the spine. A frame is 16.7 ms, so no event is known closer than that.
Nothing here is on the same scale as a lab or stadium-system value and none of it should be compared to one.

Steps, for one swing (keypoints from baseball/video/pose.py, 17 joints by frame with a confidence each):
1. Gap fill. A joint below 0.3 confidence in a frame is missing. A gap of up to 5 frames (83 ms) with good frames
   on both sides is filled with a shape-preserving cubic (PCHIP); a longer gap is left open and nothing is
   measured across it.
2. Low-pass. A zero-lag fourth-order Butterworth: a second-order filter run forward and back (filtfilt), with the
   cutoff raised by 1/0.802 so the two passes together cut at the stated frequency (Winter 2009, ch. 3).
3. Cutoff. Winter's residual analysis, per joint and axis: the RMS gap between raw and filtered at each candidate
   cutoff, a line fitted to the high-cutoff end where only noise is left, and the cutoff where the residual
   equals that line's intercept. It runs on the stride and swing only (1.3 s before contact to 0.2 s after), and
   the study takes the median over swings for each joint and uses that one value.
4. Events, by rule, on the filtered joints (rules in baseball/video/measure.py): foot plant is the lead ankle back
   within 4% of a torso length of its stance level after rising 6% above it; contact is the frame the shoulders
   pass each other across the image plus 6 frames, an offset read by eye on a sample of clips.
5. Series, in torso lengths so a near camera and a far one compare: shoulder-line and hip-line separation across
   the image (the rotation proxies), their rates, the lead-knee angle in the image plane, and the time from the
   hips' fastest turn to the shoulders' (parabola through the peak and its neighbors, so it is not locked to whole
   frames, though one frame is still the honest resolution).
6. Swing cycle. Each series is resampled to 101 points from foot plant (0%) to contact (100%), so swings of
   different lengths compare.
7. Repeatability. Each swing is tracked twice (the second time on mirrored frames, baseball/video/retrack.py). The
   typical error of a measure is SD(pass 1 - pass 2) / sqrt(2); a change in one swing smaller than
   1.96 * sqrt(2) * typical error can't be told from the pose model's own wobble. Beside it, the SD between a
   hitter's swings.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, filtfilt

from baseball.video import measure as M
from baseball.video.pose import IDX, KP

ROOT = Path(__file__).resolve().parents[2]
POSE = ROOT / "data" / "raw" / "video" / "pose_twice"
OUT = ROOT / "reports" / "outputs"
FIG = ROOT / "reports" / "figures"
MIN_CONF, MAX_GAP = 0.3, 5
CUTOFFS = np.arange(1.0, 20.5, 0.5)
TAIL_HZ = 12.0                 # residuals at or above this cutoff are treated as noise only (the fitted line)
WINDOW = (78, 12)              # frames before and after contact given to residual analysis: 1.3 s before, 0.2 s after
DEFAULT_HZ = 6.0               # used only where residual analysis can't run (a series too short)
JOINTS = ["l_shoulder", "r_shoulder", "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle", "r_ankle", "nose"]
STAND = {"arozarena": "R", "chisholm": "L", "lowe": "L"}
METRICS = ["hip_to_shoulder_ms", "shoulder_peak_rate", "hip_peak_rate", "knee_at_plant", "knee_at_contact",
           "knee_change"]
UNITS = {"hip_to_shoulder_ms": "ms", "shoulder_peak_rate": "torso lengths/s", "hip_peak_rate": "torso lengths/s",
         "knee_at_plant": "deg", "knee_at_contact": "deg", "knee_change": "deg"}


# ---------------------------------------------------------------- signal handling
def runs(ok: np.ndarray) -> list[tuple[int, int]]:
    """[start, stop) of every run of True."""
    edges = np.flatnonzero(np.diff(np.concatenate([[False], ok, [False]]).astype(int)))
    return list(zip(edges[::2], edges[1::2]))


def gap_fill(x: np.ndarray, conf: np.ndarray | None = None, min_conf: float = MIN_CONF, max_gap: int = MAX_GAP) -> tuple[np.ndarray, int]:
    """Fill short gaps. Returns the series and how many frames were filled. Frames below `min_conf` count as
    missing; gaps longer than `max_gap`, and gaps at either end, stay NaN."""
    x = np.asarray(x, float).copy()
    if conf is not None:
        x[np.asarray(conf) < min_conf] = np.nan
    good = np.isfinite(x)
    if good.sum() < 4:
        return x, 0
    f = PchipInterpolator(np.flatnonzero(good), x[good], extrapolate=False)
    filled = 0
    for a, b in runs(~good):
        if a > 0 and b < len(x) and b - a <= max_gap:
            x[a:b] = f(np.arange(a, b))
            filled += b - a
    return x, filled


def lowpass(x: np.ndarray, fs: float, fc: float, order: int = 4) -> np.ndarray:
    """Zero-lag Butterworth low-pass of total order `order` (order/2 forward, order/2 back). NaN splits the series:
    each finite run is filtered on its own, and a run too short to filter is returned as it came."""
    x = np.asarray(x, float)
    passes = 2
    c = (2 ** (1 / passes) - 1) ** 0.25                    # 0.802: two passes each cut 3 dB, so each is set higher
    b, a = butter(order // 2, min(fc / c / (fs / 2), 0.99))
    out = x.copy()
    pad = 3 * max(len(a), len(b))
    for i, j in runs(np.isfinite(x)):
        if j - i > pad:
            out[i:j] = filtfilt(b, a, x[i:j])
    return out


def residuals(x: np.ndarray, fs: float, cutoffs: np.ndarray = CUTOFFS) -> np.ndarray:
    x = np.asarray(x, float)
    return np.array([np.sqrt(np.nanmean((x - lowpass(x, fs, fc)) ** 2)) for fc in cutoffs])


def residual_cutoff(x: np.ndarray, fs: float, cutoffs: np.ndarray = CUTOFFS, tail_hz: float = TAIL_HZ) -> dict:
    """Winter's residual analysis. The line through the residuals at cutoffs >= `tail_hz` stands for noise alone;
    its intercept at 0 Hz is the noise RMS, and the chosen cutoff is where the residual curve comes down to it."""
    r = residuals(x, fs, cutoffs)
    tail = cutoffs >= tail_hz
    slope, icpt = np.polyfit(cutoffs[tail], r[tail], 1)
    below = np.flatnonzero(r <= icpt)
    if not len(below) or below[0] == 0:
        fc = float(cutoffs[0]) if len(below) else float(cutoffs[-1])
    else:
        k = below[0]                                         # interpolate between the two cutoffs that bracket it
        fc = float(cutoffs[k - 1] + (r[k - 1] - icpt) / (r[k - 1] - r[k]) * (cutoffs[k] - cutoffs[k - 1]))
    return dict(cutoff=fc, noise_rms=float(icpt), slope=float(slope), residual=r)


def longest_run(x: np.ndarray) -> np.ndarray:
    rr = runs(np.isfinite(x))
    if not rr:
        return x[:0]
    a, b = max(rr, key=lambda t: t[1] - t[0])
    return x[a:b]


def filled(kp: np.ndarray) -> tuple[np.ndarray, int]:
    """Every joint's x and y gap-filled inside the last continuous shot. Confidence becomes 1 where a position
    stands (measured or filled) and 0 where it doesn't, so the event rules read it the same way."""
    out = np.full_like(kp, np.nan)
    out[..., 2] = 0.0
    shot = M.last_shot(kp)
    if not len(shot):
        return out, 0
    a, b = int(shot[0]), int(shot[-1]) + 1
    n = 0
    for j in range(kp.shape[1]):
        for ax in (0, 1):
            out[a:b, j, ax], k = gap_fill(kp[a:b, j, ax], kp[a:b, j, 2])
            n += k
        out[a:b, j, 2] = np.isfinite(out[a:b, j, :2]).all(axis=1).astype(float)
    return out, n


def cutoffs_for(kp_filled: np.ndarray, fs: float, joints=JOINTS, window: tuple[int, int] | None = None) -> dict[str, float]:
    """Residual-analysis cutoff for each joint axis of one swing, on the longest unbroken stretch inside `window`
    (frames). The study passes the stride and swing only: a batter standing still for two seconds before the pitch
    would pull every cutoff down toward what standing still needs."""
    out = {}
    a, b = window or (0, len(kp_filled))
    for name in joints:
        for ax, lab in ((0, "x"), (1, "y")):
            s = longest_run(kp_filled[max(a, 0):b, IDX[name], ax])
            if len(s) >= 60:
                out[f"{name}_{lab}"] = residual_cutoff(s, fs)["cutoff"]
    return out


def filtered(kp_filled: np.ndarray, fs: float, cutoffs: dict[str, float]) -> np.ndarray:
    out = kp_filled.copy()
    for j, name in enumerate(KP):
        for ax, lab in ((0, "x"), (1, "y")):
            out[:, j, ax] = lowpass(kp_filled[:, j, ax], fs, cutoffs.get(f"{name}_{lab}", DEFAULT_HZ))
    return out


# ---------------------------------------------------------------- series and measures
def angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """The angle at b between the segments b-a and b-c, in degrees, frame by frame (image plane)."""
    u, v = a - b, c - b
    cos = (u * v).sum(axis=-1) / (np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1))
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def series(kp: np.ndarray, fs: float, stand: str, torso_px: float) -> dict[str, np.ndarray]:
    lead = M.LEAD[stand]
    rear = "r" if lead == "l" else "l"
    p = lambda n: kp[:, IDX[n], :2]
    sh = (p(f"{lead}_shoulder")[:, 0] - p(f"{rear}_shoulder")[:, 0]) / torso_px
    hp = (p(f"{lead}_hip")[:, 0] - p(f"{rear}_hip")[:, 0]) / torso_px
    return dict(shoulder_sep=sh, hip_sep=hp, shoulder_rate=np.gradient(sh) * fs, hip_rate=np.gradient(hp) * fs,
                knee=angle(p(f"{lead}_hip"), p(f"{lead}_knee"), p(f"{lead}_ankle")))


def peak_time(v: np.ndarray, lo: int, hi: int) -> tuple[float, float]:
    """Frame (with a parabola through the peak and its neighbors) and size of the largest |v| in [lo, hi)."""
    lo, hi = max(lo, 1), min(hi, len(v) - 1)
    w = np.abs(v[lo:hi])
    if not len(w) or not np.isfinite(w).any():
        return np.nan, np.nan
    k = lo + int(np.nanargmax(w))
    y0, y1, y2 = np.abs(v[k - 1]), np.abs(v[k]), np.abs(v[k + 1])
    d = y0 - 2 * y1 + y2
    off = 0.5 * (y0 - y2) / d if np.isfinite(d) and d < 0 else 0.0
    return k + float(np.clip(off, -0.5, 0.5)), float(y1)


def cycle(x: np.ndarray, start: float, end: float, n: int = 101) -> np.ndarray:
    """x resampled to n points from frame `start` (0%) to frame `end` (100%)."""
    t = np.linspace(start, end, n)
    return np.interp(t, np.arange(len(x)), x)


def swing(kp: np.ndarray, fs: float, stand: str, cutoffs: dict[str, float] | None = None, smooth: bool = True) -> dict | None:
    """One swing's measures. `cutoffs` None runs residual analysis on this swing; `smooth` False skips the
    low-pass (gap fill only), which is the raw side of every raw-against-filtered comparison."""
    kf, n_filled = filled(kp)
    if cutoffs is None:
        cutoffs = cutoffs_for(kf, fs)
    k = filtered(kf, fs, cutoffs) if smooth else kf
    m = M.measure(k, fs, stand)
    if m is None:
        return None
    c, sq = int(m["contact_frame"]), int(m["shoulders_square"])
    s = series(k, fs, stand, m["torso_px"])
    ms = 1000.0 / fs
    t_sh, v_sh = peak_time(s["shoulder_rate"], sq - 12, sq + 8)
    t_hp, v_hp = peak_time(s["hip_rate"], sq - 20, sq + 8)
    plant = c - m["down_to_contact_ms"] / ms if np.isfinite(m["down_to_contact_ms"]) else np.nan
    out = dict(contact_frame=c, plant_frame=plant, torso_px=m["torso_px"], frames_filled=n_filled,
               hip_to_shoulder_ms=(t_sh - t_hp) * ms, shoulder_peak_rate=v_sh, hip_peak_rate=v_hp,
               knee_at_contact=float(s["knee"][c]) if c < len(s["knee"]) else np.nan,
               knee_at_plant=float(s["knee"][int(round(plant))]) if np.isfinite(plant) else np.nan)
    out["knee_change"] = out["knee_at_contact"] - out["knee_at_plant"]
    out["series"] = s
    return out


# ---------------------------------------------------------------- the study
def typical_error(a: np.ndarray, b: np.ndarray) -> dict:
    d = np.asarray(a, float) - np.asarray(b, float)
    d = d[np.isfinite(d)]
    if len(d) < 3:
        return dict(n=int(len(d)))
    te = float(np.std(d, ddof=1) / np.sqrt(2))
    return dict(n=int(len(d)), typical_error=te, smallest_real_change=float(1.96 * np.sqrt(2) * te),
                mean_abs_diff=float(np.abs(d).mean()), bias=float(d.mean()))


def load(play_id: str) -> dict:
    z = np.load(POSE / f"{play_id}.npz")
    return dict(fps=float(z["fps"]), kp=z["keypoints"], kp2=z["keypoints_mirror"], hitter=str(z["hitter"]),
                game_pk=int(z["game_pk"]))


def study() -> dict:
    """Every tracked swing: cutoffs by residual analysis, then the measures raw and filtered on both passes."""
    rows = []
    for n in STAND:
        for r in json.loads((OUT / f"{n}_swings.json").read_text()):
            if r["measured"] and (POSE / f"{r['play_id']}.npz").exists():
                rows.append(dict(hitter=n, play_id=r["play_id"], date=r["date"], season=r["season"], page=r["page"],
                                 first_study_contact_frame=r["contact_frame"]))
    # 1. cutoffs: per joint axis, per swing, then the median over swings
    per = {}
    for r in rows:
        z = load(r["play_id"])
        r["fps"] = z["fps"]
        kf = filled(z["kp"])[0]
        m = M.measure(kf, z["fps"], STAND[r["hitter"]])
        if m is None:
            continue
        c = int(m["contact_frame"])
        for k, v in cutoffs_for(kf, z["fps"], window=(c - WINDOW[0], c + WINDOW[1])).items():
            per.setdefault(k, []).append(v)
    cut = {k: float(np.median(v)) for k, v in per.items()}
    cut_table = {k: dict(median=float(np.median(v)), q25=float(np.percentile(v, 25)), q75=float(np.percentile(v, 75)), n=len(v))
                 for k, v in per.items()}
    # 2. the measures: pass 1 and pass 2, raw and filtered
    curves = {}
    for r in rows:
        z = load(r["play_id"])
        for tag, kp, smooth in (("f1", z["kp"], True), ("f2", z["kp2"], True), ("r1", z["kp"], False), ("r2", z["kp2"], False)):
            s = swing(kp, z["fps"], STAND[r["hitter"]], cut, smooth)
            for m in METRICS + ["contact_frame", "plant_frame", "frames_filled", "torso_px"]:
                r[f"{m}_{tag}"] = (float(s[m]) if s and np.isfinite(s[m]) else None)
            if tag == "f1" and s and np.isfinite(s["plant_frame"]) and s["contact_frame"] - s["plant_frame"] >= 3:
                curves[r["play_id"]] = {k: cycle(s["series"][k], s["plant_frame"], s["contact_frame"]) for k in ("shoulder_sep", "hip_sep", "knee")}
    val = lambda m, tag, sel=rows: np.array([np.nan if r[f"{m}_{tag}"] is None else r[f"{m}_{tag}"] for r in sel])
    rep = {}
    for m in METRICS:
        e = dict(unit=UNITS[m], filtered=typical_error(val(m, "f1"), val(m, "f2")), raw=typical_error(val(m, "r1"), val(m, "r2")))
        within = []
        for n in STAND:
            v = val(m, "f1", [r for r in rows if r["hitter"] == n])
            v = v[np.isfinite(v)]
            e[n] = dict(n=int(len(v)), median=float(np.median(v)) if len(v) else None, sd=float(np.std(v, ddof=1)) if len(v) > 2 else None)
            within += list(v - v.mean()) if len(v) > 2 else []
        k = sum(1 for n in STAND if e[n]["sd"] is not None)
        e["between_swing_sd"] = float(np.sqrt(np.sum(np.square(within)) / (len(within) - k))) if len(within) > k else None
        rep[m] = e
    # 3. what the cutoff does: the same measures at two fixed cutoffs, beside raw and the residual-analysis choice
    med = lambda v: float(np.nanmedian(v)) if np.isfinite(v).any() else None
    sens = {"raw": dict(shoulder_peak_rate_median=med(val("shoulder_peak_rate", "r1")), hip_to_shoulder_ms_median=med(val("hip_to_shoulder_ms", "r1")),
                        shoulder_peak_rate_te=rep["shoulder_peak_rate"]["raw"].get("typical_error"), hip_to_shoulder_ms_te=rep["hip_to_shoulder_ms"]["raw"].get("typical_error")),
            "residual": dict(shoulder_peak_rate_median=med(val("shoulder_peak_rate", "f1")), hip_to_shoulder_ms_median=med(val("hip_to_shoulder_ms", "f1")),
                             shoulder_peak_rate_te=rep["shoulder_peak_rate"]["filtered"].get("typical_error"), hip_to_shoulder_ms_te=rep["hip_to_shoulder_ms"]["filtered"].get("typical_error"))}
    for hz in (6.0, 10.0):
        fixed = {f"{n}_{ax}": hz for n in KP for ax in "xy"}
        got = {m: ([], []) for m in ("shoulder_peak_rate", "hip_to_shoulder_ms")}
        for r in rows:
            z = load(r["play_id"])
            ab = [swing(kp, z["fps"], STAND[r["hitter"]], fixed, True) for kp in (z["kp"], z["kp2"])]
            for m in got:
                for i in (0, 1):
                    got[m][i].append(ab[i][m] if ab[i] else np.nan)
        sens[f"{hz:.0f} Hz"] = {f"{m}_median": med(np.array(v[0])) for m, v in got.items()} | {f"{m}_te": typical_error(*v).get("typical_error") for m, v in got.items()}
    ratio = val("shoulder_peak_rate", "f1") / val("shoulder_peak_rate", "r1")
    both = [r for r in rows if r["contact_frame_f1"] is not None and r["contact_frame_f2"] is not None]
    dc = np.array([r["contact_frame_f1"] - r["contact_frame_f2"] for r in both])
    first = [r for r in rows if r["contact_frame_r1"] is not None and r["first_study_contact_frame"] is not None]
    summary = dict(
        swings=len(rows), by_hitter={n: sum(r["hitter"] == n for r in rows) for n in STAND},
        measured_filtered_pass1=int(np.isfinite(val("contact_frame", "f1")).sum()),
        measured_filtered_both=len(both), with_foot_plant=len(curves),
        fps=float(np.median([r["fps"] for r in rows])), frame_ms=float(1000 / np.median([r["fps"] for r in rows])),
        frames_filled_median=float(np.nanmedian(val("frames_filled", "f1"))),
        cutoffs=cut_table,
        cutoff_range=[float(min(cut.values())), float(max(cut.values()))],
        contact_frame_same_both_passes=int((dc == 0).sum()), contact_frame_within_1=int((np.abs(dc) <= 1).sum()),
        contact_frame_max_gap=int(np.abs(dc).max()) if len(dc) else None,
        first_study_contact_matches=int(sum(r["contact_frame_r1"] == r["first_study_contact_frame"] for r in first)), first_study_n=len(first),
        repeatability=rep, cutoff_sensitivity=sens, shoulder_peak_rate_filtered_over_raw=med(ratio),
    )
    return dict(summary=summary, rows=rows, curves=curves, cutoffs=cut)


def example(play_id: str, stand: str, cutoffs: dict[str, float]) -> dict:
    """One swing's lead-knee angle and shoulder separation, raw and filtered, and one joint's residual curve: what
    the figure draws, saved so the figure can be redrawn without the video."""
    z = load(play_id)
    raw, fil = swing(z["kp"], z["fps"], stand, cutoffs, False), swing(z["kp"], z["fps"], stand, cutoffs, True)
    lead = M.LEAD[stand]
    kf = filled(z["kp"])[0]
    c = fil["contact_frame"]
    rc = residual_cutoff(longest_run(kf[max(c - WINDOW[0], 0):c + WINDOW[1], IDX[f"{lead}_knee"], 0]), z["fps"])
    w = slice(max(0, c - 75), c + 10)
    t = (np.arange(len(z["kp"]))[w] - c) * 1000 / z["fps"]
    clean = lambda a: [None if not np.isfinite(v) else round(float(v), 4) for v in a]
    return dict(play_id=play_id, joint=f"{lead}_knee_x", t_ms=clean(t),
                knee_raw=clean(raw["series"]["knee"][w] if raw else np.full(len(t), np.nan)), knee_filtered=clean(fil["series"]["knee"][w]),
                shoulder_rate_raw=clean(raw["series"]["shoulder_rate"][w] if raw else np.full(len(t), np.nan)),
                shoulder_rate_filtered=clean(fil["series"]["shoulder_rate"][w]),
                plant_ms=float((fil["plant_frame"] - c) * 1000 / z["fps"]) if np.isfinite(fil["plant_frame"]) else None,
                residual_hz=[float(v) for v in CUTOFFS], residual_px=clean(rc["residual"]), residual_cutoff=rc["cutoff"],
                residual_noise_px=rc["noise_rms"], residual_slope=rc["slope"])


def save(st: dict, ex: dict) -> None:
    rd = lambda v: round(v, 4) if isinstance(v, float) else v
    (OUT / "swing_kinematics_summary.json").write_text(json.dumps(st["summary"], indent=1, default=float))
    (OUT / "swing_kinematics_swings.json").write_text(json.dumps([{k: rd(v) for k, v in r.items()} for r in st["rows"]], indent=1))
    by = {}
    for r in st["rows"]:
        if r["play_id"] in st["curves"]:
            by.setdefault(r["hitter"], []).append(st["curves"][r["play_id"]])
    curves = {n: {k: dict(n=len(v), mean=[round(float(x), 4) for x in np.nanmean([c[k] for c in v], axis=0)],
                          sd=[round(float(x), 4) for x in np.nanstd([c[k] for c in v], axis=0, ddof=1)] if len(v) > 1 else None)
                  for k in ("shoulder_sep", "hip_sep", "knee")} for n, v in by.items()}
    (OUT / "swing_kinematics_curves.json").write_text(json.dumps(dict(example=ex, cycle=curves), indent=1))


def figure(path: Path | None = None) -> Path:
    """Three panels from the saved outputs: one swing raw against filtered, the residual curve that set the cutoff,
    and each hitter's shoulder-line curve over the swing cycle. Drawn from the joints; no video frame is shown."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    d = json.loads((OUT / "swing_kinematics_curves.json").read_text())
    ex, cy = d["example"], d["cycle"]
    INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
    COL = {"arozarena": "#0C2C56", "chisholm": "#c8392b", "lowe": "#2a8a6a"}
    for ttf in (ROOT / "assets" / "fonts").glob("RobotoCondensed-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update({"font.family": "Roboto Condensed", "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(15, 4.9), dpi=200, facecolor="white")
    for ax in (a1, a2, a3):
        ax.set_facecolor("white")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    num = lambda a: np.array([np.nan if v is None else v for v in a], float)
    t = num(ex["t_ms"])
    a1.plot(t, num(ex["knee_raw"]), color=MUTED, lw=1.0, marker="o", ms=2.6, label="Raw (gap-filled only)")
    a1.plot(t, num(ex["knee_filtered"]), color="#0C2C56", lw=2.2, label="Filtered")
    a1.axvline(0, color=INK, lw=0.8, ls=(0, (3, 3)))
    a1.annotate("contact", (0, 1), xycoords=("data", "axes fraction"), xytext=(-4, -4), textcoords="offset points", ha="right", va="top", fontsize=9, color=INK)
    if ex["plant_ms"] is not None:
        a1.axvline(ex["plant_ms"], color=INK, lw=0.8, ls=(0, (3, 3)))
        a1.annotate("foot plant", (ex["plant_ms"], 1), xycoords=("data", "axes fraction"), xytext=(-4, -4), textcoords="offset points", ha="right", va="top", fontsize=9, color=INK)
    a1.set_xlabel("Time before contact (ms); one dot is one frame, 16.7 ms")
    a1.set_ylabel("Lead-knee angle in the image (degrees)")
    a1.set_title("One swing: the knee angle, raw and filtered", loc="left", fontsize=12, fontweight="bold", color=INK)
    a1.legend(frameon=False, fontsize=9, loc="lower left")

    hz, r = num(ex["residual_hz"]), num(ex["residual_px"])
    a2.plot(hz, r, color="#0C2C56", lw=2.0, marker="o", ms=3)
    a2.plot([0, hz[-1]], [ex["residual_noise_px"], ex["residual_noise_px"] + ex["residual_slope"] * hz[-1]], color="#c8392b", lw=1.2)
    a2.axhline(ex["residual_noise_px"], color=MUTED, lw=0.8, ls=(0, (3, 3)))
    a2.axvline(ex["residual_cutoff"], color=MUTED, lw=0.8, ls=(0, (3, 3)))
    a2.annotate(f"cutoff {ex['residual_cutoff']:.1f} Hz", (ex["residual_cutoff"], r.max()), xytext=(6, -2), textcoords="offset points", fontsize=9, color=INK, va="top")
    a2.annotate("noise line (fit at 12 Hz and up)", (hz[-1], ex["residual_noise_px"] + ex["residual_slope"] * hz[-1]), xytext=(-4, 22), textcoords="offset points", fontsize=9, color="#c8392b", ha="right")
    a2.set_xlim(0, hz[-1] + 0.5)
    a2.set_xlabel("Candidate cutoff (Hz)")
    a2.set_ylabel("RMS of raw minus filtered (pixels)")
    a2.set_title("Residual analysis picks the cutoff (same swing, lead knee x)", loc="left", fontsize=12, fontweight="bold", color=INK)

    x = np.arange(101)
    for n, c in cy.items():
        m = num(c["shoulder_sep"]["mean"])
        a3.plot(x, m, color=COL[n], lw=2.2, label=f"{n.capitalize()} (n = {c['shoulder_sep']['n']})")
        if c["shoulder_sep"]["sd"]:
            sd = num(c["shoulder_sep"]["sd"])
            a3.fill_between(x, m - sd, m + sd, color=COL[n], alpha=0.12, lw=0)
    a3.axhline(0, color=MUTED, lw=0.8)
    a3.set_xlabel("Swing cycle (%): foot plant = 0, contact = 100")
    a3.set_ylabel("Shoulder-line separation (torso lengths)\nlead shoulder minus rear, across the image")
    a3.set_title("Shoulder line over the swing cycle (mean, ±1 SD)", loc="left", fontsize=12, fontweight="bold", color=INK)
    a3.legend(frameon=False, fontsize=9)
    fig.text(0.008, 0.012, "2D pose from MLB's center-field broadcast clips at 59.94 fps (one camera, no depth). Not lab or in-stadium capture. Chart: Dylan Fanelli",
             fontsize=8.5, color=MUTED, ha="left")
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    path = path or FIG / "2026-swing-kinematics.png"
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def run() -> dict:
    st = study()
    # the example is the swing with a foot plant whose filtered measures sit nearest its hitter's medians
    cand = [r for r in st["rows"] if r["play_id"] in st["curves"] and r["knee_at_plant_f1"] is not None and r["knee_at_plant_r1"] is not None]
    med = np.median([r["knee_change_f1"] for r in cand])
    pick = min(cand, key=lambda r: (abs(r["knee_change_f1"] - med), r["play_id"]))
    st["summary"]["example"] = dict(play_id=pick["play_id"], hitter=pick["hitter"], date=pick["date"], page=pick["page"])
    save(st, example(pick["play_id"], STAND[pick["hitter"]], st["cutoffs"]))
    figure()
    return st["summary"]
