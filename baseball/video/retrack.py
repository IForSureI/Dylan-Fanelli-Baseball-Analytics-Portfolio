"""Track the measured swings again, twice each, and keep the joint series for the kinematics study.

The swing tables in reports/outputs/ keep what I measured on each clip, not the joints frame by frame. This module
finds each measured swing's clip again from its play id (MLB Stats API: the day's schedule, then each game's
content feed), tracks the batter with the same tracker as the first study, and then tracks him a second time on the
mirror image of every frame. The second pass is the same swing measured twice: the same pixels, a different
inference pass, so the gap between the two is what the pose model alone adds to every number.

Clips and joints go to data/raw/video/ (never committed). Needs the video tools: `uv sync --group video`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from baseball.video import clips as cl
from baseball.video.pose import KP, SCAN_STEP, MIN_BATTER_PX, Tracker, read_frames

OUT = cl.ROOT / "reports" / "outputs"
POSE = cl.RAW / "pose_twice"
# COCO order with every left joint swapped for its right twin: what a mirrored frame's joints need to be put back
SWAP = [KP.index(("r" if n[0] == "l" else "l") + n[1:]) if n[:2] in ("l_", "r_") else i for i, n in enumerate(KP)]


def find_clip(play_id: str, date: str) -> dict | None:
    """The clip of one play: the games on its date, then the one whose content feed lists the play id."""
    sched = cl._get_json(f"{cl.API}/v1/schedule?sportId=1&date={date}", cl.RAW / "schedule" / f"{date}.json")
    for day in sched.get("dates", []):
        for g in day["games"]:
            try:
                c = cl.clip_for(int(g["gamePk"]), play_id)
            except AttributeError:       # a postponed or suspended game's feed has no highlights block
                c = None
            if c:
                return dict(game_pk=int(g["gamePk"]), **c)
    return None


def unmirror(kp: np.ndarray, width: int) -> np.ndarray:
    """Joints found on a left-right mirrored frame, put back in the real frame: x reflected, left and right swapped."""
    out = kp[:, SWAP, :].copy()
    out[..., 0] = (width - 1) - out[..., 0]
    return out


def track_twice(path: Path, tracker: Tracker) -> dict:
    frames, fps = read_frames(path)
    H, W = frames[0].shape[:2]
    start, end, box = tracker.pitch_view(frames)
    kp = np.full((len(frames), 17, 3), np.nan)
    kp2 = kp.copy()
    px = float(box[3] - box[1]) if box is not None else 0.0
    if box is not None and end - start > fps and px >= MIN_BATTER_PX:
        stop = min(len(frames), end + SCAN_STEP)
        kp = tracker.track(frames, start, stop, box)
        # only the tracked frames are mirrored; the rest are never read, and a full second copy of the clip is 2.5 GB
        mirrored = [np.ascontiguousarray(f[:, ::-1]) if start <= i < stop else f for i, f in enumerate(frames)]
        mbox = np.array([(W - 1) - box[2], box[1], (W - 1) - box[0], box[3]])
        kp2 = unmirror(tracker.track(mirrored, start, stop, mbox), W)
    return dict(fps=fps, start=start, end=end, batter_px=px, frame_size=[H, W], keypoints=kp, keypoints_mirror=kp2)


def run(names=("arozarena", "chisholm", "lowe"), part: int = 0, parts: int = 1) -> None:
    """Track every measured swing of the named hitters twice. `part` of `parts` splits the list across processes."""
    todo = [(n, r) for n in names for r in json.loads((OUT / f"{n}_swings.json").read_text()) if r["measured"]]
    tracker = Tracker()
    POSE.mkdir(parents=True, exist_ok=True)
    for i, (n, r) in enumerate(todo):
        out = POSE / f"{r['play_id']}.npz"
        if i % parts != part or out.exists():
            continue
        c = find_clip(r["play_id"], r["date"])
        if c is None:
            print(f"{n} {r['play_id']}: no clip found", flush=True)
            continue
        res = track_twice(cl.download(r["play_id"], c["mp4"]), tracker)
        np.savez_compressed(out, hitter=n, game_pk=c["game_pk"], **{k: np.asarray(v) for k, v in res.items()})
        print(f"{n} {r['play_id']}: {int(np.isfinite(res['keypoints'][:, 0, 0]).sum())} frames", flush=True)


if __name__ == "__main__":
    import sys

    run(part=int(sys.argv[1]) if len(sys.argv) > 1 else 0, parts=int(sys.argv[2]) if len(sys.argv) > 2 else 1)
