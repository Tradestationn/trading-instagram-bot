"""Morning reel, 'explained one point at a time' style: light theme, animated cards, spoken line + highlighted caption per scene.
    python explain_morning.py [--demo] [--engine silent|kokoro|auto]
Uses the same data as the existing morning post. Anything missing is skipped (never invented)."""
import os, re, sys, json, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
def n(s): return float(re.sub(r"[^0-9.\-]", "", str(s)) or 0)
def say(s):  # '25,044.65' -> '25045' for the voice
    return f"{int(n(s) + 0.5):d}"
def ok(v): return bool(v) and str(v).strip() not in ("", "—", "-")

def rnd(s):
    """Round figure for the voice: 3 significant digits ('1,30,420' -> 130000)."""
    v = int(n(s) + 0.5); dg = len(str(abs(v)))
    if dg > 3: p = 10 ** (dg - 3); v = int(round(v / p) * p)
    return str(v)

def pct_round(pc):
    """0.82 -> (0.5 steps) 1.0. Returns (hindi words, hinglish words, english words) or None when basically flat."""
    r = round(abs(pc) * 2) / 2
    if r < 0.5: return None
    if r >= 3: r = float(round(r))
    hi = {0.5: "आधा", 1.0: "एक", 1.5: "डेढ़", 2.0: "दो", 2.5: "ढाई"}.get(r, str(int(r)))
    hg = {0.5: "aadha", 1.0: "ek", 1.5: "dedh", 2.0: "do", 2.5: "dhai"}.get(r, str(int(r)))
    en = {0.5: "half", 1.5: "one and a half", 2.5: "two and a half"}.get(r, str(int(r)) if r == int(r) else str(r))
    return hi, hg, en

def real_gift(d):
    """Real Gift Nifty only. The 'Opening Mood' stand-in (US futures, e.g. 7105) must never be called Gift Nifty."""
    g = d.get("gift_nifty") or {}
    if not ok(g.get("price")) or g.get("mood") is not None or g.get("title") or g.get("sub"):
        return {}
    try:
        gp, nc = n(g["price"]), n((d.get("nifty") or {}).get("price"))
        if nc and abs(gp - nc) / nc > 0.05:      # not within 5% of Nifty -> wrong instrument
            return {}
    except Exception:
        return {}
    return g

def nice(nm_):
    return {"PSU BANK": "PSU Bank", "IT": "IT", "FMCG": "FMCG"}.get(nm_.upper(), nm_.title())
def spoken(nm_):
    return nice(nm_).replace("PSU", "P S U").replace("FMCG", "F M C G").replace("IT", "I T") if nice(nm_) in ("PSU Bank", "IT", "FMCG") else nice(nm_)
def usdinr():
    try:
        import yfinance as yf
        h = yf.Ticker("INR=X").history(period="5d")["Close"].dropna()
        return float(h.iloc[-1]) if len(h) else None
    except Exception as e:
        print("USDINR not available:", e); return None
def glob_rows(d):
    """US market + crude + gold + silver in INR. A row is skipped when its data (or the USD/INR rate) is missing."""
    rows = []
    for c in (d.get("global_cues") or []):
        if "US" in c["name"]:
            rows.append(dict(icon="🇺🇸", name="US Markets", val=c["val"], sub="Overnight close", chip=c["val"], cls=c["cls"], k="us")); break
    fx = d.get("usdinr") or (usdinr() if d.get("is_live") else 90.0)
    if d.get("is_live") and not d.get("commodities"):
        try:
            import yfinance as yf
            from data_fetcher import _commodities
            d["commodities"] = _commodities(yf)
        except Exception as e: print("Commodities not available:", e)
    if not d.get("bitcoin"):
        if d.get("is_live"):
            try:
                import yfinance as yf
                h = yf.Ticker("BTC-USD").history(period="5d")["Close"].dropna()
                if len(h) >= 2: d["bitcoin"] = {"price": float(h.iloc[-1]), "pct": float((h.iloc[-1] / h.iloc[-2] - 1) * 100)}
            except Exception as e: print("Bitcoin not available:", e)
        else: d["bitcoin"] = {"price": 98450.0, "pct": 1.35}
    for c in (d.get("commodities") or []):
        nm_ = c["name"].upper(); pct = c.get("pct", 0) or 0; usd = n(c["price"])
        if fx is None or not usd: continue
        if "GOLD" in nm_: rows.append(dict(icon="🥇", name="Gold", val=f"₹{usd*fx/31.1035*10:,.0f}", sub="per 10 g · world price in INR (before duty and GST)", chip=f"{pct:+.2f}%", cls="up" if pct >= 0 else "dn", k="gold"))
        elif "SILVER" in nm_: rows.append(dict(icon="🥈", name="Silver", val=f"₹{usd*fx/31.1035*1000:,.0f}", sub="per kg · world price in INR (before duty and GST)", chip=f"{pct:+.2f}%", cls="up" if pct >= 0 else "dn", k="silver"))
        elif "CRUDE" in nm_: rows.append(dict(icon="🛢️", name="Crude Oil", val=f"₹{usd*fx:,.0f}", sub="per barrel · world price in INR", chip=f"{pct:+.2f}%", cls="up" if pct >= 0 else "dn", k="crude"))
    b = d.get("bitcoin")
    if b and fx and b.get("price"):
        lk = b["price"] * fx / 1e5; pct = b.get("pct", 0) or 0
        rows.append(dict(icon="₿", name="Bitcoin", val=f"${b['price']:,.0f}", sub=f"about ₹{lk:.0f} lakh · last 24 hours", chip=f"{pct:+.2f}%", cls="up" if pct >= 0 else "dn", k="btc", lakh=int(round(lk))))
    order = {"us": 0, "crude": 1, "gold": 2, "silver": 3, "btc": 4}
    return sorted(rows, key=lambda r: order[r["k"]])
def glob_voice(G):
    bits = []
    for r in G:
        if r["k"] == "us": bits.append(f"US markets {'rose' if r['cls']=='up' else 'fell'} overnight")
        elif r["k"] == "crude": bits.append(f"crude oil is about {rnd(r['val'])} rupees a barrel")
        elif r["k"] == "gold": bits.append(f"gold is about {rnd(r['val'])} rupees per ten grams")
        elif r["k"] == "silver": bits.append(f"silver is about {rnd(r['val'])} rupees per kilo")
        elif r["k"] == "btc": bits.append(f"and bitcoin is about {r['lakh']} lakh rupees")
    return "Overnight: " + ", ".join(bits).replace(", and silver", ", and silver") + "."
def get_candles(d):
    """Daily candles (last 30 sessions) for Nifty, Bank Nifty, Sensex. Live: real OHLC from yfinance. Demo: built from the demo closes (labelled demo)."""
    out = {}
    if d.get("is_live"):
        try:
            import yfinance as yf
            for k, sym in (("nifty", "^NSEI"), ("banknifty", "^NSEBANK"), ("sensex", "^BSESN")):
                h = yf.Ticker(sym).history(period="1mo").dropna().tail(30)
                if len(h) >= 5: out[k] = [[float(r.Open), float(r.High), float(r.Low), float(r.Close)] for r in h.itertuples()]
        except Exception as e:
            print("Candles not available, using line charts:", e)
        return out
    for k, ser in (d.get("index_series") or {}).items():
        C = []
        for i in range(1, len(ser)):
            o, c = ser[i - 1], ser[i]; C.append([o, max(o, c) * 1.0012, min(o, c) * 0.9988, c])
        out[k] = C
    return out

def scenes(d):
    S, nf = [], d["nifty"]; up = n(nf["pct"]) >= 0; pc = abs(n(nf["pct"]))
    S.append(("hook", "The whole market in sixty seconds: Nifty, FII, gold, bitcoin, and today's levels.", ["nifty", "gold", "bitcoin", "levels"], None, ["Nifty", "FII", "gold", "bitcoin", "levels"]))
    S.append(("idx", f"Nifty ended at {say(nf['price'])}. Bank Nifty at {say(d['banknifty']['price'])}, and Sensex at {say(d['sensex']['price'])}.", ["nifty", "sensex"]))
    f = d.get("fii_dii") or {}
    if ok(f.get("fii")) and ok(f.get("dii")):
        S.append(("fii", f"Foreign investors net {'bought' if n(f['fii'])>=0 else 'sold'} {abs(round(n(f['fii'])))} crore rupees, and domestic funds net {'bought' if n(f['dii'])>=0 else 'sold'} {abs(round(n(f['dii'])))} crore.", ["foreign", "domestic"]))
    G = glob_rows(d)
    if G:
        S.append(("glob", glob_voice(G), ["rose", "fell", "crude", "gold", "silver"]))
    ws = d.get("watch_sectors") or []
    if ws:
        upn = [w["name"] for w in ws if w.get("tone") == "up"][:2]; dnn = [w["name"] for w in ws if w.get("tone") != "up"][:2]
        sp = lambda l: " and ".join(spoken(x) for x in l); cp = lambda l: " and ".join(nice(x) for x in l)
        pv, pc_ = [], []
        if upn: pv.append(sp(upn) + " showed strength"); pc_.append(cp(upn) + " showed strength")
        if dnn: pv.append(sp(dnn) + " showed weakness"); pc_.append(cp(dnn) + " showed weakness")
        S.append(("sect", "Sectors to watch today: " + ", while ".join(pv) + ".", ["strength", "weakness"], "Sectors to watch today: " + ", while ".join(pc_) + "."))
    L = d.get("nifty_levels") or {}
    if L:
        S.append(("lvl", f"For Nifty, support sits near {say(L['s1'])} and {say(L['s2'])}. Resistance sits near {say(L['r1'])} and {say(L['r2'])}.", ["support", "resistance"]))
        S.append(("plan", f"If Nifty holds above {say(L['r1'])}, watch {say(L['r2'])} next. If it slips below {say(L['s1'])}, watch {say(L['s2'])}. These are levels to watch, not advice.", ["above", "below"]))
    S.append(("cta", "Share this, and follow for the market wrap at four P M.", ["share", "follow"], "Share this, and follow for the market wrap at 4 PM."))
    return S

# ---------------------------------------------------------------- Hindi version (voice in Devanagari, on-screen captions in Hinglish)
HI_SECT = {"PSU BANK": "पीएसयू बैंक", "PHARMA": "फार्मा", "IT": "आईटी", "METAL": "मेटल", "FMCG": "एफएमसीजी", "AUTO": "ऑटो", "REALTY": "रियल्टी",
           "ENERGY": "एनर्जी", "MEDIA": "मीडिया", "INFRA": "इन्फ्रा", "BANK": "बैंक", "PRIVATE BANK": "प्राइवेट बैंक", "FINANCIAL SERVICES": "फाइनेंशियल सर्विसेज़"}
def hs(name): return HI_SECT.get(name.upper().replace("NIFTY ", "").strip(), name.title())
def scenes_hi(d):
    S, nf = [], d["nifty"]; up = n(nf["pct"]) >= 0; pc = abs(n(nf["pct"]))
    S.append(("hook", "साठ सेकंड में पूरा बाज़ार: निफ्टी, एफ़आईआई, सोना, बिटकॉइन, और आज के लेवल।", ["nifty", "fii", "sona", "bitcoin", "levels"],
              "Market in 60 seconds: Nifty, FII, Sona, Bitcoin, aur aaj ke levels.", ["निफ्टी", "एफ़आईआई", "सोना", "बिटकॉइन", "लेवल"]))
    S.append(("idx", f"निफ्टी {say(nf['price'])} पर बंद हुआ। बैंक निफ्टी {say(d['banknifty']['price'])} पर, और सेंसेक्स {say(d['sensex']['price'])} पर।", ["nifty", "sensex"],
              f"Nifty {say(nf['price'])} par band hua. Bank Nifty {say(d['banknifty']['price'])} par, aur Sensex {say(d['sensex']['price'])} par.", ["निफ्टी", "बैंक निफ्टी", "सेंसेक्स"]))
    f = d.get("fii_dii") or {}
    if ok(f.get("fii")) and ok(f.get("dii")):
        fb, db = n(f["fii"]) >= 0, n(f["dii"]) >= 0
        S.append(("fii", f"एफ़आईआई ने {abs(round(n(f['fii'])))} करोड़ रुपये की {'खरीदारी' if fb else 'बिकवाली'} की, और डीआईआई ने {abs(round(n(f['dii'])))} करोड़ की {'खरीदारी' if db else 'बिकवाली'}।", ["fii", "dii"],
                  f"FII ne {abs(round(n(f['fii'])))} crore ki {'kharidari' if fb else 'bikwali'} ki, aur DII ne {abs(round(n(f['dii'])))} crore ki {'kharidari' if db else 'bikwali'}.", ["एफ़आईआई", "डीआईआई"]))
    G = glob_rows(d)
    if G:
        v, c = [], []
        for r in G:
            if r["k"] == "us": v.append(f"रात भर अमेरिकी बाज़ार {'बढ़े' if r['cls']=='up' else 'गिरे'}"); c.append(f"Raat bhar US market {'badhe' if r['cls']=='up' else 'gire'}")
            elif r["k"] == "crude": v.append(f"कच्चा तेल करीब {rnd(r['val'])} रुपये प्रति बैरल"); c.append(f"crude oil karib {rnd(r['val'])} rupaye prati barrel")
            elif r["k"] == "gold": v.append(f"सोना करीब {rnd(r['val'])} रुपये प्रति दस ग्राम"); c.append(f"sona karib {rnd(r['val'])} rupaye prati 10 gram")
            elif r["k"] == "silver": v.append(f"चाँदी करीब {rnd(r['val'])} रुपये प्रति किलो"); c.append(f"chandi karib {rnd(r['val'])} rupaye prati kilo")
            elif r["k"] == "btc": v.append(f"और बिटकॉइन करीब {r['lakh']} लाख रुपये"); c.append(f"aur Bitcoin karib {r['lakh']} lakh rupaye")
        gk = {"us": "अमेरिकी", "crude": "कच्चा तेल", "gold": "सोना", "silver": "चाँदी", "btc": "बिटकॉइन"}
        S.append(("glob", ", ".join(v) + "।", ["crude", "sona", "chandi", "bitcoin", "badhe", "gire"], ", ".join(c) + ".", [gk[r["k"]] for r in G]))
    ws = d.get("watch_sectors") or []
    if ws:
        upn = [w["name"] for w in ws if w.get("tone") == "up"][:2]; dnn = [w["name"] for w in ws if w.get("tone") != "up"][:2]
        pv, pcp = [], []
        if upn: pv.append(" और ".join(hs(x) for x in upn) + " में मज़बूती दिखी"); pcp.append(" aur ".join(nice(x) for x in upn) + " mein mazbooti dikhi")
        if dnn: pv.append(" और ".join(hs(x) for x in dnn) + " में कमज़ोरी"); pcp.append(" aur ".join(nice(x) for x in dnn) + " mein kamzori")
        S.append(("sect", "आज देखने लायक सेक्टर: " + ", जबकि ".join(pv) + "।", ["mazbooti", "kamzori"], "Aaj dekhne layak sectors: " + ", jabki ".join(pcp) + ".", [hs(x) for x in upn + dnn]))
    L = d.get("nifty_levels") or {}
    if L:
        S.append(("lvl", f"निफ्टी के लिए सपोर्ट {say(L['s1'])} और {say(L['s2'])} के पास है। रेज़िस्टेंस {say(L['r1'])} और {say(L['r2'])} के पास।", ["support", "resistance"],
                  f"Nifty ke liye support {say(L['s1'])} aur {say(L['s2'])} ke paas hai. Resistance {say(L['r1'])} aur {say(L['r2'])} ke paas.", ["सपोर्ट", "रेज़िस्टेंस"]))
        S.append(("plan", f"अगर निफ्टी {say(L['r1'])} के ऊपर टिकता है, तो अगला लेवल {say(L['r2'])} है। अगर {say(L['s1'])} के नीचे फिसलता है, तो {say(L['s2'])} देखिए। ये सिर्फ़ देखने के लेवल हैं, सलाह नहीं।", ["upar", "neeche"],
                  f"Agar Nifty {say(L['r1'])} ke upar tikta hai, toh agla level {say(L['r2'])} hai. Agar {say(L['s1'])} ke neeche phisalta hai, toh {say(L['s2'])} dekhiye. Ye sirf dekhne ke levels hain, salah nahin.", ["ऊपर टिकता", "नीचे फिसलता"]))
    S.append(("cta", "इसे शेयर कीजिए, और शाम चार बजे के मार्केट रैप के लिए फॉलो कीजिए।", ["share", "follow"], "Ise share kijiye, aur 4 PM ke market wrap ke liye follow kijiye."))
    return S

# ---------------------------------------------------------------- Gemini voice (Google AI Studio free tier: about 10 requests a day, 3 a minute)
def tts_gemini(text, idx, outdir):
    """One request per scene -> 24 kHz PCM -> wav. Raises on any problem so the caller can switch the whole reel to the free Edge voice."""
    import base64, wave, time, requests
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise RuntimeError("no GEMINI_API_KEY")
    model = os.environ.get("GEMINI_TTS_MODEL", "").strip() or "gemini-3.8-flash-tts"
    voice = os.environ.get("GEMINI_VOICE", "").strip() or "Alnilam"
    style = os.environ.get("GEMINI_STYLE", "").strip()
    body = {"contents": [{"parts": [{"text": (f"{style}: {text}" if style else text)}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", params={"key": key}, json=body, timeout=120)
    if r.status_code != 200: raise RuntimeError(f"Gemini TTS HTTP {r.status_code}: {r.text[:200]}")
    parts = r.json()["candidates"][0]["content"]["parts"]
    pcm = base64.b64decode(next(p["inlineData"]["data"] for p in parts if "inlineData" in p))
    path = os.path.join(outdir, f"vo_{idx}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return path, len(pcm) / 48000.0

def _gemini_pcm(text):
    import base64, requests
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise RuntimeError("no GEMINI_API_KEY")
    model = os.environ.get("GEMINI_TTS_MODEL", "").strip() or "gemini-3.8-flash-tts"
    voice = os.environ.get("GEMINI_VOICE", "").strip() or "Alnilam"
    style = os.environ.get("GEMINI_STYLE", "").strip()      # empty by default: the model READS any extra words aloud, so nothing is added to the script
    body = {"contents": [{"parts": [{"text": (f"{style}: {text}" if style else text)}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", params={"key": key}, json=body, timeout=180)
    if r.status_code != 200: raise RuntimeError(f"Gemini TTS HTTP {r.status_code}: {r.text[:200]}")
    js = r.json()
    try: parts = js["candidates"][0]["content"]["parts"]
    except Exception: raise RuntimeError(f"Gemini TTS gave no audio: {str(js)[:300]}")
    il = next((p["inlineData"] for p in parts if "inlineData" in p), None)
    if not il: raise RuntimeError(f"Gemini TTS gave no audio: {str(parts)[:300]}")
    raw = base64.b64decode(il["data"]); mime = (il.get("mimeType") or "").lower()
    print(f"Gemini audio: mime={mime!r} bytes={len(raw)}")
    if raw[:4] == b"RIFF" or raw[:3] == b"ID3" or "wav" in mime or "mp3" in mime or "mpeg" in mime or "ogg" in mime or "opus" in mime:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "in.bin"); open(src, "wb").write(raw)
            raw = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], capture_output=True, check=True).stdout
    else:
        m = re.search(r"rate=(\d+)", mime)
        if m and int(m.group(1)) != 24000:
            raw = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", m.group(1), "-ac", "1", "-i", "-", "-f", "s16le", "-ar", "24000", "-ac", "1", "-"], input=raw, capture_output=True, check=True).stdout
    import array
    a = array.array("h"); a.frombytes(raw[: len(raw) // 2 * 2])
    peak = max((abs(x) for x in a[::7]), default=0); secs = len(raw) / 48000.0
    print(f"Gemini audio decoded: {secs:.1f}s, peak {peak}")
    if secs < 2 or peak < 400: raise RuntimeError(f"Gemini audio looks empty ({secs:.1f}s, peak {peak})")
    return raw

def split_pcm(pcm, texts, rate=24000):
    """Cut ONE long voice take into scenes: find the quiet gaps, then for each scene boundary pick the longest gap near where it should be (by text length)."""
    import array
    a = array.array("h"); a.frombytes(pcm[: len(pcm) // 2 * 2]); N = len(a); win = int(rate * 0.02)
    if N < rate: raise RuntimeError("voice take too short")
    env = [max(abs(x) for x in a[i:i + win]) for i in range(0, N - win, win)]
    pk = max(env) or 1; thr = pk * 0.025
    gaps, i = [], 0
    while i < len(env):
        if env[i] < thr:
            j = i
            while j < len(env) and env[j] < thr: j += 1
            if (j - i) * 0.02 >= 0.22: gaps.append(((i + j) / 2 * 0.02, (j - i) * 0.02))
            i = j
        else: i += 1
    total = N / rate
    def _wt(t):   # speaking-time estimate: letters + a pause for every sentence end / comma (short one-word sentences like "पाँच।" take long)
        return max(len(re.sub(r"[\s।\.,?!;:]", "", t)) + 10 * len(re.findall(r"[।\.?!]", t)) + 3 * len(re.findall(r"[,;:]", t)) + 8, 1)
    w = [_wt(t) for t in texts]; cum, c = [], 0
    for x in w[:-1]: c += x; cum.append(c / sum(w) * total)
    cuts, last = [], 0.0
    for e in cum:
        cand = [g for g in gaps if abs(g[0] - e) <= min(total * 0.10, 5.0) and g[0] > last + 1.0]
        cut = max(cand, key=lambda g: g[1] - abs(g[0] - e) * 0.3)[0] if cand else max(e, last + 1.0)
        cuts.append(cut); last = cut
    bounds = [0.0] + cuts + [total]
    return [pcm[int(bounds[k] * rate) * 2: int(bounds[k + 1] * rate) * 2] for k in range(len(texts))]

def tts_gemini_batch(S, outdir):
    """ONE request for the whole reel (free tier = 10 requests a day) -> split into scenes. A single retry on a temporary error."""
    import wave, time
    texts = [row[1] for row in S]
    try: pcm = _gemini_pcm("\n\n".join(texts))
    except RuntimeError as e:
        if any(k in str(e) for k in ("HTTP 500", "HTTP 503", "HTTP 504")): time.sleep(20); pcm = _gemini_pcm("\n\n".join(texts))
        else: raise
    res = []
    for i, seg in enumerate(split_pcm(pcm, texts)):
        path = os.path.join(outdir, f"vo_{i}.wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(seg)
        res.append((path, len(seg) / 48000.0))
    return res


_H = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()
def hindi_int(v):
    v = int(v)
    if v < 100: return _H[v]
    out = []
    for div, name in ((10**7, "करोड़"), (10**5, "लाख"), (1000, "हज़ार"), (100, "सौ")):
        q, v = divmod(v, div)
        if q: out.append((hindi_int(q) + " " + name))
    if v: out.append(_H[v])
    return " ".join(out)
def _hindi_numbers_raw(text):
    """'25160.25 पर' -> 'पच्चीस हज़ार एक सौ साठ दशमलव दो पाँच पर'. Only for Devanagari voice text."""
    if not re.search(r"[\u0900-\u097F]", text): return text
    def f(m):
        raw = m.group(0).replace(",", ""); 
        if "." in raw:
            a, b = raw.split("."); return hindi_int(a or 0) + " दशमलव " + " ".join(_H[int(c)] for c in b)
        if "," not in m.group(0) and len(raw) == 4 and 1100 <= int(raw) <= 1999:   # years / round numbers: 1957 -> उन्नीस सौ सत्तावन
            r_ = int(raw[2:]); return hindi_int(int(raw[:2])) + " सौ" + ("" if r_ == 0 else " " + _H[r_])
        return hindi_int(raw)
    return re.sub(r"\d[\d,]*(?:\.\d+)?", f, text)


# --- Hinglish voice: shuddh Hindi and Devanagari-spelled English finance words are spoken as the English word people actually use (Latin script, so the TTS says it with an English accent).
_HG = [
 # --- phrases first
 ("ऑपरेटिंग मुनाफ़ा", "operating profit"), ("ऑपरेटिंग मुनाफा", "operating profit"), ("नेट इंटरेस्ट इनकम", "Net Interest Income"), ("जमा रकम", "deposits"), ("वित्त वर्ष", "financial year"),
 ("सरकारी क्षेत्र", "public sector"), ("निजी क्षेत्र", "private sector"), ("बुल ट्रैप", "bull trap"), ("शूटिंग स्टार", "shooting star"), ("ईवनिंग स्टार", "evening star"),
 ("बेयरिश एंगल्फिंग", "bearish engulfing"), ("बुलिश एंगल्फिंग", "bullish engulfing"), ("पोज़िशन साइज़", "position size"), ("स्टॉप-लॉस", "stop-loss"), ("स्टॉप लॉस", "stop-loss"),
 ("टाइम वैल्यू", "time value"), ("इंडिया वीआईएक्स", "India VIX"), ("गैप अप", "gap up"), ("जीत दर", "win rate"), ("ब्रेक-ईवन", "break-even"), ("रिस्क-रिवॉर्ड", "risk-reward"),
 ("ऊपर की बत्ती", "upper wick"), ("निचली बत्ती", "lower wick"), ("उतार-चढ़ाव", "volatility"),
 # --- pure Hindi -> English
 ("राजस्व", "revenue"), ("मुनाफ़े", "profit"), ("मुनाफ़ा", "profit"), ("मुनाफा", "profit"), ("नुकसान", "loss"), ("नतीजों", "results"), ("नतीजे", "results"), ("नतीजा", "result"),
 ("आँकड़ों", "numbers"), ("आँकड़े", "numbers"), ("आंकड़े", "numbers"), ("कारोबारियों", "business owners"), ("कारोबारी", "business"), ("कारोबार", "business"),
 ("तिमाही", "quarter"), ("प्रतिशत", "percent"), ("विलय", "merger"), ("शाखाओं", "branches"), ("शाखाएँ", "branches"), ("शाखा", "branch"), ("कर्मचारी", "employees"),
 ("ग्राहकों", "customers"), ("ग्राहक", "customer"), ("प्रतिस्पर्धी", "competitors"), ("सेवाएँ", "services"), ("सेवा", "service"), ("संस्था", "institution"), ("पहल", "initiative"),
 ("मंज़ूरी", "approval"), ("बीमा", "insurance"), ("पूँजी", "capital"), ("जोखिम", "risk"), ("बिकवाली", "selling"), ("सलाह", "advice"), ("मुख्य", "main"), ("कमज़ोरी", "weakness"),
 ("कमज़ोर", "weak"), ("मज़बूती", "strength"), ("मज़बूत", "strong"), ("निवेशकों", "investors"), ("निवेशक", "investor"), ("उत्पाद", "products"), ("खरीदारों", "buyers"), ("खरीदार", "buyer"),
 ("विक्रेताओं", "sellers"), ("विक्रेता", "seller"), ("बत्ती", "wick"), ("गिरावट", "fall"), ("संकेत", "signal"), ("पुष्टि", "confirmation"), ("घटाव", "decay"), ("बराबरी", "break-even"),
 ("भाव", "price"), ("रकम", "amount"), ("संवेदनशीलता", "sensitivity"), ("बदलाव", "change"), ("उलटफेर", "reversal"), ("दिशा", "direction"), ("आकार", "size"), ("शांति", "calm"),
 ("जानकारी", "information"), ("शोर", "noise"), ("गारंटी", "guarantee"), ("दिलचस्पी", "interest"), ("चेतावनी", "warning"), ("शुरुआत", "start"), ("सफ़र", "journey"),
 # --- Devanagari-spelled English -> English
 ("हैमर", "hammer"), ("रेज़िस्टेंस", "resistance"), ("सपोर्ट", "support"), ("कैंडल", "candle"), ("वॉल्यूम", "volume"), ("ब्रेकआउट", "breakout"), ("रिवर्सल", "reversal"),
 ("बेयरिश", "bearish"), ("बुलिश", "bullish"), ("ट्रेंड", "trend"), ("पैटर्न", "pattern"), ("रिस्क", "risk"), ("रिवॉर्ड", "reward"), ("एंट्री", "entry"), ("ओवरबॉट", "overbought"),
 ("आरएसआई", "RSI"), ("वीआईएक्स", "VIX"), ("ऑप्शन", "option"), ("प्रीमियम", "premium"), ("एक्सपायरी", "expiry"), ("थीटा", "theta"), ("डेल्टा", "delta"), ("वेगा", "vega"),
 ("ग्रीक्स", "Greeks"), ("डिफेंड", "defend"), ("ट्रेडिंग", "trading"), ("ट्रेडों", "trades"), ("ट्रेड", "trade"), ("क्वांटिटी", "quantity"), ("स्पॉट", "spot"), ("वोलैटिलिटी", "volatility"),
 ("डोजी", "doji"), ("पैटर्न", "pattern"), ("स्ट्रक्चर", "structure"), ("मार्जिन", "margin"), ("लेवल", "level"), ("हाई", "high"), ("लो", "low"), ("डिपॉज़िट", "deposit"), ("क्रेडिट कार्ड", "credit card"),
 ("डेबिट कार्ड", "debit card"), ("लोन", "loan"), ("नेटबैंकिंग", "netbanking"), ("मोबाइल बैंकिंग", "mobile banking"), ("ऐप", "app"), ("बैंक", "bank"), ("शेयर", "share"),
]

# --- more Hinglish for the 8 PM series: money words in English (interest, income, deposit ...)
_HG += [("कमाता कैसे है", "कैसे earn करता है"), ("कमाता", "earn करता"), ("कमाता है", "earn करता है"), ("कमाती है", "earn करती है"), ("कमाते हैं", "earn करते हैं"), ("कमाई", "income"), ("ब्याज", "interest"), ("जमा", "deposit"),
        ("पैसों", "money"), ("पैसे", "money"), ("पैसा", "money"), ("फ़र्क", "difference"), ("कंपनियाँ", "companies"), ("कंपनी", "company"), ("बाज़ार", "market"),
        ("टैक्स", "tax"), ("कार्ड", "card"), ("ब्रांड", "brand"), ("जवाब", "answer"), ("कमेंट", "comment"), ("कहानी", "story"), ("तेल", "oil"), ("घोषित", "declared"),
        ("इस्तेमाल", "use"), ("खरीदने", "buying"), ("बेचने", "selling"), ("चीज़ें", "things"), ("साल", "year")]
_HG = sorted(set(_HG), key=lambda kv: -len(kv[0]))
_HG_RE = [(re.compile(r"(?<![\u0900-\u0963\u0966-\u097F])" + re.escape(a) + r"(?![\u0900-\u0963\u0966-\u097F])"), b) for a, b in _HG]
def hinglish(text):
    if os.environ.get("HINGLISH_VOICE", "1") == "0" or not text: return text
    for rx, b in _HG_RE: text = rx.sub(b, text)
    return text

_HGL = [("kamata kaise hai", "kaise earn karta hai"), ("kamata hai", "earns"), ("kamati hai", "earns"), ("kamaata hai", "earns"), ("kamai", "income"), ("kamayi", "income"), ("byaj", "interest"), ("munafa", "profit"), ("munafe", "profit"),
        ("jama", "deposit"), ("rakam", "amount"), ("karobar", "business"), ("paisa", "money"), ("paise", "money"), ("fark", "difference"), ("timahi", "quarter"), ("nuksan", "loss"), ("ghata", "loss"),
        ("sabse bada", "biggest"), ("sabse badi", "biggest"), ("sabse bade", "biggest"), ("kareeb", "around"), ("kampani", "company"), ("bazaar", "market"), ("tel ", "oil ")]
_HGL_RE = [(re.compile(r"\b" + re.escape(a), re.I), b) for a, b in sorted(_HGL, key=lambda kv: -len(kv[0]))]
def hinglish_latin(text):
    """Romanised Hindi caption words -> English money words (byaj -> interest, kamai -> income)."""
    if os.environ.get("HINGLISH_VOICE", "1") == "0" or not text: return text
    for rx, b in _HGL_RE:
        text = rx.sub(lambda mo, b=b: (b[0].upper() + b[1:]) if mo.group(0)[:1].isupper() else b, text)
    return text
def hindi_numbers(text): return hinglish(_hindi_numbers_raw(text))


def synth_all(S, out, engine):
    """Returns [(path, duration)], voice name. Gemini first (when a key exists), else / on any failure the free Edge voice for ALL scenes (never mix two voices)."""
    import time, narrated_reel as N
    S = [(r[0], hindi_numbers(r[1])) + tuple(r[2:]) for r in S]
    if engine in ("gemini", "auto") and os.environ.get("GEMINI_API_KEY", "").strip():
        try:
            if os.environ.get("GEMINI_MODE", "batch").strip() == "scene":
                res = []
                for i, row in enumerate(S):
                    if i: time.sleep(float(os.environ.get("GEMINI_GAP", "22")))
                    res.append(tts_gemini(row[1], i, out))
            else:
                res = tts_gemini_batch(S, out); print(f"Gemini voice: 1 request for {len(S)} scenes ok")
            return res, "gemini"
        except Exception as e:
            print(f"Gemini voice failed ({type(e).__name__}: {e}) - using the free Edge voice for the whole reel")
            engine = "edge"
    elif engine == "gemini":
        engine = "edge"
    if engine == "auto": engine = "edge"
    res, nm_ = [], engine
    for i, row in enumerate(S):
        pth, dur, _w, nm_ = N.synth(row[1], i, out, engine); res.append((pth, dur))
    return res, nm_

def render_morning(d, out=None, engine="auto", lang=None):
    """Builds the morning reel. Returns {"type":"video","path","thumb","has_hook":True}."""
    import narrated_reel as N
    lang = lang or os.environ.get("XPLAIN_LANG", "").strip() or "hi"
    out = out or os.path.join(HERE, "out_xmorning"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/f")
    S = scenes_hi(d) if lang == "hi" else scenes(d)
    if engine == "silent":
        res, nm_ = [], "silent"
        for i, row in enumerate(S):
            pth, dur, _w, nm_ = N.synth(row[1], i, out, "silent"); res.append((pth, dur))
    else:
        res, nm_ = synth_all(S, out, engine)
    files, starts, sc, t = [], [], [], 0.0
    from explain_more import _beats
    for (sid, text, hi, *rest), (pth, dur) in zip(S, res):
        cap = rest[0] if rest else None; keys = rest[1] if len(rest) > 1 else None
        files.append(pth); starts.append(t)
        try: beats = _beats(pth, hindi_numbers(text), len(keys), keys) if keys else []
        except Exception as e: print("beats skipped:", e); beats = []
        sd = max(dur + 0.9, 3.6); sc.append(dict(id=sid, s=round(t, 3), e=round(t + sd, 3), text=text, hi=hi, cap=cap, beats=beats)); t += sd
    print("voice:", nm_, "| scenes:", [round(s["e"] - s["s"], 1) for s in sc], "| total", round(t, 1))
    gv = real_gift(d)
    D = dict(sc=sc, dur=t, date=(d["date"].get("short_date") or d["date"].get("day_str") if isinstance(d.get("date"), dict) else str(d.get("date", ""))), nifty=d["nifty"], banknifty=d["banknifty"], sensex=d["sensex"], series=d.get("index_series") or {},
             fii=(d.get("fii_dii") or {}).get("fii", "0"), dii=(d.get("fii_dii") or {}).get("dii", "0"), global_=None, gift=gv,
             top=d.get("top_performers") or [], weak=d.get("weak_sectors") or [], lv=d.get("nifty_levels") or {})
    D["glob"] = glob_rows(d); D["watch"] = [dict(name=nice(w["name"]), tone=w.get("tone"), why=("Strong momentum into today" if w.get("tone") == "up" else "Weak momentum into today")) for w in (d.get("watch_sectors") or [])]; D["candles"] = get_candles(d)
    D["theme"] = os.environ.get("THEME_MORNING", "").strip() or "light"
    D["h60"] = True
    D["watch"] = sorted(D["watch"], key=lambda w: 0 if w.get("tone") == "up" else 1)
    try:
        import footage
        D["clips"] = footage.prepare(["desk"], out)
    except Exception as e:
        print("footage skipped:", e); D["clips"] = {}
    from pathlib import Path
    three_uri = Path(HERE, "assets", "three.min.js").as_uri()
    html = open(os.path.join(HERE, "template_xplain.html"), encoding="utf-8").read().replace("__DATA__", json.dumps(D)).replace("__THREE__", three_uri)
    open(out + "/p.html", "w", encoding="utf-8").write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + out + "/p.html"); pg.wait_for_timeout(800); pg.wait_for_function("CLIPS_READY === true", timeout=60000); pg.wait_for_timeout(300)
        for i in range(int(t * FPS)):
            pg.evaluate(f"renderAt({i/FPS})"); pg.screenshot(path=f"{out}/f/{i:05d}.jpg", type="jpeg", quality=90)
        b.close()
    mix = N.mix_audio(files, starts, t, out)
    mp4 = out + "/morning_explained.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", out + "/f/%05d.jpg", "-i", mix, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4], check=True)
    for s in sc: shutil.copy(f"{out}/f/{min(int((s['s']+min(3.0,(s['e']-s['s'])*.7))*FPS), int(t*FPS)-1):05d}.jpg", f"{out}/s_{s['id']}.jpg")
    print("DONE", mp4)
    return {"type": "video", "path": mp4, "thumb": f"{out}/s_hook.jpg", "has_hook": True}

if __name__ == "__main__":
    a = sys.argv; eng = a[a.index("--engine") + 1] if "--engine" in a else "auto"
    lg = a[a.index("--lang") + 1] if "--lang" in a else None
    import data_fetcher as DF
    render_morning(DF._demo_data() if "--demo" in a else DF.fetch_live_market_data(slot="morning"), engine=eng, lang=lg)
