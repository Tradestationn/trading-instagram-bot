"""
Narrated, subtitled explainer reel  (voiceover + background music + animated chart + word-by-word subtitles)

    python narrated_reel.py                       # best available voice (edge-tts if installed, else ffmpeg flite)
    python narrated_reel.py --engine edge         # force the neural Indian-English voice (needs: pip install edge-tts)

Pipeline: narration text -> TTS per scene (with word timings) -> timeline -> every frame drawn by the page's JS
(window.renderAt(t)) -> Playwright screenshots piped into ffmpeg -> voice + ducked music + whoosh SFX mixed in.
"""
import argparse, asyncio, json, math, os, random, re, struct, subprocess, wave

from jinja2 import Template

import render_engine as R

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
RATE = os.environ.get("TTS_RATE", "-6%")
VOICE = os.environ.get("TTS_VOICE", "hi-IN-SwaraNeural")   # Hindi: hi-IN-SwaraNeural (female) / hi-IN-MadhurNeural (male)
SR = 44100

# ---------------------------------------------------------------- narration script (one scene per visual beat)
ZONE_SCRIPT = {
    "title_words": [("SUPPORT", 0), ("IS A", 0), ("ZONE,", 1), ("NOT A", 0), ("LINE", 1)],
    "scenes": [
        "Why does your stop loss keep getting hit, right before the market moves?",
        "Price falls, and buyers keep stepping in around the same area.",
        "That area is support. But it is a zone, not a thin line. Count the touches. One. Two. Three.",
        "Now wait for a confirmation candle. Enter after it, keep your stop just below the zone, and aim for the next level.",
        "Trade the reaction at the zone, not the prediction before it. Follow for daily trading lessons.",
    ],
}

ZONE_SCRIPT_HI = {
    "title_words": [("सपोर्ट", 0), ("एक", 0), ("ज़ोन", 1), ("है,", 1), ("लाइन", 0), ("नहीं", 1)],
    "title": "सपोर्ट एक ज़ोन है, लाइन नहीं", "subtitle": "स्टॉप लॉस हिट होना बंद करें",
    "takeaway": "ज़ोन पर कीमत की प्रतिक्रिया को ट्रेड कीजिए, अंदाज़े को नहीं।",
    "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
    "scenes": [
        "क्या आपका स्टॉप लॉस हर बार, मार्केट पलटने से ठीक पहले हिट हो जाता है?",
        "कीमत गिरती है, और खरीदार बार-बार उसी इलाके में आ जाते हैं।",
        "यही सपोर्ट है। लेकिन ये एक ज़ोन है, कोई पतली लाइन नहीं। टच गिनिए। एक। दो। तीन।",
        "अब कन्फर्मेशन कैंडल का इंतज़ार कीजिए। उसके बाद एंट्री लीजिए, स्टॉप लॉस ज़ोन के ठीक नीचे रखिए, और टारगेट अगले लेवल पर।",
        "ज़ोन पर कीमत की प्रतिक्रिया को ट्रेड कीजिए, अंदाज़े को नहीं। रोज़ ऐसे ट्रेडिंग सबक के लिए फॉलो कीजिए।",
    ],
}
ZONE_SCRIPT.update(title="SUPPORT IS A ZONE, NOT A LINE", subtitle="Stop Getting Stopped Out",
                   takeaway="Trade the reaction at the zone, not the prediction before it.",
                   cta="FOLLOW @tradestationn FOR DAILY LESSONS", foot="Educational content only · Not investment advice")

# ---------------------------------------------------------------- chart data (illustrative)
_SEQ = [(130, 127), (127, 129), (129, 124), (124, 121), (121, 122.5), (122.5, 118), (118, 115), (115, 116),
        (116, 111), (111, 108), (108, 104), (104, 101.5), (101.5, 106), (106, 109), (109, 107), (107, 103),
        (103, 101), (101, 105), (105, 108), (108, 110), (110, 106), (106, 102), (102, 101.2), (101.2, 106.5),
        (106.5, 111), (111, 109), (109, 115), (115, 119)]
_LOWS = {11: 98.7, 16: 99.1, 22: 98.9}


def candles():
    out = []
    for i, (o, c) in enumerate(_SEQ):
        h = max(o, c) + 1.2 + (i % 3) * 0.4
        l = _LOWS.get(i, min(o, c) - 1.0 - ((i + 1) % 3) * 0.4)
        out.append({"o": o, "c": c, "h": round(h, 2), "l": round(l, 2)})
    return out


# ---------------------------------------------------------------- text to speech
def _dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def _estimate_words(text, dur, lead=0.05):
    """Spread the audio length over the words by character count (+ pause after punctuation)."""
    words = text.split()
    wts = [len(w) + (6 if re.search(r"[.,!?;:]$", w) else 0) + 2 for w in words]
    tot, t, out = sum(wts), lead, []
    span = max(0.1, dur - lead - 0.05)
    for w, wt in zip(words, wts):
        d = span * wt / tot
        out.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d
    return out


def _tts_edge(text, path):
    import edge_tts
    words = []
    voice = VOICE if _is_hindi(text) else os.environ.get("TTS_VOICE_EN", "en-US-AriaNeural")

    async def go():
        try:
            com = edge_tts.Communicate(text, voice, rate=RATE, boundary="WordBoundary")
        except TypeError:
            com = edge_tts.Communicate(text, voice, rate=RATE)
        with open(path, "wb") as f:
            async for ch in com.stream():
                if ch["type"] == "audio":
                    f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    s = ch["offset"] / 1e7
                    words.append({"w": ch["text"], "s": round(s, 3), "e": round(s + ch["duration"] / 1e7, 3)})
    asyncio.run(go())
    dur = _dur(path)
    if not words:                         # older/newer API without word events -> estimate
        words = _estimate_words(text, dur)
    return dur, words


class QuotaExceeded(Exception):
    """ElevenLabs free characters used up for this month."""


def eleven_configured():
    return bool(os.environ.get("ELEVENLABS_API_KEY", "").strip() and os.environ.get("ELEVENLABS_VOICE_ID", "").strip())


def eleven_remaining():
    """Characters left this month, or None if it can't be read (e.g. the key has no permission to read usage)."""
    import requests
    try:
        r = requests.get("https://api.elevenlabs.io/v1/user/subscription",
                         headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"].strip()}, timeout=30)
        if r.status_code != 200:
            return None
        j = r.json()
        return int(j["character_limit"]) - int(j["character_count"])
    except Exception:
        return None


def _tts_eleven(text, path):
    """ElevenLabs (paid, most human-sounding). Needs ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID. Gives exact word timings."""
    import base64
    import requests

    key, voice = os.environ.get("ELEVENLABS_API_KEY", "").strip(), os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if not key or not voice:
        raise RuntimeError("ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID not set")
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": text, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
              "voice_settings": {"stability": 0.5, "similarity_boost": 0.85, "style": 0.25, "use_speaker_boost": True}},
        timeout=120)
    if r.status_code != 200:
        low = r.text.lower()
        if "paid_plan_required" in low or "library voices" in low:
            raise RuntimeError("ElevenLabs FREE plan cannot use Voice Library voices through the API "
                               "(needs a paid plan, or a default/premade voice). " + r.text[:160])
        if "quota" in low or ("character" in low and "limit" in low):
            raise QuotaExceeded(r.text[:200])
        r.raise_for_status()
    js = r.json()
    with open(path, "wb") as f:
        f.write(base64.b64decode(js["audio_base64"]))
    dur = _dur(path)
    al = js.get("alignment") or {}
    ch, st, en = al.get("characters") or [], al.get("character_start_times_seconds") or [], al.get("character_end_times_seconds") or []
    words, cur, ws, we = [], "", None, None
    for c, a, b in zip(ch, st, en):
        if c.isspace():
            if cur:
                words.append({"w": cur, "s": round(ws, 3), "e": round(we, 3)}); cur = ""
            continue
        if not cur:
            ws = a
        cur += c; we = b
    if cur:
        words.append({"w": cur, "s": round(ws, 3), "e": round(we, 3)})
    return dur, (words or _estimate_words(text, dur))


def google_configured():
    return bool(os.environ.get("GOOGLE_TTS_API_KEY", "").strip())


def _tts_google(text, path):
    """Google Cloud Text-to-Speech, Chirp 3 HD Hindi voice (1M free characters/month; billing must be enabled)."""
    import base64
    import requests

    voice = os.environ.get("GOOGLE_TTS_VOICE", "").strip() or "hi-IN-Chirp3-HD-Aoede"   # male: hi-IN-Chirp3-HD-Charon
    r = requests.post("https://texttospeech.googleapis.com/v1/text:synthesize",
                      params={"key": os.environ["GOOGLE_TTS_API_KEY"].strip()},
                      json={"input": {"text": text}, "voice": {"languageCode": "hi-IN", "name": voice},
                            "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 44100}}, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Google TTS {r.status_code}: {r.text[:200]}")
    with open(path, "wb") as f:
        f.write(base64.b64decode(r.json()["audioContent"]))
    dur = _dur(path)
    return dur, _estimate_words(text, dur)


_PARLER = {}


def parler_enabled():
    return os.environ.get("USE_PARLER", "").strip() == "1"


def _tts_parler(text, path):
    """AI4Bharat Indic Parler-TTS: free open-source Hindi model, runs on the GitHub runner CPU (slow but costs nothing)."""
    import time
    import soundfile as sf
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    if "model" not in _PARLER:
        torch.set_num_threads(os.cpu_count() or 2)
        name = "ai4bharat/indic-parler-tts"
        _PARLER["model"] = ParlerTTSForConditionalGeneration.from_pretrained(name).eval()
        _PARLER["tok"] = AutoTokenizer.from_pretrained(name)
        _PARLER["dtok"] = AutoTokenizer.from_pretrained(_PARLER["model"].config.text_encoder._name_or_path)
    model, tok, dtok = _PARLER["model"], _PARLER["tok"], _PARLER["dtok"]
    spk = os.environ.get("PARLER_SPEAKER", "").strip() or "Divya"         # Hindi: Divya (female) / Rohit (male)
    style = os.environ.get("PARLER_STYLE", "").strip() or ("warm, clear and expressive, speaking at a natural moderate pace")
    desc = f"{spk}'s voice is {style}, with very clear audio and almost no background noise."
    d_in, p_in = dtok(desc, return_tensors="pt"), tok(text, return_tensors="pt")
    t0 = time.time()
    with torch.no_grad():
        gen = model.generate(input_ids=d_in.input_ids, attention_mask=d_in.attention_mask,
                             prompt_input_ids=p_in.input_ids, prompt_attention_mask=p_in.attention_mask)
    audio = gen.cpu().numpy().squeeze()
    sf.write(path, audio, model.config.sampling_rate)
    dur = _dur(path)
    print(f"  Parler voice: {dur:.1f}s of audio made in {time.time() - t0:.0f}s")
    return dur, _estimate_words(text, dur)


def sarvam_configured():
    return bool(os.environ.get("SARVAM_API_KEY", "").strip())


def _tts_sarvam(text, path):
    """Sarvam AI Bulbul: natural Indian-language voices through a fast API (seconds per reel). Uses the free signup credits first."""
    import base64
    import requests
    body = {"text": text, "language_code": "hi-IN",
            "model": os.environ.get("SARVAM_MODEL", "").strip() or "bulbul:v3",
            "speaker": os.environ.get("SARVAM_SPEAKER", "").strip() or "priya"}
    pace = os.environ.get("SARVAM_PACE", "").strip()
    if pace:
        body["pace"] = float(pace)
    r = requests.post("https://api.sarvam.ai/text-to-speech", timeout=90,
                      headers={"api-subscription-key": os.environ["SARVAM_API_KEY"].strip(), "Content-Type": "application/json"}, json=body)
    if r.status_code == 402:
        raise RuntimeError("Sarvam credits are finished (HTTP 402) - add credits or switch voice")
    if r.status_code != 200:
        raise RuntimeError(f"Sarvam error {r.status_code}: {r.text[:300]}")
    with open(path, "wb") as f:
        f.write(base64.b64decode("".join(r.json()["audios"])))
    dur = _dur(path)
    print(f"  Sarvam voice ({body['speaker']}): {dur:.1f}s of audio", flush=True)
    return dur, _estimate_words(text, dur)


_F5 = {}
# Default reference voice = the sample clip that ships inside the IndicF5 model repo (female, Punjabi accent). Its exact transcript:
F5_REF_FILE = "prompts/PAN_F_HAPPY_00001.wav"
F5_REF_TEXT = "ਭਹੰਪੀ ਵਿੱਚ ਸਮਾਰਕਾਂ ਦੇ ਭਵਨ ਨਿਰਮਾਣ ਕਲਾ ਦੇ ਵੇਰਵੇ ਗੁੰਝਲਦਾਰ ਅਤੇ ਹੈਰਾਨ ਕਰਨ ਵਾਲੇ ਹਨ, ਜੋ ਮੈਨੂੰ ਖੁਸ਼ ਕਰਦੇ  ਹਨ।"


def indicf5_enabled():
    return os.environ.get("USE_INDICF5", "").strip() == "1"


def _tts_indicf5(text, path):
    """AI4Bharat IndicF5: free open-source Hindi voice that copies the accent of a short reference clip. CPU, slow, free."""
    import hashlib
    import shutil
    import time
    import numpy as np
    import soundfile as sf

    # Saved voice clips: a scene that was already made is reused instantly (the CPU voice is slow, so each line is made only once)
    ref_text_key = os.environ.get("INDICF5_REF_TEXT", "").strip() or F5_REF_TEXT
    ckey = hashlib.sha1((text + "|" + ref_text_key).encode("utf-8")).hexdigest()[:16]
    cdir = os.environ.get("INDICF5_CACHE_DIR", "voice_cache")
    cpath = os.path.join(cdir, ckey + ".wav")
    if os.path.exists(cpath):
        shutil.copy(cpath, path)
        dur = _dur(path)
        print(f"  IndicF5 voice: reused a saved clip ({dur:.1f}s)", flush=True)
        return dur, _estimate_words(text, dur)

    import torch
    from huggingface_hub import hf_hub_download
    from transformers import AutoModel

    if "model" not in _F5:
        torch.set_num_threads(os.cpu_count() or 2)
        _F5["model"] = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True, low_cpu_mem_usage=False)
        ref = os.environ.get("INDICF5_REF_PATH", "").strip()
        _F5["ref"] = ref if ref and os.path.exists(ref) else hf_hub_download("ai4bharat/IndicF5", F5_REF_FILE)
        _F5["ref_text"] = os.environ.get("INDICF5_REF_TEXT", "").strip() or F5_REF_TEXT
    t0 = time.time()
    audio = _F5["model"](text, ref_audio_path=_F5["ref"], ref_text=_F5["ref_text"])
    audio = np.asarray(audio)
    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    sf.write(path, audio.astype(np.float32), 24000)
    os.makedirs(cdir, exist_ok=True)
    shutil.copy(path, cpath)
    dur = _dur(path)
    print(f"  IndicF5 voice: {dur:.1f}s of audio made in {time.time() - t0:.0f}s", flush=True)
    return dur, _estimate_words(text, dur)


def kokoro_enabled():
    return os.environ.get("USE_KOKORO", "").strip() == "1"


_KK = {}


def _tts_kokoro(text, path):
    """Kokoro-82M: free open-source voice, tiny and fast on CPU, no key / no reference clip needed. English (default) or Hindi."""
    import time
    import numpy as np
    import soundfile as sf
    hindi = _is_hindi(text)
    lang = "h" if hindi else "a"
    if lang not in _KK:
        from kokoro import KPipeline
        _KK[lang] = KPipeline(lang_code=lang)
    if hindi:
        voice = os.environ.get("KOKORO_VOICE", "").strip() or "hf_alpha"
    else:
        voice = os.environ.get("KOKORO_VOICE_EN", "").strip() or "af_heart"
    speed = float(os.environ.get("KOKORO_SPEED", "").strip() or (0.95 if hindi else 1.0))
    t0 = time.time()
    parts = []
    for _gs, _ps, audio in _KK[lang](text.replace("।", ". "), voice=voice, speed=speed):
        a = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio)
        parts.append(a.astype(np.float32))
        parts.append(np.zeros(int(24000 * 0.12), dtype=np.float32))
    sf.write(path, np.concatenate(parts), 24000)
    dur = _dur(path)
    print(f"  Kokoro voice {voice}: {dur:.1f}s of audio made in {time.time() - t0:.0f}s", flush=True)
    return dur, _estimate_words(text, dur)


def _tts_flite(text, path):
    clean = text.replace("'", "").replace(":", " ")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=text='{clean}':voice=awb",
                    "-af", "highpass=f=90,equalizer=f=2800:t=q:w=1:g=3,volume=1.8", path], check=True)
    dur = _dur(path)
    return dur, _estimate_words(text, dur)


def _tts_silent(text, path):
    n = len(text.split()); d = max(1.5, 0.42 * n)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{d:.2f}", path], check=True)
    return d, _estimate_words(text, d)


def _is_hindi(text):
    return any("\u0900" <= ch <= "\u097f" for ch in text)


# ---------------------------------------------------------------- your own recorded voice (free, 100% human)
LESSON_NUMBER = {"THE 1:3 RISK-REWARD FORMULA": 1, "POSITION SIZING 101": 2, "SUPPORT IS A ZONE, NOT A LINE": 3,
                 "STOP REVENGE TRADING": 4, "BREAKOUT OR TRAP?": 5}


def find_own_voice(lesson_title):
    import glob
    k = LESSON_NUMBER.get(lesson_title)
    for base in (os.getcwd(), HERE):
        for p in sorted(glob.glob(os.path.join(base, f"voice_{k}.*"))):
            if p.lower().endswith((".mp3", ".m4a", ".wav", ".ogg", ".opus", ".aac", ".mp4", ".amr", ".flac")):
                return p
    return None


def split_own_voice(path, n, outdir):
    """One recording with a clear pause between the n parts -> n clean, loudness-matched clips."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.5", "-f", "null", "-"],
                       capture_output=True, text=True)
    total = _dur(path)
    sil, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", line)
        if m and start is not None:
            s, e = start, float(m.group(1))
            if s > 0.4 and e < total - 0.2:           # skip leading / trailing silence
                sil.append((s, e, e - s))
            start = None
    if len(sil) < n - 1:
        raise RuntimeError(f"found only {len(sil)} pauses in {os.path.basename(path)}, need {n - 1} "
                           f"(leave a clear 1.5 second pause between the {n} parts)")
    cuts = sorted(sorted(sil, key=lambda x: -x[2])[: n - 1])
    edges = [0.0] + [(s + e) / 2 for s, e, _ in cuts] + [total]
    clips = []
    for i in range(n):
        out = os.path.join(outdir, f"vo_{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{edges[i]:.3f}", "-to", f"{edges[i+1]:.3f}", "-i", path,
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                               "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                               "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=9",
                        "-ar", "44100", "-ac", "1", out], check=True)
        clips.append(out)
    return clips


def synth(text, idx, outdir, engine):
    if engine in ("flite", "auto") and _is_hindi(text) and engine != "edge":
        if engine == "flite":
            raise RuntimeError("The flite voice cannot speak Hindi")
    if engine == "own":
        path = os.path.join(outdir, f"vo_{idx}.wav")
        d = _dur(path)
        return path, d, _estimate_words(text, d), "your own voice"
    if engine == "silent":
        path = os.path.join(outdir, f"vo_{idx}.wav")
        d, w = _tts_silent(text, path)
        return path, d, w, "silent (preview only - no voice)"
    if engine in ("eleven", "auto") and os.environ.get("ELEVENLABS_API_KEY") and os.environ.get("ELEVENLABS_VOICE_ID"):
        try:
            path = os.path.join(outdir, f"vo_{idx}.mp3")
            d, w = _tts_eleven(text, path)
            return path, d, w, "elevenlabs"
        except Exception as e:
            if engine == "eleven" or isinstance(e, QuotaExceeded):
                raise
            print(f"ElevenLabs failed ({type(e).__name__}: {e}) - using the free Microsoft voice instead")
    if engine in ("google", "auto") and google_configured():
        try:
            path = os.path.join(outdir, f"vo_{idx}.mp3")
            d, w = _tts_google(text, path)
            return path, d, w, "google"
        except Exception as e:
            if engine == "google":
                raise
            print(f"Google voice failed ({type(e).__name__}: {e}) - using the free Microsoft voice instead")
    if engine == "sarvam" or (engine == "auto" and sarvam_configured()):
        try:
            path = os.path.join(outdir, f"vo_{idx}.wav")
            d, w = _tts_sarvam(text, path)
            return path, d, w, "sarvam"
        except Exception as e:
            if engine == "sarvam":
                raise
            print(f"Sarvam voice failed ({type(e).__name__}: {e}) - trying the next voice")
    if engine == "kokoro" or (engine == "auto" and kokoro_enabled()):
        try:
            path = os.path.join(outdir, f"vo_{idx}.wav")
            d, w = _tts_kokoro(text, path)
            return path, d, w, "kokoro"
        except Exception as e:
            if engine == "kokoro":
                raise
            print(f"Kokoro voice failed ({type(e).__name__}: {e}) - trying the next voice")
    if engine == "indicf5" or (engine == "auto" and indicf5_enabled()):
        try:
            path = os.path.join(outdir, f"vo_{idx}.wav")
            d, w = _tts_indicf5(text, path)
            return path, d, w, "indicf5"
        except Exception as e:
            if engine == "indicf5":
                raise
            print(f"IndicF5 voice failed ({type(e).__name__}: {e}) - trying the next voice")
    if engine == "parler" or (engine == "auto" and parler_enabled()):
        try:
            path = os.path.join(outdir, f"vo_{idx}.wav")
            d, w = _tts_parler(text, path)
            return path, d, w, "parler"
        except Exception as e:
            if engine == "parler":
                raise
            print(f"Parler voice failed ({type(e).__name__}: {e}) - using the free Microsoft voice instead")
    if engine in ("edge", "auto"):
        try:
            path = os.path.join(outdir, f"vo_{idx}.mp3")
            d, w = _tts_edge(text, path)
            return path, d, w, "edge"
        except Exception as e:
            if engine == "edge" or _is_hindi(text):
                raise
            print(f"edge-tts unavailable ({type(e).__name__}) - falling back to ffmpeg flite voice")
    path = os.path.join(outdir, f"vo_{idx}.wav")
    d, w = _tts_flite(text, path)
    return path, d, w, "flite"


# ---------------------------------------------------------------- music + sfx
def _whoosh(path, dur=0.7):
    rng = random.Random(7)
    n = int(SR * dur)
    lp, out = 0.0, bytearray()
    for i in range(n):
        x = i / n
        a = math.sin(math.pi * x) ** 1.6 * 0.5
        k = 0.02 + 0.5 * x                      # rising cutoff = "swoosh"
        lp += k * (rng.uniform(-1, 1) - lp)
        out += struct.pack("<h", int(max(-1, min(1, lp * a * 2.2)) * 32000))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(out))



def soft_music(path, dur, transpose=0):
    """Calm, warm background: slow pads + soft kalimba-style arpeggio, no drums. Pure numpy."""
    import numpy as np
    n = int(SR * dur); t = np.arange(n) / SR
    bpm = 66; beat = 60 / bpm
    prog = [(57, [0, 3, 7]), (53, [0, 4, 7]), (48, [0, 4, 7]), (55, [0, 4, 7])]   # Am F C G
    mtof = lambda m: 440 * 2 ** ((m + transpose - 69) / 12)
    out = np.zeros(n)
    bar = beat * 4
    for b in range(int(dur / bar) + 2):
        root, iv = prog[b % 4]; t0 = b * bar
        i0, i1 = int(t0 * SR), min(n, int((t0 + bar + 1.2) * SR))
        if i0 >= n: break
        tt = (np.arange(i0, i1) / SR) - t0
        env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - bar) * 2.2)
        for k in iv:                                    # pad
            f = mtof(root + k)
            out[i0:i1] += 0.06 * env * (np.sin(2 * np.pi * f * (tt + 0)) + 0.5 * np.sin(2 * np.pi * f * 2 * tt))
        out[i0:i1] += 0.09 * env * np.sin(2 * np.pi * mtof(root - 12) * tt)    # soft bass
        for j, k in enumerate([0, 1, 2, 1, 2, 1, 0, 2]):        # arpeggio, 8th notes
            ts = t0 + j * beat / 2
            a0 = int(ts * SR); a1 = min(n, a0 + int(1.4 * SR))
            if a0 >= n: break
            ta = np.arange(a1 - a0) / SR
            f = mtof(root + 12 + iv[k])
            out[a0:a1] += 0.07 * np.exp(-ta * 3.2) * (np.sin(2 * np.pi * f * ta) + 0.25 * np.sin(2 * np.pi * f * 3 * ta))
    out *= np.minimum(1, t / 2.0) * np.minimum(1, (dur - t) / 2.0)
    out = out / max(1e-6, np.abs(out).max()) * 0.8
    pcm = (out * 32000).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)


# ---------------------------------------------------------------- sound effects (synthesised, free, no files needed)
def _env(n, atk, dec):
    import numpy as np
    t = np.arange(n) / SR
    return np.minimum(1, t / max(atk, 1e-4)) * np.exp(-t / dec)


def _snd(kind, amp=1.0):
    import numpy as np
    rng = np.random.default_rng(3)
    if kind == "pop":
        n = int(SR * .12); t = np.arange(n) / SR
        return amp * .55 * np.sin(2 * np.pi * (500 + 1500 * t / .12 * .6) * t) * _env(n, .002, .03)
    if kind == "tick":
        n = int(SR * .05); t = np.arange(n) / SR
        return amp * .35 * (np.sin(2 * np.pi * 2400 * t) + .4 * rng.uniform(-1, 1, n)) * _env(n, .0005, .008)
    if kind in ("ding", "ding_hi"):
        f = 1568 if kind == "ding_hi" else 1175
        n = int(SR * 1.1); t = np.arange(n) / SR
        w = np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) + .2 * np.sin(2 * np.pi * f * 5.4 * t)
        return amp * .32 * w * _env(n, .002, .28)
    if kind == "coin":
        a, b = _snd("ding_hi", amp * .8), _snd("ding_hi", amp * .8)
        out = np.zeros(int(SR * 1.3)); out[:len(a)] += a
        k = int(SR * .07); out[k:k + len(b)] += np.roll(b, 0) * 1.2
        return out
    if kind == "thud":
        n = int(SR * .45); t = np.arange(n) / SR
        return amp * .9 * np.sin(2 * np.pi * (45 + 90 * np.exp(-t * 18)) * t) * _env(n, .002, .12)
    if kind == "impact":
        n = int(SR * 1.2); t = np.arange(n) / SR
        body = np.sin(2 * np.pi * (38 + 110 * np.exp(-t * 9)) * t) * _env(n, .002, .35)
        hiss = rng.uniform(-1, 1, n) * _env(n, .001, .12) * .35
        return amp * (.95 * body + hiss)
    if kind == "buzz":
        n = int(SR * .4); t = np.arange(n) / SR
        return amp * .3 * np.sign(np.sin(2 * np.pi * 140 * t)) * _env(n, .003, .18)
    if kind == "riser":
        n = int(SR * 2.2); t = np.arange(n) / SR
        ph = 2 * np.pi * (250 * t + 420 * t ** 2 / 2.2)
        return amp * .28 * np.sin(ph) * (t / 2.2) ** 1.5 * np.minimum(1, (2.2 - t) / .05)
    if kind == "whoosh":
        n = int(SR * .7); lp = 0.0; x = np.arange(n) / n; out = np.zeros(n)
        raw = rng.uniform(-1, 1, n)
        for i in range(n):
            lp += (.02 + .5 * x[i]) * (raw[i] - lp); out[i] = lp
        return amp * out * np.sin(np.pi * x) ** 1.6 * 1.1
    raise ValueError(kind)


def sfx_events(script, scenes, meta):
    """(time_seconds, kind, amp) for every animation beat - mirrors the timing in template_narrated.html."""
    ev = [(0.05, "impact", .9)]
    for i in range(len(script["title_words"])):
        ev.append((0.25 + i * .16, "pop", .35))
    for s in scenes[1:]:
        ev.append((s["s"] - .12, "whoosh", .55))
    S = scenes
    if meta.get("kind") == "zone" and len(S) >= 5:
        ev.append((S[2]["s"] + .05, "riser", .5))
        d2 = S[2]["e"] - S[2]["s"] - .2
        for ci in meta.get("touches", []):
            ev.append((S[2]["s"] + (ci + .9 - 8) / 15 * d2 + .1, "ding_hi", .8))
        ev.append((S[3]["s"] + .1, "ding", .9))
        for k, dly in enumerate((1.4, 1.75, 2.1)):
            ev.append((S[3]["s"] + dly, "tick", 1.0))
        ev.append((S[3]["s"] + 2.4, "coin", .8))
    else:
        for sc in S[1:-1]:
            v, s0, dur = sc.get("viz"), sc["s"], sc["e"] - sc["s"]
            if not v:
                continue
            ty = v["type"]
            if ty == "rr":
                ev.append((s0 + .3, "tick", 1)); ev.append((s0 + .6, "thud", .5))
                if v.get("reward"):
                    ev.append((s0 + 1.3, "tick", 1)); ev.append((s0 + 2.3, "coin", .9))
            elif ty == "bars":
                for i, w in enumerate(v["seq"]):
                    t0 = s0 + .4 + i * .5 + .15
                    ev.append((t0, "ding_hi" if w else "thud", .7 if w else .5))
                ev.append((s0 + .4 + len(v["seq"]) * .5 + .3, "coin", .9))
            elif ty == "formula":
                gap = (dur - 1.4) / len(v["lines"])
                for i in range(len(v["lines"])):
                    ev.append((s0 + .3 + i * gap + .1, "tick" if i < len(v["lines"]) - 1 else "coin", 1))
            elif ty == "meter":
                ev.append((s0 + .5, "riser", .6)); ev.append((s0 + 2.9, "thud", 1)); ev.append((s0 + 2.95, "buzz", .8))
            elif ty == "losses":
                ev += [(s0 + .3, "thud", .7), (s0 + .3, "buzz", .6), (s0 + .9, "thud", .7), (s0 + .9, "buzz", .6), (s0 + 1.8, "pop", .6)]
                for k in range(int(max(0, dur - 2.4))):
                    ev.append((s0 + 2.0 + k * 1.0, "tick", .45))
            elif ty == "journal":
                gap = (dur - 1.2) / len(v["rows"])
                for i in range(len(v["rows"])):
                    ev.append((s0 + .3 + i * gap + .05, "tick", 1))
            elif ty == "checklist":
                gap = (dur - 1.2) / len(v["items"])
                for i in range(len(v["items"])):
                    ev.append((s0 + .3 + i * gap + .35, "ding_hi", .75))
            elif ty == "brk":
                at, nn = {"vol": (7, 10), "retest": (9, 12), "trap": (6, 10)}[v["mode"]]
                t0 = s0 + .3 + (at + .9) / nn * (dur - 1.0)
                if v["mode"] == "trap":
                    ev += [(t0, "buzz", .9), (t0, "thud", .8)]
                else:
                    ev += [(t0, "ding_hi", .9), (t0 + .12, "ding", .6)]
    last = S[-1]["s"]
    ev += [(last + .35, "ding", .8), (last + 1.2, "pop", .7)]
    return ev


def make_sfx_track(path, total, events):
    import numpy as np
    out = np.zeros(int(SR * total) + SR)
    for t, kind, amp in events:
        if t < 0:
            continue
        a = _snd(kind, amp); i = int(t * SR)
        out[i:i + len(a)] += a[: max(0, len(out) - i)]
    out = np.tanh(out * 1.2) * .85
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32000).astype("<i2").tobytes())


def mix_audio(scene_audio, starts, total, outdir, sfx=None):
    """voice (delayed per scene) + music ducked under the voice + whoosh at every scene change."""
    music = os.path.join(outdir, "music.wav"); soft_music(music, total)
    wh = os.path.join(outdir, "whoosh.wav"); _whoosh(wh)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for a in scene_audio:
        cmd += ["-i", a]
    cmd += ["-i", music, "-i", (sfx or wh)]
    n = len(scene_audio)
    f = []
    for i, st in enumerate(starts):
        ms = int((st + 0.25) * 1000)
        f.append(f"[{i}:a]aresample={SR},aformat=channel_layouts=mono,adelay={ms}|{ms}[v{i}]")
    f.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={total},"
             f"atrim=0:{total},asplit=2[voice][vsc]")
    f.append(f"[{n}:a]aresample={SR},aformat=channel_layouts=mono,atrim=0:{total},aecho=0.8:0.6:380|620:0.28|0.18,lowpass=f=5200,volume=0.8[mus]")
    f.append("[mus][vsc]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=450[duck]")
    if sfx:
        f.append(f"[{n+1}:a]aresample={SR},aformat=channel_layouts=mono,volume=0.7[fx]")
        f.append(f"[voice][duck][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,afade=t=out:st={total-1.2}:d=1.2[out]")
    else:
        sf = []
        for j, st in enumerate(starts[1:]):
            ms = int(max(0, st - 0.12) * 1000)
            f.append(f"[{n+1}:a]aresample={SR},aformat=channel_layouts=mono,volume=0.35,adelay={ms}|{ms}[w{j}]")
            sf.append(f"[w{j}]")
        f.append("[voice][duck]" + "".join(sf) + f"amix=inputs={2+len(sf)}:normalize=0:duration=first,"
                 f"alimiter=limit=0.95,afade=t=out:st={total-1.2}:d=1.2[out]")
    mixed = os.path.join(outdir, "mix.m4a")
    cmd += ["-filter_complex", ";".join(f), "-map", "[out]", "-c:a", "aac", "-b:a", "192k", mixed]
    subprocess.run(cmd, check=True)
    return mixed


# ---------------------------------------------------------------- build
def build(out_path, engine="auto", script=ZONE_SCRIPT_HI, lesson=None, frames_at=None, thumb_png=None):
    from playwright.sync_api import sync_playwright
    outdir = os.path.dirname(os.path.abspath(out_path)); os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, "_narr"); os.makedirs(work, exist_ok=True)

    if engine == "own":
        split_own_voice(script["voice_file"], len(script["scenes"]), work)
    scenes, words, starts, t, used = [], [], [], 0.0, "flite"
    files = []
    for i, text in enumerate(script["scenes"]):
        path, d, w, used = synth(text, i, work, engine)
        if script.get("subs"):                       # Roman Hinglish subtitles (voice stays Hindi)
            w = _estimate_words(script["subs"][i], d)
        lead = 0.25
        end = t + lead + d + (0.45 if i < len(script["scenes"]) - 1 else 3.2)
        viz = (script.get("viz") or [None] * len(script["scenes"]))[i]
        scenes.append({"s": round(t, 3), "e": round(end, 3), "viz": viz})
        starts.append(t); files.append(path)
        words += [{"w": x["w"], "s": round(t + lead + x["s"], 3), "e": round(t + lead + x["e"], 3)} for x in w]
        t = end
    total = round(t, 2)
    print(f"Voice engine: {used} | scenes: {[round(s['e']-s['s'],1) for s in scenes]} | total {total}s")

    lesson = lesson or {"title": script["title"], "subtitle": script["subtitle"]}
    meta = {"kind": script.get("kind", "zone"), "duration": total, "scenes": scenes, "words": words, "candles": candles(), "ymin": 94, "ymax": 134,
            "zone": [98.5, 102.5], "touches": [11, 16, 22], "confirm": 23, "entry": 106.5, "stop": 97.2, "target": 120,
            "title_words": [{"t": a, "g": g} for a, g in script["title_words"]]}
    with open(os.path.join(HERE, "template_narrated.html"), encoding="utf-8") as f:
        html = Template(f.read()).render(hero_b64=R.get_hero_b64(), title=lesson["title"], subtitle=lesson["subtitle"], plabel=script.get("plabel", "PRICE ACTION · ILLUSTRATION"),
                                         takeaway=script["takeaway"], cta=script["cta"], foot=script["foot"],
                                         meta_json=json.dumps(meta))
    sfx_path = os.path.join(work, "sfx.wav")
    make_sfx_track(sfx_path, total, sfx_events(script, scenes, meta))
    audio = mix_audio(files, starts, total, work, sfx=sfx_path)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
           "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", "-t", str(total), "-movflags", "+faststart", out_path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    n = int(total * FPS)
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": 1080, "height": 1920})
            pg.set_content(html)
            pg.wait_for_timeout(600)
            for k in range(n):
                tt = k / FPS
                pg.evaluate("t => window.renderAt(t)", tt)
                ff.stdin.write(pg.screenshot(type="jpeg", quality=88))
                if thumb_png and k == int(2.2 * FPS):
                    pg.screenshot(path=thumb_png)
                if frames_at and k in frames_at:
                    pg.screenshot(path=os.path.join(outdir, f"narr_{tt:.1f}.png"))
        finally:
            b.close()
    ff.stdin.close()
    err = ff.stderr.read().decode(errors="ignore")
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed: " + err[-800:])
    print("Narrated reel:", out_path)
    return out_path


def render_edu(lesson_title, out_dir="generated", engine="auto"):
    """8 PM reel: Hindi narrated lesson. Returns (result dict, Hindi caption)."""
    import edu_scripts as ES
    if os.environ.get("LESSON_LANG", "en").strip().lower() == "hi":
        SCRIPTS, TAGS = ES.SCRIPTS, ES.TAGS
        sc = dict(SCRIPTS[lesson_title])
        if lesson_title in ES.SUBS and len(ES.SUBS[lesson_title]) == len(sc["scenes"]):
            sc["subs"] = ES.SUBS[lesson_title]
    else:
        SCRIPTS, TAGS = ES.SCRIPTS_EN, ES.TAGS_EN
        sc = dict(SCRIPTS[lesson_title])
    own_file = find_own_voice(lesson_title)
    if own_file and engine not in ("silent",):
        sc["voice_file"] = own_file
        engine = "own"
        print(f"Using your own recorded voice: {os.path.basename(own_file)}")
    if engine == "auto" and eleven_configured() and not parler_enabled() and not indicf5_enabled() and not kokoro_enabled() and not sarvam_configured() and os.environ.get("VOICE_POLICY", "eleven_only") == "eleven_only":
        engine = "eleven"            # ElevenLabs only: never post a weaker voice
    if engine == "eleven":
        need = sum(len(x) for x in sc["scenes"])
        left = eleven_remaining()
        print(f"ElevenLabs characters left this month: {left if left is not None else 'unknown'} (need {need})")
        if left is not None and left < need:
            raise QuotaExceeded(f"only {left} characters left, this reel needs {need}")
    os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(out_dir, "reel_narrated.mp4")
    thumb = os.path.join(out_dir, "reel_thumb.png")
    build(video, engine=engine, script=sc, thumb_png=thumb)
    caption = sc["caption"] + "\n\n" + TAGS
    return {"type": "video", "path": video, "thumb": thumb, "keep_audio": True}, caption


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=["auto", "edge", "eleven", "google", "parler", "indicf5", "sarvam", "kokoro", "flite", "silent"], default="auto")
    ap.add_argument("--out", default=os.path.join("generated", "narrated_reel.mp4"))
    ap.add_argument("--lang", choices=["hi", "en"], default="hi")
    ap.add_argument("--lesson", default=None, help="title key from edu_scripts.SCRIPTS")
    ap.add_argument("--frames", action="store_true")
    a = ap.parse_args()
    if a.lesson:
        from edu_scripts import SCRIPTS
        build(a.out, a.engine, script=SCRIPTS[a.lesson], frames_at={int(x * FPS) for x in (7, 12, 17, 22, 28)} if a.frames else None)
        raise SystemExit
    build(a.out, a.engine, script=ZONE_SCRIPT_HI if a.lang == 'hi' else ZONE_SCRIPT, frames_at={int(x * FPS) for x in (1.5, 6, 12, 18, 24, 30, 36)} if a.frames else None)
