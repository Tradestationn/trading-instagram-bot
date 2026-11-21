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



def _gauge(g):
    """Opening-mood gauge: 5 coloured arc segments + needle rotation (-90 = far left/gap-down, +90 = far right/gap-up)."""
    import math

    gdn = g.get("change") != DASH
    if "mood" in g:
        score = float(g["mood"])
    elif gdn:
        try:
            val = float(str(g["change"]).replace("%", "").replace("+", "").replace(",", "").split()[0])
        except ValueError:
            val = 0.0
        score = max(-1.0, min(1.0, val / (1.5 if "%" in str(g["change"]) else 120.0)))
    else:
        score = 0.0
    cx, cy, R = 150, 150, 112
    cols = ["#FF4141", "#FF8A3D", "#FFC21A", "#9BE15D", "#19E06A"]
    segs = []
    for i, c in enumerate(cols):
        a0, a1 = math.radians(180 - 36 * i - 1.2), math.radians(180 - 36 * (i + 1) + 1.2)
        x0, y0, x1, y1 = cx + R * math.cos(a0), cy - R * math.sin(a0), cx + R * math.cos(a1), cy - R * math.sin(a1)
        segs.append({"d": f"M {x0:.1f} {y0:.1f} A {R} {R} 0 0 1 {x1:.1f} {y1:.1f}", "c": c})
    cls = "up" if score > 0.15 else "dn" if score < -0.15 else "flat"
    return {"segs": segs, "rot": round(score * 90, 1), "cls": cls}


def _spark(series, w=200, h=50, pad=5):
    """Series of closes -> SVG polyline points string ('' if not enough data)."""
    if not series or len(series) < 3:
        return ""
    lo, hi = min(series), max(series)
    span = (hi - lo) or 1.0
    n = len(series) - 1
    return " ".join(f"{i / n * w:.1f},{h - pad - (v - lo) / span * (h - 2 * pad):.1f}" for i, v in enumerate(series))


def _tiles(data, with_spark=False):
    ser = data.get("index_series", {}) if with_spark else {}
    out = []
    for label, key, sk in (("NIFTY 50", "nifty", "nifty"), ("BANK NIFTY", "banknifty", "banknifty"), ("SENSEX", "sensex", "sensex")):
        q = data[key]
        cls = chg_class(q["pct"])
        out.append({"label": label, "price": q["price"], "chg": arrow(q["pct"]), "cls": cls,
                    "spark": _spark(ser.get(sk)), "color": "#FF4141" if cls == "dn" else "#19E06A"})
    return out


def _heat_bg(v):
    """Sector tile colour: green for up, red for down, stronger with bigger moves (+-2% = full colour)."""
    a = min(1.0, abs(v) / 2.0)
    base = (25, 224, 106) if v >= 0 else (255, 65, 65)
    dark = (10, 40, 22) if v >= 0 else (50, 14, 14)
    mix = [int(dark[i] + (base[i] - dark[i]) * (0.35 + 0.65 * a)) for i in range(3)]
    return f"rgb({mix[0]},{mix[1]},{mix[2]})"


def _bars(rows):
    vals = []
    for r in rows:
        try:
            vals.append(abs(float(str(r["pct"]).replace("%", "").replace("+", ""))))
        except ValueError:
            vals.append(0.0)
    m = max(vals + [0.01])
    return [{"name": r["name"], "pct": r["pct"], "w": round(max(8, v / m * 100))} for r, v in zip(rows, vals)]



def _vars_morning(data):
    d, n, s, v, g, f = (data["date"], data["nifty"], data["sensex"], data["vix"],
                        data["gift_nifty"], data["fii_dii"])
    nl, bl, plan = data["nifty_levels"], data["banknifty_levels"], data["trading_plan"]
    gdn = g["change"] != DASH
    gauge = _gauge(g)
    sig_cls = ("bull" if chg_class(g["change"]) == "up" else "bear") if gdn else ""
    return {
        "day": d["day"], "month_year": d["month_year"], "weekday": d["weekday"],
        "closing_rows": [
            {"label": "NIFTY 50", "price": n["price"], "chg": arrow(n["pct"]), "cls": chg_class(n["pct"])},
            {"label": "SENSEX", "price": s["price"], "chg": arrow(s["pct"]), "cls": chg_class(s["pct"])},
            {"label": "INDIA VIX", "price": v["price"], "chg": arrow(v["pct"]), "cls": chg_class(v["pct"])},
        ],
        "gift_title": g.get("title", "Gift Nifty – Early Indication"), "gift_unit": g.get("unit", " Points"),
        "gauge": gauge, "gift_sub": g.get("sub", ""),
        "gift_nifty": g["price"], "gift_diff": g["change"], "gift_class": chg_class(g["change"]),
        "gift_signal": g.get("bias", "Check Gift Nifty before the bell"), "gift_signal_class": sig_cls,
        "cues": data.get("global_cues", []),
        "fii_val": f["fii"], "dii_val": f["dii"], "fii_net": f.get("net", DASH),
        "fii_cls": _flow_cls(f["fii"]), "dii_cls": _flow_cls(f["dii"]),
        **{f"nifty_{k}": nl[k] for k in ("s1", "s2", "s3", "r1", "r2", "r3")},
        **{f"bnk_{k}": bl[k] for k in ("s1", "s2", "r1", "r2")},
        "bear_plan": plan["bearish"], "bull_plan": plan["bullish"],
        "tiles": _tiles(data), "mood_text": (g.get("bias") if g.get("mood") is not None else ""),
        "mood_sub": g.get("sub", ""), "mood_cls": gauge["cls"],
        "wsectors": data.get("watch_sectors", []),
        "wstocks": data.get("watch_stocks", []), "news": data.get("news", []),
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
        **_closing_extra(data),
    }


def _closing_extra(data):
    """Variables for the six post-market cards."""
    heat = [{"name": r["name"].replace("Nifty ", "").upper(), "pct": r["pct"], "bg": _heat_bg(r["val"])}
            for r in data.get("sector_all", [])]
    comm = [{**c, "chg": arrow(f"{c['pct']:+.2f}%"), "cls": chg_class(c["pct"])} for c in (data.get("commodities") or [])]
    w = None
    if w and w["high"] > w["low"]:
        pos = max(0.0, min(1.0, (w["close"] - w["low"]) / (w["high"] - w["low"])))
        below = (1 - w["close"] / w["high"]) * 100
        rng = {"range_pos": round(pos * 100, 1), "range_close": f"NOW {w['close']:,.0f}", "range_low": f"{w['low']:,.0f}",
               "range_high": f"{w['high']:,.0f}",
               "range_text": "AT 52-WEEK HIGH" if below < 0.3 else f"{below:.1f}% BELOW 52-WEEK HIGH",
               "range_cls": "up" if below < 3 else ""}
    else:
        rng = {"range_pos": 50, "range_close": DASH, "range_low": DASH, "range_high": DASH, "range_text": "52-week data unavailable", "range_cls": ""}
    a = data.get("ath")
    ath = None
    if a:
        rows = [{"name": r["name"], "tag": "NEW ALL-TIME HIGH", "cls": "up"} for r in a["hit"]]
        rows += [{"name": r["name"], "tag": f"{r['pct']} from high", "cls": ""} for r in a["near"]]
        ath = {"rows": rows[:4], "n_hit": len(a["hit"]), "n_near": len(a["near"]),
               "head": (f"{len(a['hit'])} at all-time high today" if a["hit"] else "None at all-time high today")}
    bull = data.get("pivot_bias") == "bull"
    nl = data["nifty_levels"]
    text = (f"Above {nl['r1']} → bullish momentum. Below {nl['s1']} → caution." if bull
            else f"Below {nl['s1']} → weakness may continue. Above {nl['r1']} → relief.")
    return {"tiles": _tiles(data, True), "heat": heat, **rng, "ath": ath, "comm": comm,
            "gain_bars": _bars(data["top_gainers"]), "lose_bars": _bars(data["top_losers"]),
            "tomorrow_text": text, "tomorrow_cls": "up" if bull else "dn"}



def _vars_closed(data, kind, reason):
    """Variables for the closed-day (weekend / holiday) reel."""
    wk = data.get("weekly") or {}
    banner = {"sat": "WEEK IN REVIEW", "sun": "WEEK AHEAD", "hol": "MARKET HOLIDAY"}[kind]
    note = {"sat": "Markets closed today · the week at a glance", "sun": "Markets closed today · plan your week",
            "hol": f"{reason.replace('Holiday: ', '')} · NSE & BSE closed today"}[kind]
    t1, t2, t3 = {"sat": ("📊 Weekly Scoreboard", "🔥 Sector Scorecard · This Week", "🏆 Gainers · Losers of the Week"),
                  "sun": ("📊 Last Week's Close", "🎯 Sector Strength · Last Week", "🔭 Key Levels for Monday"),
                  "hol": ("📊 Last Trading Day", "🔥 Sector Scorecard · Last Week", "🔭 Key Levels · Next Session")}[kind]
    cta = {"sat": "💾 Save this weekly wrap 🎯", "sun": "💾 Save this for Monday 🎯", "hol": "💾 Save this · see you next session 🎯"}[kind]
    tiles = _tiles(data, True)
    if kind != "hol" and wk.get("index"):      # weekly % instead of the last day's %
        for t, key in zip(tiles, ("nifty", "banknifty", "sensex")):
            v = wk["index"].get(key)
            if v is not None:
                t["chg"], t["cls"] = arrow(f"{v:+.2f}%"), ("dn" if v < 0 else "up")
                t["color"] = "#FF4141" if v < 0 else "#19E06A"
    sectors = wk.get("sectors") or data.get("sector_all", [])
    heat = [{"name": x["name"].replace("Nifty ", "").upper(), "pct": x["pct"], "bg": _heat_bg(x["val"])} for x in sectors]
    bull = data.get("pivot_bias") == "bull"
    nl, bl = data["nifty_levels"], data["banknifty_levels"]
    text = (f"Above {nl['r1']} → bullish momentum. Below {nl['s1']} → caution." if bull
            else f"Below {nl['s1']} → weakness may continue. Above {nl['r1']} → relief.")
    comm = [{**c, "chg": arrow(f"{c['pct']:+.2f}%"), "cls": chg_class(c["pct"])} for c in (data.get("commodities") or [])]
    return {"banner": banner, "note": note, "t1": t1, "t2": t2, "t3": t3, "cta": cta, "tiles": tiles, "heat": heat,
            "levels_mode": kind != "sat", "comm": comm,
            "gain_bars": _bars(wk.get("gainers") or []), "lose_bars": _bars(wk.get("losers") or []),
            "nifty_s1": nl["s1"], "nifty_s2": nl["s2"], "nifty_r1": nl["r1"], "nifty_r2": nl["r2"],
            "bank_s1": bl["s1"], "bank_s2": bl["s2"], "bank_r1": bl["r1"], "bank_r2": bl["r2"],
            "tomorrow_text": text, "tomorrow_cls": "up" if bull else "dn",
            "day": data["date"]["day"], "month_year": data["date"]["month_year"], "weekday": data["date"]["weekday"]}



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
            stages = [{"stage": i} for i in (1, 2, 3, 4)]; secs = (5, 5, 6, 8); thumb_stage = 3; special = {0: {"intro": [".title-wrap", ".hero .bull"]}}
        elif slot == "closed":
            from market_calendar import closed_kind
            kind = closed_kind() or "sun"
            base, tpl = _vars_closed(data, kind, content.get("reason", "")), "template_closed_reel.html"
            stages = [{"stage": i} for i in (1, 2, 3, 4)]; secs = (5, 5, 5, 8); thumb_stage = 3; special = {0: {"intro": [".banner", ".hero .chart"]}}
        elif slot == "closing":
            base, tpl = _vars_closing(data), "template_postmarket_reel.html"
            stages = [{"stage": i} for i in (1, 2, 3, 4, 5, 6)]; secs = (5, 4, 4, 4, 4, 8); thumb_stage = 5; special = {0: {"intro": [".banner", ".hero .chart"]}}
        else:
            base, tpl = _vars_quiz(data, content), "template_quiz_reel.html"
            stages = [{"stage": i, "reveal": i >= 7} for i in range(1, 8)]; secs = (4, 2, 2, 2, 2, 8, 10); thumb_stage = 5
            special = {0: {"intro": [".qtitle", ".qbox"]}, 5: {"countdown": True}, 6: {"force": [".reveal"], "confetti": True}}
        slot = "morning" if slot == "closed" else slot   # closed-day reel is the morning slot's file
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

    # Closed-day animated reel (weekend / holiday); falls back to the simple card below if anything goes wrong
    if content["mode"] == "weekend_reel":
        res = _motion("closed", data, content, out_dir)
        if res:
            return res
        content["mode"] = "card"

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
        _make_video(list(zip(pngs, (5, 5, 6, 8))), video)   # 24s: sections appear step by step
        return {"type": "video", "path": video, "thumb": pngs[-1]}

    if slot == "closing":
        base = _vars_closing(data)
        pngs = [os.path.join(out_dir, f"closing_s{i}.png") for i in (1, 2, 3, 4, 5, 6)]
        _screenshots([("template_postmarket_reel.html", {**base, "stage": i + 1}, tall, png) for i, png in enumerate(pngs)])
        video = os.path.join(out_dir, "closing_reel.mp4")
        _make_video(list(zip(pngs, (5, 4, 4, 4, 4, 8))), video)   # 29s: one card per step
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
