"""Every pitch a catcher had to receive, with the catcher behind the plate and whether it got away (MLB Stats API).

Statcast's pitch file does not flag a wild pitch or passed ball that happens in the middle of a plate appearance,
so the blocking check in the catcher defense study reads the league's own play-by-play instead.

Sources (public, no key; one game is two GET requests):
- Schedule:      https://statsapi.mlb.com/api/v1/schedule?sportId=1&season=Y&gameType=R
- Play-by-play:  https://statsapi.mlb.com/api/v1/game/<gamePk>/playByPlay
- Box score:     https://statsapi.mlb.com/api/v1/game/<gamePk>/boxscore   (the starting catchers)

Grain: one row per pitch that was not hit, fouled or thrown on purpose off the plate: balls, called strikes and
swinging strikes (codes B, *B, C, S, W, M) with tracked location. Each row carries:
- the catcher: the starter from the box score, replaced whenever a substitution or switch event puts a player of
  the fielding team at catcher;
- the bases before the pitch: the previous play's end state in the same half-inning, moved forward by every
  runner movement (steal, wild pitch, pickoff, placed runner) that came before the pitch;
- wp / pb: a runner movement or an action event tagged wild_pitch or passed_ball on that pitch.

    uv run python -m baseball.ingest.catcher_pitches 2024 2025 2026

Files: data/catching/pitches_<season>.parquet (not committed; re-pullable) and a line per season in
market/savant/catching/pitch_manifest.json (games, rows, pull date; committed).
"""
from __future__ import annotations

import gzip
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "catching"
MAN = ROOT / "market" / "savant" / "catching" / "pitch_manifest.json"
API = "https://statsapi.mlb.com/api/v1"
KEEP = {"B", "*B", "C", "S", "W", "M"}
AWAY = {"wild_pitch", "passed_ball"}
BASES = ("1B", "2B", "3B")


def _get(url: str, tries: int = 4) -> dict:
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            try:
                b = gzip.decompress(b)
            except OSError:
                pass
            return json.loads(b)
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))
    return {}


def game_pks(season: int) -> list[int]:
    s = _get(f"{API}/schedule?sportId=1&season={season}&gameType=R")
    pks = {g["gamePk"] for d in s["dates"] for g in d["games"] if g["status"]["codedGameState"] == "F"}
    return sorted(pks)


def starting_catchers(box: dict) -> tuple[dict, dict]:
    """({side: catcher id}, {player id: side}) from a box score."""
    start, side_of = {}, {}
    for side in ("home", "away"):
        for p in box["teams"][side]["players"].values():
            pid = p["person"]["id"]
            side_of[pid] = side
            pos = p.get("allPositions") or []
            if pos and pos[0]["abbreviation"] == "C" and str(p.get("battingOrder", "")).endswith("00"):
                start[side] = pid
    return start, side_of


def parse_game(pk: int, pbp: dict, box: dict) -> list[dict]:
    """Rows for one game. Pure function of the two API payloads, so it is tested on a hand-built game."""
    catcher, side_of = starting_catchers(box)
    rows = []
    prev_half, state = None, {}
    for play in pbp["allPlays"]:
        about = play["about"]
        half = (about["inning"], about["halfInning"])
        if half != prev_half:
            state, prev_half = {}, half
        field = "home" if about["halfInning"] == "top" else "away"
        moves = {}
        for r in play["runners"]:
            moves.setdefault(r["details"].get("playIndex"), []).append(r)
        last_pitch = None
        for e in play["playEvents"]:
            i, det = e.get("index"), e["details"]
            if e.get("isPitch"):
                code = det.get("code") or (det.get("call") or {}).get("code")
                xy = (e.get("pitchData") or {}).get("coordinates") or {}
                last_pitch = None
                if code in KEEP and xy.get("pX") is not None and xy.get("pZ") is not None:
                    m = play["matchup"]
                    c = e.get("count", {})
                    last_pitch = dict(
                        game_pk=pk, at_bat=about["atBatIndex"], pitch_number=e.get("pitchNumber"),
                        catcher=catcher.get(field), pitcher=m["pitcher"]["id"], p_throws=m["pitchHand"]["code"],
                        stand=m["batSide"]["code"], px=xy["pX"], pz=xy["pZ"],
                        speed=e["pitchData"].get("startSpeed"), pitch_type=(det.get("type") or {}).get("code"),
                        code=code, balls=c.get("balls"), strikes=c.get("strikes"), outs=c.get("outs"),
                        on1="1B" in state, on2="2B" in state, on3="3B" in state, wp=False, pb=False)
                    rows.append(last_pitch)
            else:
                et = det.get("eventType")
                if et in ("defensive_substitution", "defensive_switch") and (e.get("position") or {}).get("abbreviation") == "C":
                    pid = (e.get("player") or {}).get("id")
                    catcher[side_of.get(pid, field)] = pid
                elif et in ("defensive_substitution", "defensive_switch"):
                    # the catcher moved to another position: nobody is at catcher until the next event names one
                    pid = (e.get("player") or {}).get("id")
                    s = side_of.get(pid, field)
                    if catcher.get(s) == pid:
                        catcher[s] = None
                if et in AWAY and last_pitch is not None:
                    last_pitch["wp" if et == "wild_pitch" else "pb"] = True
            group = moves.get(i, [])
            movers = {r["details"]["runner"]["id"] for r in group}
            for r in group:                       # first take every mover off the base he left ...
                et = r["details"].get("eventType")
                if et in AWAY and last_pitch is not None:
                    last_pitch["wp" if et == "wild_pitch" else "pb"] = True
                mv, rid = r["movement"], r["details"]["runner"]["id"]
                for b in [b for b, who in state.items() if who == rid]:
                    del state[b]
                # a pinch runner moves from a base still held under the name of the man he replaced
                if mv.get("start") in state and state[mv["start"]] not in movers:
                    del state[mv["start"]]
            for r in group:                       # ... then put each one where he ended up
                mv = r["movement"]
                if not mv.get("isOut") and mv.get("end") in BASES:
                    state[mv["end"]] = r["details"]["runner"]["id"]
                elif mv.get("isOut") or mv.get("end") == "score":
                    for b in [b for b, who in state.items() if who == r["details"]["runner"]["id"]]:
                        del state[b]
    return rows


def _one(pk: int) -> list[dict]:
    return parse_game(pk, _get(f"{API}/game/{pk}/playByPlay"), _get(f"{API}/game/{pk}/boxscore"))


def pull(season: int, workers: int = 6) -> pd.DataFrame:
    OUT.mkdir(parents=True, exist_ok=True)
    pks = game_pks(season)
    rows, failed = [], []
    with ThreadPoolExecutor(workers) as ex:
        for k, (pk, res) in enumerate(zip(pks, ex.map(_safe, pks))):
            if res is None:
                failed.append(pk)
            else:
                rows.extend(res)
            if k % 200 == 0:
                print(season, k, len(pks), len(rows), flush=True)
    for pk in failed[:]:
        res = _safe(pk)
        if res is not None:
            rows.extend(res)
            failed.remove(pk)
    d = pd.DataFrame(rows)
    d["season"] = season
    d.to_parquet(OUT / f"pitches_{season}.parquet", index=False)
    MAN.parent.mkdir(parents=True, exist_ok=True)
    man = json.loads(MAN.read_text()) if MAN.exists() else {}
    man[str(season)] = {"source": f"{API}/game/<gamePk>/playByPlay and /boxscore", "games": len(pks) - len(failed),
                        "games_failed": len(failed), "rows": len(d), "pulled": date.today().isoformat()}
    MAN.write_text(json.dumps(dict(sorted(man.items())), indent=1))
    return d


def _safe(pk: int):
    try:
        return _one(pk)
    except Exception:
        return None


if __name__ == "__main__":
    for y in [int(a) for a in sys.argv[1:]] or [2024, 2025, 2026]:
        d = pull(y)
        print(y, len(d), "rows", int((d.wp | d.pb).sum()), "pitches that got away", flush=True)
