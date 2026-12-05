"""Render a GIF from the REAL output of a demo script (nothing is typed or faked by hand).

    python scripts/make_demo_gif.py            # runs scripts/demo.py, renders docs/demo.gif (needs Pillow)
    python scripts/make_demo_gif.py --service  # runs scripts/demo_service.py, renders docs/demo-approval.gif
    python scripts/make_demo_gif.py --live     # runs scripts/demo.py --live (real model from .env), docs/demo-live.gif

Only two cosmetic changes are made to the captured text: the random temp folder name is shortened, and a prompt line is
shown first. Everything else is exactly what scripts/demo.py printed.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "demo.gif"
FONT_CANDIDATES = [
    "C:/Windows/Fonts/consola.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
]
BG, FG, DIM = (22, 24, 30), (214, 218, 226), (130, 138, 152)
GREEN, YELLOW, CYAN = (126, 214, 140), (240, 200, 110), (120, 200, 230)
SIZE, LINE_H, PAD, MIN_W = 14, 18, 18, 1200


def capture(script: str, extra: list[str] | None = None) -> list[str]:
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT / "src")}
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *(extra or [])],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
        encoding="utf-8",
        timeout=1800,
    )
    if r.returncode != 0:
        raise SystemExit(f"demo failed:\n{r.stdout[-600:]}\n{r.stderr[-600:]}")
    text = re.sub(r"[\\/][^\s]*incident-(?:svc-)?demo-\w+", "<tmp>", r.stdout)
    return text.rstrip("\n").splitlines()


def colour(line: str) -> tuple[int, int, int]:
    s = line.strip()
    if s.startswith("==="):
        return CYAN
    if s.startswith("->") or s.startswith("(1 exposed"):
        return YELLOW
    if (
        s.startswith("RESULT")
        or s.startswith("{")
        or (s.startswith(("execution", "report")) and ("dry_run" in s or "waiting" in s))
    ):
        return GREEN
    if s.startswith(("OFFLINE", "LIVE")):
        return YELLOW
    if s.startswith(("Scripted model", "5.", "6.", "9.")):
        return YELLOW
    if s.startswith(("7.", "8.")):
        return GREEN
    return DIM if s.startswith(("details", "Run files")) else FG


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--service", action="store_true", help="render the approval-flow demo instead of the basic demo")
    ap.add_argument("--live", action="store_true", help="run the basic demo with the REAL model from .env")
    args = ap.parse_args()
    extra: list[str] = []
    if args.service:
        script, out, title = (
            "demo_service.py",
            ROOT / "docs" / "demo-approval.gif",
            "incident-response-agent: human approval over HTTP",
        )
    elif args.live:
        script, out, title = (
            "demo.py",
            ROOT / "docs" / "demo-live.gif",
            "incident-response-agent: live model (real run)",
        )
        extra = ["--live"]
    else:
        script, out, title = "demo.py", OUT, "incident-response-agent: offline demo"
    prompt = (
        "PS C:\\incident-response-agent> .\\scripts\\demo.ps1 -Live"
        if args.live
        else (f"PS C:\\incident-response-agent> python scripts\\{script}" if args.service else None)
    )
    font_path = next((p for p in FONT_CANDIDATES if Path(p).is_file()), None)
    if not font_path:
        print("no monospace font found; install DejaVu Sans Mono", file=sys.stderr)
        return 2
    font = ImageFont.truetype(font_path, SIZE)
    lines = [prompt or "PS C:\\incident-response-agent> .\\scripts\\demo.ps1", *capture(script, extra)]
    width = max(MIN_W, max(int(font.getlength(line)) for line in [title, *lines]) + PAD * 2)
    height = 38 + PAD * 2 + LINE_H * len(lines)
    frames: list[Image.Image] = []
    durations: list[int] = []

    def render(n: int) -> Image.Image:
        im = Image.new("RGB", (width, height), BG)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, width, 30], fill=(36, 39, 48))
        for i, c in enumerate(((240, 100, 90), (240, 190, 80), (110, 200, 110))):
            d.ellipse([14 + i * 20, 9, 26 + i * 20, 21], fill=c)
        d.text(((width - int(font.getlength(title))) // 2, 8), title, font=font, fill=DIM)
        for i, line in enumerate(lines[:n]):
            d.text((PAD, 38 + PAD + i * LINE_H), line, font=font, fill=colour(line) if i else (255, 255, 255))
        return im

    for n in range(1, len(lines) + 1):
        frames.append(render(n))
        nxt = lines[n] if n < len(lines) else ""
        durations.append(1800 if (not nxt or nxt.startswith("===")) else 650 if n == 1 else 130)
    durations[-1] = 5000
    pal = [f.quantize(colors=48, method=Image.Quantize.MEDIANCUT) for f in frames]
    out.parent.mkdir(parents=True, exist_ok=True)
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True, disposal=1)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {len(frames)} frames)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
