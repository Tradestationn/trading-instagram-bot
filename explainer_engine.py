"""
Animated explainer reel (example engine).

    python explainer_engine.py                 # renders generated/explainer_reel.mp4 (30s, 1080x1920)
    python explainer_engine.py --frames        # also saves a few preview frames

Every frame is drawn at an exact time by the page's JavaScript (window.renderAt(t)), screenshotted by
Playwright and piped straight into ffmpeg, so the animation is smooth and fully deterministic.
"""
import argparse
import json
import os
import subprocess

from jinja2 import Template

import render_engine as R
from content_engine import EDU_LESSONS
from data_fetcher import get_ist_date

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 20
DURATION = 30.0

# open, close for 28 illustrative candles: downtrend -> 3 bounces off one zone -> breakout
_SEQ = [(130, 127), (127, 129), (129, 124), (124, 121), (121, 122.5), (122.5, 118), (118, 115), (115, 116),
        (116, 111), (111, 108), (108, 104), (104, 101.5), (101.5, 106), (106, 109), (109, 107), (107, 103),
        (103, 101), (101, 105), (105, 108), (108, 110), (110, 106), (106, 102), (102, 101.2), (101.2, 106.5),
        (106.5, 111), (111, 109), (109, 115), (115, 119)]
_TOUCH_LOWS = {11: 98.7, 16: 99.1, 22: 98.9}


def build_candles():
    out = []
    for i, (o, c) in enumerate(_SEQ):
        h = max(o, c) + 1.2 + (i % 3) * 0.4
        l = _TOUCH_LOWS.get(i, min(o, c) - 1.0 - ((i + 1) % 3) * 0.4)
        out.append({"o": o, "c": c, "h": round(h, 2), "l": round(l, 2)})
    return out


def build_meta(lesson):
    step, start = 0.58, 4.0
    t = lambda i: start + i * step
    return {
        "duration": DURATION, "candle_start": start, "candle_step": step,
        "ymin": 94, "ymax": 134, "zone": [98.5, 102.5], "touches": [11, 16, 22], "confirm": 23,
        "zone_t": 8.0, "stop_t": t(23) + 0.6, "take_t": 23.5,
        "tip_windows": [[8.0, 12.0], [12.0, 17.0], [17.0, 23.0]],
        "captions": [[2.6, "Price falls into an area buyers defend"], [8.0, "Mark a ZONE, not a thin line"],
                     [12.0, "Count the touches: 1 ... 2 ... 3"], [17.0, "Wait for the confirmation candle"],
                     [21.5, "Then enter, with the stop below the zone"]],
    }


def render_explainer(lesson, out_path, fps=FPS, frames_to_save=None):
    from playwright.sync_api import sync_playwright
    d = get_ist_date()
    with open(os.path.join(HERE, "template_explainer.html"), "r", encoding="utf-8") as f:
        html = Template(f.read()).render(
            css=R._css(), hero_b64=R.get_hero_b64(), day=d["day"], month_year=d["month_year"], weekday=d["weekday"],
            edu_title=lesson["title"], edu_subtitle=lesson["subtitle"], tips=lesson["tips"],
            golden_takeaway=lesson["takeaway"], candles_json=json.dumps(build_candles()),
            meta_json=json.dumps(build_meta(lesson)))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    audio = R._ensure_audio()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30",
            "-t", str(DURATION), "-movflags", "+faststart", out_path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    n = int(DURATION * fps)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.set_content(html)
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass
            for k in range(n):
                t = k / fps
                page.evaluate("t => window.renderAt(t)", t)
                ff.stdin.write(page.screenshot(type="jpeg", quality=90))
                if frames_to_save and round(t, 2) in frames_to_save:
                    page.screenshot(path=os.path.join(os.path.dirname(out_path), f"explainer_t{int(t)}.png"))
        finally:
            browser.close()
    ff.stdin.close()
    err = ff.stderr.read().decode("utf-8", errors="ignore")
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed: " + err[-800:])
    print(f"Explainer reel compiled: {out_path}")
    return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", action="store_true", help="also save preview PNGs")
    args = ap.parse_args()
    lesson = next(l for l in EDU_LESSONS if "ZONE" in l["title"])
    render_explainer(lesson, os.path.join("generated", "explainer_reel.mp4"),
                     frames_to_save={1.0, 6.0, 11.0, 15.0, 20.0, 27.0} if args.frames else None)
