# -*- coding: utf-8 -*-
"""Quiz (12 PM), Closing (4 PM) and Learn/Company (8 PM) reels in the same light animated one-idea-per-scene style as the morning reel.
Voice: free Edge Hindi voice by default (Gemini only for the morning reel unless GEMINI_SLOTS lists more, e.g. GEMINI_SLOTS=morning,closing)."""
import os, re, sys, json, shutil, subprocess
import explain_morning as M
from explain_morning import n, say, ok, nice, hs, FPS, HERE

def _engine(slot, engine):
    if engine in ("silent", "edge", "kokoro"): return engine
    allowed = [x.strip() for x in os.environ.get("GEMINI_SLOTS", "morning,quiz,closing,reel,quote,weekend,skit").split(",")]
    return "auto" if slot in allowed else "edge"

def _date(d):
    dd = d.get("date")
    return (dd.get("short_date") or dd.get("day_str")) if isinstance(dd, dict) else str(dd or "")

def _beats(path, text, n, keys=None):
    """Start time (seconds from the voice start) for each of n on-screen items.
    Item i starts at the spoken phrase that contains its keyword (keys[i]); without a keyword it follows the clause order.
    Clause starts are estimated from text length and snapped to the nearest real pause in the audio."""
    import array
    keys = [M.hinglish(k) if isinstance(k, str) else k for k in keys] if keys else keys
    spans, pos = [], 0
    for mt in re.finditer(r"[^।,?!;:\.]+[।,?!;:\.]?", text):
        if mt.group(0).strip(): spans.append((mt.start(), mt.end()))
    m = len(spans)
    if n <= 0 or m == 0: return []
    try:
        raw = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
        a = array.array("h"); a.frombytes(raw[: len(raw) // 2 * 2]); win = 320
        env = [max(abs(x) for x in a[i:i + win]) for i in range(0, len(a) - win, win)]
        pk = max(env) if env else 0
    except Exception:
        env, pk = [], 0
    clause_of = []
    for i in range(n):
        k = None
        if keys and i < len(keys) and keys[i]:
            j = text.find(keys[i])
            if j >= 0: k = next((c for c, (s0, e0) in enumerate(spans) if s0 <= j < e0 or j < s0), m - 1)
        if k is None: k = min(m - 1, int(i * m / n))
        if clause_of and k < clause_of[-1]: k = clause_of[-1]
        clause_of.append(k)
    if pk < 400:      # silent preview / no audio: spread evenly
        return [round(0.25 + i * 0.7, 2) for i in range(n)]
    thr = pk * 0.03; first = next((i for i, v in enumerate(env) if v > thr), 0) * 0.02; last = (len(env) - next((i for i, v in enumerate(reversed(env)) if v > thr), 0)) * 0.02
    ends, i = [], 0
    while i < len(env):
        if env[i] < thr:
            j = i
            while j < len(env) and env[j] < thr: j += 1
            if (j - i) * 0.02 >= 0.14 and first < j * 0.02 < last: ends.append(j * 0.02)
            i = j
        else: i += 1
    tot = spans[-1][1]; starts = []
    for k in range(m):
        e = first + (last - first) * spans[k][0] / tot
        if k == 0: starts.append(first); continue
        near = [x for x in ends if abs(x - e) <= 0.6]
        starts.append(min(near, key=lambda x: abs(x - e)) if near else e)
    return [round(0.25 + max(0.0, starts[k] - 0.12), 2) for k in clause_of]

def _render(slot, S, D, out, engine, name):
    import narrated_reel as N
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/f")
    eng = _engine(slot, engine)
    if eng == "silent":
        res = []
        for i, row in enumerate(S):
            p, dur, _w, _n = N.synth(row[1], i, out, "silent"); res.append((p, dur))
        nm_ = "silent"
    else:
        res, nm_ = M.synth_all(S, out, eng)
    files, starts, sc, t = [], [], [], 0.0
    for row, (p, dur) in zip(S, res):
        sid, text, hi = row[0], row[1], row[2]; cap = row[3] if len(row) > 3 else None; extra = row[4] if len(row) > 4 else {}
        sd = max(dur + 0.9, 3.6); files.append(p); starts.append(t)
        viz = (extra or {}).get("viz") or {}
        ni = len(viz.get("items") or viz.get("lines") or viz.get("rows") or []) if isinstance(viz, dict) else 0
        keys = [(q[3] if isinstance(q, (list, tuple)) and len(q) > 3 and isinstance(q[3], str) else None) for q in (viz.get('items') or viz.get('rows') or [])] if isinstance(viz, dict) else []
        try: beats = _beats(p, M.hindi_numbers(text), ni, keys) if ni else []
        except Exception as e: print("beats skipped:", e); beats = []
        sc.append(dict(id=sid, s=round(t, 3), e=round(t + sd, 3), text=text, hi=hi, cap=cap, x=extra, beats=beats)); t += sd
    print(slot, "voice:", nm_, "| scenes:", [round(s["e"] - s["s"], 1) for s in sc], "| total", round(t, 1))
    D["theme"] = os.environ.get(f"THEME_{slot.upper()}", "").strip() or {"closing": "light", "quiz": "dark", "reel": "dark"}.get(slot, "dark")
    chai_src = os.path.join(HERE, "assets", "chaitapri.jpg")
    if slot == "closing" and os.path.exists(chai_src):
        shutil.copy2(chai_src, os.path.join(out, "chaitapri.jpg"))
        D["bg_img"] = "chaitapri.jpg"
        D["theme"] = "dark"
    D["sc"] = sc; D["dur"] = t
    try:
        import footage
        arts = [(D.get("edu") or {}).get("art")] + [q[0] for r_ in sc for q in ((r_.get("x") or {}).get("viz") or {}).get("items", []) if (r_.get("x") or {}).get("viz", {}).get("type") == "illo"]
        D["clips"] = footage.prepare([a for a in arts if a], out)
    except Exception as e:
        print("footage skipped:", e); D["clips"] = {}
    html = open(os.path.join(HERE, "template_xplain.html"), encoding="utf-8").read().replace("__DATA__", json.dumps(D))
    open(out + "/p.html", "w", encoding="utf-8").write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + out + "/p.html"); pg.wait_for_timeout(800); pg.wait_for_function("CLIPS_READY === true", timeout=60000); pg.wait_for_timeout(300)
        for i in range(int(t * FPS)):
            pg.evaluate(f"renderAt({i/FPS})"); pg.screenshot(path=f"{out}/f/{i:05d}.jpg", type="jpeg", quality=90)
        b.close()
    mix = N.mix_audio(files, starts, t, out)
    mp4 = f"{out}/{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", out + "/f/%05d.jpg", "-i", mix, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4], check=True)
    for s in sc: shutil.copy(f"{out}/f/{min(int((s['s']+min(3.0,(s['e']-s['s'])*.7))*FPS), int(t*FPS)-1):05d}.jpg", f"{out}/s_{s['id']}.jpg")
    print("DONE", mp4)
    return {"type": "video", "path": mp4, "thumb": f"{out}/s_{S[0][0]}.jpg", "has_hook": True}

def _base(d):
    return dict(date=_date(d), nifty=d["nifty"], banknifty=d["banknifty"], sensex=d["sensex"], series=d.get("index_series") or {}, fii=(d.get("fii_dii") or {}).get("fii", "0"), dii=(d.get("fii_dii") or {}).get("dii", "0"),
                gift={}, top=d.get("top_performers") or [], weak=d.get("weak_sectors") or [], lv=d.get("nifty_levels") or {}, glob=[], watch=[], candles=M.get_candles(d))

# ------------------------------------------------------------------ 4 PM closing
def closing_scenes(d):
    nf = d["nifty"]; up = n(nf["pct"]) >= 0; pc = abs(n(nf["pct"])); S = []
    bv = lambda keys: {"viz": {"type": "beat", "items": [["", "", "", k] for k in keys]}}
    S.append(("hook", "साठ सेकंड में आज का पूरा मार्केट रैप: निफ्टी, सेक्टर, टॉप मूवर्स, एफ़आईआई और कल के लेवल।", ["nifty", "sector", "movers", "fii", "levels"],
              "Aaj ka market wrap, 60 seconds mein: Nifty, sectors, top movers, FII aur kal ke levels.", bv(["निफ्टी", "सेक्टर", "टॉप मूवर्स", "एफ़आईआई", "लेवल"])))
    S.append(("idx", f"निफ्टी {say(nf['price'])} पर बंद हुआ। बैंक निफ्टी {say(d['banknifty']['price'])} पर, और सेंसेक्स {say(d['sensex']['price'])} पर।", ["nifty", "sensex"],
              f"Nifty {say(nf['price'])} par band hua. Bank Nifty {say(d['banknifty']['price'])} par, aur Sensex {say(d['sensex']['price'])} par.", bv(["निफ्टी", "बैंक निफ्टी", "सेंसेक्स"])))
    tp, wk = (d.get("top_performers") or [])[:2], (d.get("weak_sectors") or [])[:2]
    if tp or wk:
        v, c = [], []
        if tp: v.append(" और ".join(hs(x["name"]) for x in tp) + " सबसे आगे रहे"); c.append(" aur ".join(nice(x["name"]) for x in tp) + " sabse aage rahe")
        if wk: v.append(" और ".join(hs(x["name"]) for x in wk) + " सबसे कमज़ोर रहे"); c.append(" aur ".join(nice(x["name"]) for x in wk) + " sabse kamzor rahe")
        S.append(("sm", "सेक्टर में " + ", जबकि ".join(v) + "।", ["aage", "kamzor"], "Sectors mein " + ", jabki ".join(c) + ".", bv([k_ for k_ in ([hs(tp[0]["name"])] if tp else []) + ([hs(wk[0]["name"])] if wk else [])])))
    g, l = (d.get("top_gainers") or [])[:2], (d.get("top_losers") or [])[:2]
    if g and l:
        S.append(("mov", "निफ्टी पचास में सबसे ज़्यादा बढ़त " + " और ".join(x["name"].title() for x in g) + " में रही, और सबसे ज़्यादा गिरावट " + " और ".join(x["name"].title() for x in l) + " में।", ["gainers", "losers"],
                  "Nifty 50 mein sabse zyada badhat " + " aur ".join(x["name"].title() for x in g) + " mein rahi, aur sabse zyada giravat " + " aur ".join(x["name"].title() for x in l) + " mein.", bv([g[0]["name"].title(), l[0]["name"].title()])))
    b = d.get("breadth") or {}; f = d.get("fii_dii") or {}
    if b.get("adv") is not None and b.get("dec") is not None:
        bk_ = ["आज"]
        t_ = f"आज {b['adv']} शेयर बढ़े और {b['dec']} गिरे।"; c_ = f"Aaj {b['adv']} shares badhe aur {b['dec']} gire."
        if ok(f.get("fii")) and ok(f.get("dii")):
            fb, db = n(f["fii"]) >= 0, n(f["dii"]) >= 0; bk_ += ["एफ़आईआई", "डीआईआई"]
            t_ += f" एफ़आईआई ने {abs(round(n(f['fii'])))} करोड़ की {'खरीदारी' if fb else 'बिकवाली'} की, और डीआईआई ने {abs(round(n(f['dii'])))} करोड़ की {'खरीदारी' if db else 'बिकवाली'}।"
            c_ += f" FII ne {abs(round(n(f['fii'])))} crore ki {'kharidari' if fb else 'bikwali'} ki, aur DII ne {abs(round(n(f['dii'])))} crore ki {'kharidari' if db else 'bikwali'}."
        S.append(("brd", t_, ["badhe", "gire"], c_, bv(bk_)))
    L = d.get("nifty_levels") or {}
    if L:
        S.append(("lvl", f"कल के लिए निफ्टी का सपोर्ट {say(L['s1'])} और {say(L['s2'])} के पास है। रेज़िस्टेंस {say(L['r1'])} और {say(L['r2'])} के पास। ये सिर्फ़ देखने के लेवल हैं, सलाह नहीं।", ["support", "resistance"],
                  f"Kal ke liye Nifty ka support {say(L['s1'])} aur {say(L['s2'])} ke paas hai. Resistance {say(L['r1'])} aur {say(L['r2'])} ke paas. Ye sirf dekhne ke levels hain, salah nahin.", bv(["सपोर्ट", "रेज़िस्टेंस"])))
    S.append(("cta", "इसे शेयर कीजिए, और कल सुबह आठ बजे के मार्केट आउटलुक के लिए फॉलो कीजिए।", ["share", "follow"], "Ise share kijiye, aur kal subah 8 AM ke market outlook ke liye follow kijiye."))
    return S

def render_closing(d, out=None, engine="auto"):
    out = out or os.path.join(HERE, "out_xclosing"); S = closing_scenes(d); D = _base(d)
    D.update(h60={"title": "MARKET WRAP IN", "chips": [["📈", "Nifty"], ["🏭", "Sectors"], ["🚀", "Top Movers"], ["🌍", "FII / DII"], ["🎯", "Key Levels"]]}, label="MARKET WRAP", idxTitle="TODAY'S CLOSE", hookQ=["So, how did", "today treat you?"], lvlTitle="LEVELS FOR TOMORROW", lvlSub="Where price may react next session", fiiSub="Institutional money, today",
             gain=[dict(name=nice(x["name"]), pct=str(x["pct"])) for x in (d.get("top_gainers") or [])], lose=[dict(name=nice(x["name"]), pct=str(x["pct"])) for x in (d.get("top_losers") or [])],
             breadth=d.get("breadth") or {}, vix=d.get("vix") or {}, cta=dict(a="SHARE THIS", b="WITH A TRADING FRIEND", note="Next: morning outlook at 8 AM"))
    for k in ("top", "weak"): D[k] = [dict(name=nice(x["name"]), pct=str(x["pct"])) for x in D[k]]
    return _render("closing", S, D, out, engine, "closing_explained")

# ------------------------------------------------------------------ 12 PM quiz
def quiz_scenes(q):
    opts = [re.sub(r"^\s*[A-Da-d][\.\)]\s*", "", o) for o in q["options"]]; ans = "ABCD".index(q["answer"].strip().upper()[0])
    cap_o = " ".join(f"{'ABCD'[i]}. {o}." for i, o in enumerate(opts))
    bv = lambda keys: {"viz": {"type": "beat", "items": [["", "", "", k] for k in keys]}}
    from quiz_explain import explain_for
    ex = explain_for(q["question"])
    L = 'ए बी सी डी'.split()[ans]
    S = [("qt", "ट्रेडिंग क्विज़ का समय! देखते हैं आपको कितना आता है।", [], "Trading quiz time!"),
         ("qq", q["question"], [], q["question"]),
         ("qo", cap_o, [], cap_o, bv([f"{'ABCD'[i]}. {o}" for i, o in enumerate(opts)])),
         ("qk", "अब सोचिए। तीन। दो। एक।", [], "Think", bv(["तीन।", "दो।", "एक।"])),
         ("qa", (f"सही जवाब है {L}। {opts[ans]}।" if ex else f"सही जवाब है {L}। {opts[ans]}। {q.get('explanation', '')}"), [], "", bv([opts[ans]]))]
    if ex:
        for title, voice, viz in ex:
            S.append(("les", voice, [], "", {"title": title, "viz": viz}))
    S.append(("cta", "आपने क्या जवाब दिया? कमेंट में बताइए, और रोज़ के क्विज़ के लिए फॉलो कीजिए।", ["comment", "follow"], "Comment your answer and follow for the daily quiz."))
    return S, dict(question=q["question"], options=opts, ans=ans)

def render_quiz(d, q, out=None, engine="auto"):
    out = out or os.path.join(HERE, "out_xquiz"); S, Q = quiz_scenes(q); D = _base(d)
    D.update(label="TRADING QUIZ", q=Q, nocap=True, cta=dict(a="COMMENT", b="YOUR ANSWER: A, B, C or D?", note="New quiz every day at 12 PM"))
    return _render("quiz", S, D, out, engine, "quiz_explained")

# ------------------------------------------------------------------ 8 PM company / lesson
FIX = {"SUPPORT IS A ZONE, NOT A LINE": [None, {"type": "cards", "items": [["📉", "Price falls", "Buyers step in"]]}, {"type": "cards", "items": [["1️⃣", "First touch"], ["2️⃣", "Second touch"], ["3️⃣", "Third touch"]]},
                                          {"type": "checklist", "items": ["Zone touched again", "Confirmation candle", "Stop below the zone"]}, None]}

def render_lesson(d, title, out=None, engine="auto"):
    from edu_scripts import SCRIPTS_EN
    from hindi_scripts import H
    sc = SCRIPTS_EN[title]; hs_ = H[title]; viz = FIX.get(title, sc["viz"]); co = "EXPLAINED" in title; out = out or os.path.join(HERE, "out_xlesson")
    S = []
    for i, (v, c) in enumerate(hs_):
        if i == 0: sid, ex = "lt", {}
        elif i == len(hs_) - 1: sid, ex = "cta", {}
        else: sid, ex = "les", {"title": title, "viz": viz[i]}
        S.append((sid, v, [], c, ex))
    D = _base(d)
    D.update(label="COMPANY EXPLAINED" if co else "LEARN TRADING", edu=dict(title=title, subtitle=sc.get("subtitle", ""), title_words=sc.get("title_words", [])),
             cta=dict(a="COMMENT BELOW", b="NEXT COMPANY?", note="New company every weekday at 8 PM") if co else dict(a="FOLLOW FOR", b="DAILY LESSONS", note="New lesson every evening at 8 PM"))
    r = _render("reel", S, D, out, engine, "lesson_explained"); r["caption"] = sc.get("caption")
    return r

def render_series(d, sc, out=None, engine="auto"):
    """NIFTY 50 series reel: sc comes from series_nifty50.today_script()."""
    out = out or os.path.join(HERE, "out_xseries"); rows = sc["scenes"]; S = []
    for i, (v, c, viz) in enumerate(rows):
        sid = "lt" if i == 0 else ("cta" if i == len(rows) - 1 else "les")
        S.append((sid, v, [], M.hinglish_latin(c), {"title": sc["topic"], "viz": viz} if sid == "les" else {}))
    D = _base(d)
    D.update(label=sc["label"], edu=dict(title=sc["topic"], subtitle=sc["subtitle"], title_words=sc["title_words"], art=sc.get("art")), cta=sc["cta"])
    r = _render("reel", S, D, out, engine, "series_explained"); r["caption"] = sc["caption"]
    try:   # cover image from the title scene (no hook card on the 8 PM reel)
        th = f"{out}/cover.jpg"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", r["path"], "-frames:v", "1", th], check=True); r["thumb"] = th
    except Exception as e2: print("cover skipped:", e2)
    return r

def render_quote(d, sc, out=None, engine="auto"):
    """9 PM trading-quote reel: starts directly with the quote (no hook screen), no subtitles. sc comes from quotes_daily.today_script()."""
    out = out or os.path.join(HERE, "out_xquote"); rows = sc["scenes"]; S = []
    for i, (v, c, viz) in enumerate(rows):
        sid = "cta" if i == len(rows) - 1 else "les"
        S.append((sid, v, [], c, {"title": sc["topic"], "viz": viz} if sid == "les" else {}))
    D = _base(d)
    D.update(label=sc["label"], nocap=True, edu=dict(title=sc["topic"], subtitle=sc["subtitle"], title_words=sc["title_words"], art=sc.get("art")), cta=sc["cta"])
    r = _render("quote", S, D, out, engine, "quote_reel"); r["caption"] = sc["caption"]
    try:   # cover image = the quote card
        th = f"{out}/cover.jpg"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "3.5", "-i", r["path"], "-frames:v", "1", th], check=True); r["thumb"] = th
    except Exception as e: print("cover skipped:", e)
    return r

# ------------------------------------------------------------------ weekend / holiday: Week in Review (Sat) and Week Ahead (Sun, holidays)
_DAYS = [("सोमवार", "Mon"), ("मंगलवार", "Tue"), ("बुधवार", "Wed"), ("गुरुवार", "Thu"), ("शुक्रवार", "Fri")]

def _weekly_nifty():
    """Last finished trading week of Nifty 50 from daily bars (None if the data source does not answer)."""
    try:
        import yfinance as yf, datetime as _dt
        h = yf.Ticker("^NSEI").history(period="1mo", interval="1d").dropna(subset=["Close"])
        dates = [i.date() for i in h.index]
        if len(h) < 6 or (_dt.date.today() - dates[-1]).days > 8: return None
        wk = dates[-1].isocalendar()[:2]; ix = [i for i, d_ in enumerate(dates) if d_.isocalendar()[:2] == wk]
        if not ix or ix[0] == 0: return None
        w = h.iloc[ix[0]:]; prev = float(h["Close"].iloc[ix[0] - 1]); close = float(w["Close"].iloc[-1])
        days, p = [], prev
        for i, (d_, c) in zip(range(len(w)), zip([dates[j] for j in ix], w["Close"])):
            days.append((d_.weekday(), (float(c) / p - 1) * 100)); p = float(c)
        return dict(close=close, high=float(w["High"].max()), low=float(w["Low"].min()), pct=(close / prev - 1) * 100, days=days)
    except Exception as e:
        print("weekly data unavailable:", type(e).__name__, e); return None

def weekend_scenes(kind, wk):
    r50 = lambda v: int(round(v / 50.0) * 50)
    S = []; ahead = kind != "sat"
    if kind == "sat":
        S.append(("lt", "हफ़्ता खत्म हुआ। ये रहा पूरे हफ़्ते का हिसाब: निफ्टी की चाल, सबसे अच्छा और सबसे कमज़ोर दिन, और अगले हफ़्ते की तैयारी।", [], "The week is over: Nifty's move, best and weakest day, next week's prep."))
    elif kind == "hol":
        S.append(("lt", "आज market बंद है। इस वक़्त का सही इस्तेमाल: पिछले हफ़्ते की तस्वीर, reference levels, और अपना plan।", [], "Market is closed today: last week's picture, reference levels and your plan."))
    else:
        S.append(("lt", "नया हफ़्ता शुरू होने वाला है। ये रहे इस हफ़्ते के तीन काम: पिछले हफ़्ते की तस्वीर, reference levels, और अपना plan।", [], "A new week is about to begin: last week's picture, reference levels and your plan."))
    if wk:
        pc = wk["pct"]; pr = M.pct_round(pc); up = pc >= 0
        mv = "लगभग सपाट रहा" if pr is None else f"करीब {pr[0]} percent {'ऊपर' if up else 'नीचे'} रहा"
        S.append(("les", f"निफ्टी हफ़्ते के आख़िर में करीब {r50(wk['close']):,} पर बंद हुआ, और पूरे हफ़्ते में {mv}। हफ़्ते की range करीब {r50(wk['low']):,} से {r50(wk['high']):,} रही।", [], "",
                  {"title": "LAST WEEK" if ahead else "THE WEEK IN NUMBERS", "viz": {"type": "cards", "items": [
                      ["📊", f"Nifty closed ~{r50(wk['close']):,}", "End of the week", "बंद"],
                      ["📈" if up else "📉", f"Week: {pc:+.1f}%", "vs the week before", "percent" if pr else "सपाट"],
                      ["↕️", f"Range {r50(wk['low']):,}–{r50(wk['high']):,}", "Week low to high", "range"]]}}))
        if kind == "sat" and wk["days"]:
            bd = max(wk["days"], key=lambda x: x[1]); wd = min(wk["days"], key=lambda x: x[1])
            S.append(("les", f"सबसे अच्छा दिन {_DAYS[bd[0]][0]} रहा, और सबसे कमज़ोर दिन {_DAYS[wd[0]][0]}।", [], "",
                      {"title": "BEST AND WEAKEST DAY", "viz": {"type": "cards", "items": [
                          ["🚀", f"Best day: {_DAYS[bd[0]][1]} {bd[1]:+.1f}%", "Nifty daily move", "अच्छा"],
                          ["🐢", f"Weakest day: {_DAYS[wd[0]][1]} {wd[1]:+.1f}%", "Nifty daily move", "कमज़ोर"]]}}))
        pp = (wk["high"] + wk["low"] + wk["close"]) / 3; s1 = 2 * pp - wk["high"]; r1 = 2 * pp - wk["low"]
        S.append(("les", f"इस हफ़्ते के reference levels: support करीब {r50(s1):,}, pivot करीब {r50(pp):,}, और resistance करीब {r50(r1):,}। ये भविष्यवाणी नहीं हैं, पिछले हफ़्ते की high, low और close से निकले reference levels हैं।", [], "",
                  {"title": "REFERENCE LEVELS", "viz": {"type": "cards", "items": [
                      ["🟢", f"Support ~{r50(s1):,}", "From last week's data", "support"],
                      ["⚪", f"Pivot ~{r50(pp):,}", "Middle reference", "pivot"],
                      ["🔴", f"Resistance ~{r50(r1):,}", "Not a prediction", "resistance"]]}}))
    S.append(("les", "इस हफ़्ते की checklist: पहला, events देखिए, जैसे RBI, global data और company results। दूसरा, हर trade में risk तय कीजिए। तीसरा, plan लिखकर रखिए।", [], "",
              {"title": "THIS WEEK'S CHECKLIST", "viz": {"type": "cards", "items": [
                  ["📅", "Check the calendar", "RBI, global data, results", "events"],
                  ["🛑", "Fix risk per trade", "Stop-loss before entry", "risk"],
                  ["📝", "Write your plan", "Before the market opens", "plan"]]}}))
    S.append(("les", "वीकेंड के तीन काम: पिछले हफ़्ते के trades का journal देखिए, levels चार्ट पर मार्क कीजिए, और daily loss की सीमा तय कीजिए।", [], "",
              {"title": "BEFORE THE NEXT SESSION", "viz": {"type": "timeline", "items": [
                  ["1", "Review last week's journal", "", "journal"], ["2", "Mark levels on the chart", "", "levels"], ["3", "Set a daily loss limit", "", "सीमा"]]}}))
    S.append(("cta", "ऐसी ही तैयारी के लिए फॉलो कीजिए। अगला morning reel अगले trading दिन सुबह आठ बजे मिलेगा।", ["follow"], "Follow for the next morning reel at 8 AM."))
    return S

def render_weekend(d, kind, out=None, engine="auto"):
    """Closed-day morning reel: kind = 'sat' (Week in Review), 'sun' (Week Ahead) or 'hol' (market holiday)."""
    out = out or os.path.join(HERE, "out_xweekend"); wk = _weekly_nifty(); S = weekend_scenes(kind, wk); D = _base(d)
    os.environ.setdefault("THEME_WEEKEND", "light")
    tw = {"sat": [("WEEK IN", 0), ("REVIEW", 1)], "hol": [("MARKET", 0), ("HOLIDAY", 1)]}.get(kind, [("WEEK", 0), ("AHEAD", 1)])
    sub = {"sat": "Nifty's week in numbers", "hol": "Use the day to prepare"}.get(kind, "Levels, events and your plan")
    D.update(label={"sat": "WEEK IN REVIEW", "hol": "MARKET HOLIDAY"}.get(kind, "WEEK AHEAD"), edu=dict(title=" ".join(w for w, _ in tw), subtitle=sub, title_words=tw, art="chart"),
             cta=dict(a="FOLLOW FOR", b="THE NEXT MARKET DAY", note="Morning reel at 8 AM on trading days"))
    r = _render("weekend", S, D, out, engine, "weekend_explained")
    head = {"sat": "Week in Review", "hol": "Market holiday", "sun": "Week Ahead"}[kind]
    r["caption"] = f"{head} 📅\n\n" + ("Last week's picture, reference levels (not predictions) and a checklist for the week.\n\n" if wk else "A checklist for the week: calendar, risk per trade and a written plan.\n\n") + \
        "📌 Save this checklist.\n💬 What is your plan for the week?\n\nEducational only · Not investment advice.\n\n#stockmarketindia #nifty50 #weeklyplan #tradingplan #tradestationn"
    return r

if __name__ == "__main__":
    a = sys.argv; eng = a[a.index("--engine") + 1] if "--engine" in a else "auto"; what = a[1]
    import data_fetcher as DF
    d = DF._demo_data() if "--demo" in a else DF.fetch_live_market_data(slot=what)
    if what == "closing": render_closing(d, engine=eng)
    elif what == "quiz":
        from content_engine import TRADING_QUIZZES; render_quiz(d, TRADING_QUIZZES[0], engine=eng)
    else: render_lesson(d, a[a.index("--title")+1], out=(a[a.index("--out")+1] if "--out" in a else None), engine=eng)
