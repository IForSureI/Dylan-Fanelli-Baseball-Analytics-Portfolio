"""Build the dbt docs site for GitHub Pages (docs/dbt/index.html): run the fixture day so the catalog has real
columns and types, generate dbt's single-file static docs, and replace this machine's absolute paths with
repo-relative ones. Run: uv run python -m baseball.pipeline.docs"""
from __future__ import annotations

import colorsys
import re
import tempfile
from pathlib import Path

from . import config, dbt, stages

OUT = config.REPO / "docs" / "dbt" / "index.html"
DAY = "2026-09-27"


def build(out: Path = OUT) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        s = config.settings(tmp)
        stages.run_day(s, DAY, fixture=True)
        target = Path(tmp) / "dbt-target"
        dbt.run(s, "docs", "generate", "--static", "--target-path", str(target))
        html = (target / "static_index.html").read_text()
    html = html.replace(str(config.REPO) + "/", "").replace(str(config.REPO), ".")
    html = re.sub(r"(/tmp|/var/folders|/private/var)[^\"'\\\s]*", "target", html)   # temporary build folders
    html = cool_neutrals(html)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def _warm(h: str) -> bool:
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    return 0.07 < hue < 0.17 and light > 0.80 and sat > 0.15


def cool_neutrals(html: str) -> str:
    """dbt's stylesheet uses a few warm tints (cream highlights); my pages stay on white and cool neutrals, so each
    becomes a cool gray of the same lightness."""
    def swap(m: re.Match) -> str:
        h = m.group(1)
        if not _warm(h.lower()):
            return m.group(0)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        _, light, _ = colorsys.rgb_to_hls(r, g, b)
        rr, gg, bb = colorsys.hls_to_rgb(0.6, light, 0.12)
        return "#%02x%02x%02x" % (round(rr * 255), round(gg * 255), round(bb * 255))
    return re.sub(r"#([0-9a-fA-F]{6})\b", swap, html)


if __name__ == "__main__":
    print(build())
