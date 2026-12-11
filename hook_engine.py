"""Opening "hook" card (about 2 seconds) put in front of the morning, post-market and lesson reels, and used as the cover image.
Hooks use real data only. If a number is missing, a safe general hook is used instead (never an invented number)."""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK_SECS = 2.2
GREEN, RED, GOLD = "#19e06a", "#ff4141", "#ffc21a"
DASH = "—"

EDU_HOOKS = {
    "RELIANCE EXPLAINED": ("YOU USE RELIANCE", "EVERY SINGLE DAY", "Here's how it makes money"),
    "INFOSYS EXPLAINED": ("HOW DOES A COMPANY EARN", "WITHOUT MAKING ANYTHING?", "Infosys explained in 45 seconds"),
    "HDFC BANK EXPLAINED": ("HOW DOES A BANK", "REALLY MAKE MONEY?", "One simple idea explains it all"),
    "THE 1:3 RISK-REWARD FORMULA": ("YOU CAN LOSE 6 OF 10 TRADES", "AND STILL PROFIT", "Here's the math most traders miss"),
    "POSITION SIZING 101": ("ONE FORMULA DECIDES", "IF YOU SURVIVE YEAR 1", "Position sizing in 30 seconds"),
    "SUPPORT IS A ZONE, NOT A LINE": ("STOP LOSS KEEPS", "GETTING HIT?", "Here's the real reason (it's not bad luck)"),
    "STOP REVENGE TRADING": ("FASTEST WAY TO", "BLOW UP YOUR ACCOUNT", "And how to stop doing it"),
    "BREAKOUT OR TRAP?": ("REAL BREAKOUT", "OR BULL TRAP?", "One thing tells you the truth: volume"),
}


def _ok(v):
    return bool(v) and str(v).strip() not in ("", DASH)


def _num_col(pct):
    return RED if str(pct).strip().startswith("-") else GREEN


def make_hook(slot, data, content):
    """Return {kicker, lines:[(text,color)], sub} or None."""
    mode = content.get("mode")
    try:
        if mode == "weekend_reel":
            from market_calendar import closed_kind
            k = closed_kind()
            if k == "sat":
                return dict(kicker="WEEK IN REVIEW", lines=[("WHAT MOVED THE", "#fff"), ("MARKET THIS WEEK?", GOLD)], sub="Winners, losers and key numbers")
            if k == "hol":
                return dict(kicker="MARKET HOLIDAY", lines=[("MARKET IS CLOSED", "#fff"), ("TODAY. NOW WHAT?", GOLD)], sub="Use the day to prepare")
            return dict(kicker="WEEK AHEAD", lines=[("3 LEVELS TO WATCH", "#fff"), ("THIS WEEK", GOLD)], sub="Support, resistance and key events")
        if slot == "morning":
            p = (data.get("nifty") or {}).get("pct")
            if _ok(p):
                return dict(kicker="MORNING OUTLOOK", lines=[("NIFTY CLOSED", "#fff"), (str(p).strip() if str(p).strip()[0] in "+-" else "+" + str(p).strip(), _num_col(p))],
                            sub="Yesterday. So what should you watch today?")
            return dict(kicker="MORNING OUTLOOK", lines=[("TODAY'S MARKET", "#fff"), ("IN 30 SECONDS", GOLD)], sub="Levels, sectors and news")
        if slot == "closing":
            g = (data.get("top_gainers") or [None])[0]
            if g and _ok(g.get("name")) and _ok(g.get("pct")):
                return dict(kicker="POST-MARKET", lines=[("TODAY'S TOP GAINER", "#fff"), (str(g["name"]), GREEN), (str(g["pct"]), GREEN)],
                            sub="And the sectors that led the market")
            return dict(kicker="POST-MARKET", lines=[("HOW DID THE MARKET", "#fff"), ("CLOSE TODAY?", GOLD)], sub="Scoreboard, sectors and tomorrow's levels")
        if slot == "reel":
            t = (content.get("lesson") or {}).get("title", "")
            if t in EDU_HOOKS:
                a, b, s = EDU_HOOKS[t]
                return dict(kicker=("COMPANY EXPLAINED" if "EXPLAINED" in t else "TRADING LESSON"), lines=[(a, "#fff"), (b, RED if "BLOW" in b or "GETTING" in b else GOLD)], sub=s)
    except Exception as e:
        print(f"Hook skipped ({type(e).__name__}: {e})")
    return None


def _html(h):
    rows = []
    for text, col in h["lines"]:
        size = int(min(150, 980 / (0.66 * max(len(text), 1))))
        rows.append(f'<div class="l" style="font-size:{size}px;color:{col}">{text}</div>')
    import render_engine as R
    return f"""<!doctype html><meta charset="utf-8"><style>
{R._css()}
html,body{{margin:0;width:1080px;height:1920px;background:#05070d;overflow:hidden}}
.bg{{position:absolute;inset:0;background:url(data:image/jpeg;base64,{R.get_hero_b64()}) center 20%/cover;opacity:.6}}
.sh{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,7,13,.2),rgba(5,7,13,.92) 70%)}}
.k{{position:absolute;top:120px;left:68px;background:{GOLD};color:#111;font-weight:900;font-size:44px;padding:16px 36px;border-radius:16px;letter-spacing:2px}}
.h{{position:absolute;left:68px;right:68px;top:560px;font-weight:900;font-style:italic;line-height:1.02;text-shadow:0 8px 0 rgba(0,0,0,.6)}}
.l{{margin-bottom:14px;white-space:nowrap}}
.s{{position:absolute;left:68px;right:68px;top:1260px;font-size:58px;font-weight:800;color:{GOLD};line-height:1.25}}
.f{{position:absolute;bottom:90px;left:68px;font-size:46px;font-weight:800;color:#cfd6e2}}
</style><div class="bg"></div><div class="sh"></div><div class="k">{h['kicker']}</div>
<div class="h">{''.join(rows)}</div><div class="s">{h['sub']} &#9660;</div><div class="f">@tradestationn</div>"""


def render_png(h, path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": 1080, "height": 1920})
            pg.set_content(_html(h))
            try:
                pg.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass
            pg.screenshot(path=path)
        finally:
            b.close()
    return path


def prepend(video, png, out, secs=HOOK_SECS):
    """hook still (+ whoosh) followed by the reel; the reel itself and its audio stay unchanged."""
    import narrated_reel as N
    wav = os.path.join(os.path.dirname(os.path.abspath(out)), "_hook_whoosh.wav")
    N._whoosh(wav, 0.7)
    fc = (f"[0:v]scale=1080:1920,setsar=1,format=yuv420p,fade=t=in:st=0:d=0.2,fps=30[v0];"
          f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,apad=pad_dur={secs},atrim=0:{secs}[a0];"
          f"[2:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[v1];"
          f"[2:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
          f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(secs), "-framerate", "30", "-i", png,
                    "-i", wav, "-i", video, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    return out


def add_hook(slot, data, content, result):
    """Put the hook in front of the finished reel and use it as the cover. Any problem -> the reel is posted unchanged."""
    if result.get("has_hook") or os.environ.get("HOOKS", "1") == "0" or result.get("type") != "video" or slot not in ("morning", "closing", "reel"):
        return result
    h = make_hook(slot, data, content)
    if not h:
        return result
    try:
        d = os.path.dirname(os.path.abspath(result["path"]))
        png = os.path.join(d, f"{slot}_hook.png")
        render_png(h, png)
        out = os.path.join(d, f"{slot}_hooked.mp4")
        prepend(result["path"], png, out)
        res = dict(result, path=out, thumb=png)
        line = " ".join(t for t, _ in h["lines"]).title() + " - " + h["sub"] + " ⬇️"
        content["caption"] = line + "\n\n" + content["caption"] if slot != "reel" else content["caption"]
        print(f"Hook added: {' '.join(t for t, _ in h['lines'])}")
        return res
    except Exception as e:
        print(f"Hook failed ({type(e).__name__}: {e}) - posting the reel without it")
        return result
