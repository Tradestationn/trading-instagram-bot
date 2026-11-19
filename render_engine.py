"""
Rendering engine for @tradestationn.

  morning (market open)            -> 1080x1920 23s reel, sections appear in 4 steps
  closing (market open)            -> 1080x1920 24s reel, sections appear in 4 steps
  morning / closing (market closed) -> 1080x1350 Pillow text card
  quiz                             -> 1080x1920 30s reel: question, options A-D one by one, then the answer
  reel                             -> 1080x1920 30s video from the education template

render_slot() returns {"type": "photo"|"video", "path": ..., "thumb": ...}
"""

import os
import subprocess

from jinja2 import Template

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = "generated"
DASH = "—"


# --------------------------------------------------------------------------- small helpers
def _p(name):
    return os.path.join(HERE, name)


def chg_class(val):
    """'up' / 'dn' CSS class from a signed string such as '+0.23%' or '-12.5'."""
    try:
        return "dn" if float(str(val).replace("%", "").replace(",", "").replace("+", "").strip()) < 0 else "up"
    except ValueError:
        return "up"


def arrow(pct):
    """'+0.23%' -> '▲ 0.23%'   '-1.10%' -> '▼ 1.10%'   '—' -> '—'"""
    s = str(pct).strip()
    if s == DASH:
        return DASH
    return f"{'▼' if s.startswith('-') else '▲'} {s.lstrip('+-')}"


def _rows(rows, prefix, n=3, extra=None):
    """Flatten [{'name','pct'}...] into {prefix1_name, prefix1_chg, ...}."""
    out = {}
    for i in range(n):
        r = rows[i] if i < len(rows) else {"name": DASH, "pct": DASH}
        out[f"{prefix}{i + 1}_name"] = r["name"]
        out[f"{prefix}{i + 1}_chg"] = r["pct"]
    return out


# --------------------------------------------------------------------------- template variables
def get_hero_b64():
    import base64
    for name in ("hero_bull.jpg", "assets/hero_bull.jpg"):   # top-level copy first, then assets/
        path = _p(name)
        if os.path.exists(path):
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode("ascii")
    return ""


def _css():
    with open(_p("theme.css"), "r", encoding="utf-8") as f:
        return f.read()


ARROW_SVG = (
    '<svg width="520" height="300" viewBox="0 0 520 300" xmlns="http://www.w3.org/2000/svg">'
    '<defs><filter id="g"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/>'
    '<feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
    '<g filter="url(#g)">'
    '<g stroke-width="4"><line x1="40" y1="150" x2="40" y2="290" stroke="#FF4141"/><rect x="26" y="190" width="28" height="60" fill="#FF4141"/>'
    '<line x1="110" y1="120" x2="110" y2="270" stroke="#19E06A"/><rect x="96" y="150" width="28" height="80" fill="#19E06A"/>'
    '<line x1="180" y1="140" x2="180" y2="280" stroke="#FF4141"/><rect x="166" y="180" width="28" height="70" fill="#FF4141"/>'
    '<line x1="250" y1="90" x2="250" y2="250" stroke="#19E06A"/><rect x="236" y="120" width="28" height="90" fill="#19E06A"/>'
    '<line x1="320" y1="70" x2="320" y2="230" stroke="#19E06A"/><rect x="306" y="100" width="28" height="90" fill="#19E06A"/>'
    '<line x1="390" y1="40" x2="390" y2="200" stroke="#19E06A"/><rect x="376" y="70" width="28" height="90" fill="#19E06A"/></g>'
    '<polyline points="20,210 120,150 200,175 290,95 380,60 470,22" fill="none" stroke="#19E06A" stroke-width="9" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
    '<polygon points="500,8 436,22 472,66" fill="#19E06A"/></g></svg>'
)


def _row(name, chg, cls=None):
    return {"name": name, "chg": chg, "cls": cls or chg_class(chg)}


def _rows(rows, n=3):
    rows = list(rows)[:n]
    rows += [{"name": DASH, "pct": DASH}] * (n - len(rows))
    return [_row(r["name"], r["pct"]) for r in rows]


def _flow_cls(v):
    """FII/DII box style from a '+2,412 Cr' string."""
    if v == DASH:
        return "na"
    return "neg" if v.startswith("-") else "pos"


def _flow_txt(v):
    return "dn" if v.startswith("-") else "up"


def _vars_morning(data):
    d, n, s, v, g, f = (data["date"], data["nifty"], data["sensex"], data["vix"],
                        data["gift_nifty"], data["fii_dii"])
    nl, bl, plan = data["nifty_levels"], data["banknifty_levels"], data["trading_plan"]
    gdn = g["change"] != DASH
    sig_cls = ("bull" if chg_class(g["change"]) == "up" else "bear") if gdn else ""
    return {
        "day": d["day"], "month_year": d["month_year"], "weekday": d["weekday"],
        "closing_rows": [
            {"label": "NIFTY 50", "price": n["price"], "chg": arrow(n["pct"]), "cls": chg_class(n["pct"])},
            {"label": "SENSEX", "price": s["price"], "chg": arrow(s["pct"]), "cls": chg_class(s["pct"])},
            {"label": "INDIA VIX", "price": v["price"], "chg": arrow(v["pct"]), "cls": chg_class(v["pct"])},
        ],
        "gift_title": g.get("title", "Gift Nifty – Early Indication"), "gift_unit": g.get("unit", " Points"),
        "gift_nifty": g["price"], "gift_diff": g["change"], "gift_class": chg_class(g["change"]),
        "gift_signal": g.get("bias", "Check Gift Nifty before the bell"), "gift_signal_class": sig_cls,
        "cues": data.get("global_cues", []),
        "fii_val": f["fii"], "dii_val": f["dii"], "fii_net": f.get("net", DASH),
        "fii_cls": _flow_cls(f["fii"]), "dii_cls": _flow_cls(f["dii"]),
        **{f"nifty_{k}": nl[k] for k in ("s1", "s2", "s3", "r1", "r2", "r3")},
        **{f"bnk_{k}": bl[k] for k in ("s1", "s2", "r1", "r2")},
        "bear_plan": plan["bearish"], "bull_plan": plan["bullish"],
    }


def _vars_closing(data):
    d, f = data["date"], data["fii_dii"]
    nl = data["nifty_levels"]

    def idx(label, q):
        return {"label": label, "price": q["price"], "chg": f"{q['change']} ({q['pct']})",
                "cls": chg_class(q["pct"]), "arrow": "▼" if q["pct"].startswith("-") else "▲"}

    return {
        "day": d["day"], "month_year": d["month_year"], "weekday": d["weekday"],
        "closing_rows": [idx("NIFTY 50", data["nifty"]), idx("SENSEX", data["sensex"]),
                         idx("BANK NIFTY", data["banknifty"]), idx("INDIA VIX", data["vix"])],
        **{f"nifty_{k}": nl[k] for k in ("s1", "s2", "s3", "r1", "r2", "r3")},
        "top_rows": _rows(data["top_performers"]), "weak_rows": _rows(data["weak_sectors"]),
        "gain_rows": _rows(data["top_gainers"]), "lose_rows": _rows(data["top_losers"]),
        "fii_val": f["fii"], "dii_val": f["dii"], "fii_net": f.get("net", DASH),
        "fii_cls": _flow_txt(f["fii"]) if f["fii"] != DASH else "", "dii_cls": _flow_txt(f["dii"]) if f["dii"] != DASH else "",
        "market_takeaway": data["market_takeaway"], "arrow_svg": ARROW_SVG,
    }


def _vars_quiz(data, content):
    q, d = content["quiz"], data["date"]
    idx = "ABCD".index(q["answer"])
    return {
        "day": d["day"], "month_year": d["month_year"], "weekday": d["weekday"],
        "question": q["question"], "options": list(zip("ABCD", q["options"])),
        "correct_letter": q["answer"],
        "correct_answer": f"{q['answer']}) {q['options'][idx]}",
        "answer_explanation": q["explanation"],
    }


def _vars_reel(data, content):
    les, d = content["lesson"], data["date"]
    return {
        "day": d["day"], "month_year": d["month_year"], "weekday": d["weekday"],
        "edu_title": les["title"], "edu_subtitle": les["subtitle"],
        "tips": les["tips"], "golden_takeaway": les["takeaway"],
    }


# --------------------------------------------------------------------------- Playwright + ffmpeg
def _screenshots(jobs):
    """jobs: [(template_file, vars, viewport, out_png), ...] rendered in one browser session."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for template_file, render_vars, viewport, out_png in jobs:
                with open(_p(template_file), "r", encoding="utf-8") as f:
                    html = Template(f.read()).render(css=_css(), hero_b64=get_hero_b64(), **render_vars)
                page = browser.new_page(viewport=viewport)
                page.set_content(html)
                try:
                    page.wait_for_load_state("networkidle", timeout=15000)  # web fonts
                except Exception:
                    pass  # offline / slow font CDN: render with fallback fonts
                page.screenshot(path=out_png)
                page.close()
                print(f"Rendered image: {out_png}")
        finally:
            browser.close()


def _ensure_audio():
    audio = _p("assets/trading_beat.wav")
    if not os.path.exists(audio):
        try:
            import make_audio
            make_audio.generate(audio)
        except Exception as e:
            print(f"Audio generation warning: {e}")
    return audio if os.path.exists(audio) else None


def _ffmpeg(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + res.stderr.decode("utf-8", errors="ignore")[-800:])


def _make_video(frames, out_video, pad=False):
    """frames: [(png, seconds), ...] -> H.264 MP4 (+ background music if available), exactly sum(seconds)."""
    total = sum(sec for _, sec in frames)
    audio = _ensure_audio()
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for png, sec in frames:
        cmd += ["-framerate", "10", "-loop", "1", "-t", str(sec), "-i", png]
    if audio:
        cmd += ["-i", audio]
    if pad:  # fit any still into a 1080x1920 canvas (used for the closed-day card)
        pre = ";".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
                       f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x04060a,setsar=1[p{i}]" for i in range(len(frames)))
        chain = "".join(f"[p{i}]" for i in range(len(frames)))
        graph = f"{pre};{chain}concat=n={len(frames)}:v=1:a=0,format=yuv420p[v]"
    else:
        chain = "".join(f"[{i}:v]" for i in range(len(frames)))
        graph = f"{chain}concat=n={len(frames)}:v=1:a=0,format=yuv420p[v]"
    cmd += ["-filter_complex", graph, "-map", "[v]"]
    if audio:
        cmd += ["-map", f"{len(frames)}:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-r", "30", "-t", str(total), "-movflags", "+faststart", out_video]
    _ffmpeg(cmd)
    print(f"Video compiled: {out_video}")



def _motion(slot, data, content, out_dir):
    """Animated version of the three reels. Returns the result dict, or None if anything goes wrong (stills fallback)."""
    try:
        import motion_engine as M
        from market_calendar import get_ist_now
        v = M.variant_for(get_ist_now().toordinal())
        print(f"Animation variant today: {v['name']}")
        if slot == "morning":
            base, tpl = _vars_morning(data), "template_morning_reel.html"
            stages = [{"stage": i} for i in (1, 2, 3, 4)]; secs = (5, 5, 5, 8); thumb_stage = 3; special = {0: {"intro": [".title-wrap", ".hero .bull"]}}
        elif slot == "closing":
            base, tpl = _vars_closing(data), "template_postmarket_reel.html"
            stages = [{"stage": i} for i in (1, 2, 3, 4)]; secs = (6, 5, 5, 8); thumb_stage = 3; special = {0: {"intro": [".banner", ".hero .chart"]}}
        else:
            base, tpl = _vars_quiz(data, content), "template_quiz_reel.html"
            stages = [{"stage": i, "reveal": i >= 7} for i in range(1, 8)]; secs = (4, 2, 2, 2, 2, 8, 10); thumb_stage = 5
            special = {0: {"intro": [".qtitle", ".qbox"]}, 5: {"countdown": True}, 6: {"force": [".reveal"], "confetti": True}}
        video = os.path.join(out_dir, f"{slot}_reel.mp4")
        thumb = os.path.join(out_dir, f"{slot}_thumb.png")
        M.render_animated(tpl, base, stages, secs, video, thumb, thumb_stage, v, special)
        return {"type": "video", "path": video, "thumb": thumb}
    except Exception as e:
        print(f"Animated render failed ({type(e).__name__}: {e}) - using the simple version instead")
        return None


# --------------------------------------------------------------------------- public entry point
def render_slot(slot, data, content, out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)

    # Closed-day text card (weekend / holiday) -> Pillow
    if content["mode"] == "card":
        from card_generator import create_trading_card
        path = os.path.join(out_dir, f"{slot}_card.png")
        create_trading_card(content["tag"], content["title"], content["subtitle"],
                            content["bullet_points"], output_path=path)
        print(f"Rendered image: {path}")
        if slot in ("morning", "closing"):  # these two are always reels
            video = os.path.join(out_dir, f"{slot}_reel.mp4")
            _make_video([(path, 15)], video, pad=True)
            return {"type": "video", "path": video, "thumb": path}
        return {"type": "photo", "path": path}

    sq, tall = {"width": 1080, "height": 1350}, {"width": 1080, "height": 1920}

    if slot in ("morning", "closing", "quiz"):
        res = _motion(slot, data, content, out_dir)
        if res:
            return res

    if slot == "morning":
        base = _vars_morning(data)
        pngs = [os.path.join(out_dir, f"morning_s{i}.png") for i in (1, 2, 3, 4)]
        _screenshots([("template_morning_reel.html", {**base, "stage": i + 1}, tall, png) for i, png in enumerate(pngs)])
        video = os.path.join(out_dir, "morning_reel.mp4")
        _make_video(list(zip(pngs, (5, 5, 5, 8))), video)   # 23s: sections appear step by step
        return {"type": "video", "path": video, "thumb": pngs[-1]}

    if slot == "closing":
        base = _vars_closing(data)
        pngs = [os.path.join(out_dir, f"closing_s{i}.png") for i in (1, 2, 3, 4)]
        _screenshots([("template_postmarket_reel.html", {**base, "stage": i + 1}, tall, png) for i, png in enumerate(pngs)])
        video = os.path.join(out_dir, "closing_reel.mp4")
        _make_video(list(zip(pngs, (6, 5, 5, 8))), video)   # 24s: sections appear step by step
        return {"type": "video", "path": video, "thumb": pngs[-1]}

    if slot == "quiz":
        base = _vars_quiz(data, content)
        # 7 steps: question -> option A -> B -> C -> D -> "comment your answer" -> answer reveal (30s total)
        secs = (4, 2, 2, 2, 2, 8, 10)
        pngs = [os.path.join(out_dir, f"quiz_s{i}.png") for i in range(1, 8)]
        _screenshots([("template_quiz_reel.html", {**base, "stage": i + 1, "reveal": i + 1 >= 7}, tall, png)
                      for i, png in enumerate(pngs)])
        video = os.path.join(out_dir, "quiz_reel.mp4")
        _make_video(list(zip(pngs, secs)), video)
        return {"type": "video", "path": video, "thumb": pngs[5]}  # cover: question + all options

    # reel
    png = os.path.join(out_dir, "reel_card.png")
    _screenshots([("template_education.html", _vars_reel(data, content), tall, png)])
    video = os.path.join(out_dir, "reel_reel.mp4")
    _make_video([(png, 30)], video)
    return {"type": "video", "path": video, "thumb": png}
