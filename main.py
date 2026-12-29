"""
Main entry point for the automated Instagram trading-content bot.

    python main.py --slot morning            # generate + post (if credentials are set)
    python main.py --slot quiz --dry-run     # generate only, never post
    python main.py --slot closing --demo     # sample (fake) numbers, never posts - for previews

Posting needs IG_SESSIONID  (preferred)  or  IG_USERNAME + IG_PASSWORD.
Live runs refuse to post if market data can't be fetched, so fake numbers never go out.
"""

import argparse
import os
import sys

from content_engine import get_slot_content
from data_fetcher import DataUnavailable, fetch_live_market_data
from market_calendar import get_ist_now, is_market_open_today
from render_engine import render_slot


def instagram_login():
    from instagrapi import Client

    cl = Client()
    cl.set_country("IN")
    cl.set_locale("en_IN")
    cl.set_timezone_offset(5 * 3600 + 1800)

    sessionid = os.environ.get("IG_SESSIONID", "").strip()
    username, password = os.environ.get("IG_USERNAME"), os.environ.get("IG_PASSWORD")

    if sessionid:
        print("Authenticating with sessionid...")
        cl.login_by_sessionid(sessionid)
    else:
        session_file = "session.json"
        if os.path.exists(session_file):
            cl.load_settings(session_file)
        cl.login(username, password)
        cl.dump_settings(session_file)
    print("Authenticated.")
    return cl


def _pick_track(cl):
    """Pick a different English instrumental track from Instagram's own music library each day."""
    from market_calendar import get_ist_now

    day = get_ist_now().toordinal()
    queries = ["lofi instrumental", "cinematic instrumental", "chill instrumental", "piano instrumental",
               "ambient instrumental", "trap instrumental", "upbeat instrumental", "motivational instrumental"]
    for shift in range(len(queries)):                      # try the next query if one returns nothing usable
        q = queries[(day + shift) % len(queries)]
        tracks = [t for t in (cl.search_music(q) or []) if not getattr(t, "is_explicit", False)]
        if tracks:
            t = tracks[day % len(tracks)]
            print(f"Music: '{q}' -> {getattr(t, 'title', '?')} - {getattr(t, 'display_artist', '')}")
            return t
    return None


def _silent_copy(path):
    import subprocess
    out = str(path).replace(".mp4", "_noaudio.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-an", "-c:v", "copy", out], check=True)
    return out


def post(result, caption):
    cl = instagram_login()
    if result["type"] == "video":
        media = None
        if os.environ.get("IG_TRENDING_MUSIC", "1") != "0" and not result.get("keep_audio"):
            try:
                track = _pick_track(cl)
                if track is not None:
                    print("Uploading reel with Instagram music ...")
                    media = cl.clip_upload_as_reel_with_music(_silent_copy(result["path"]), caption, track)
            except Exception as e:
                print(f"Instagram music not available ({type(e).__name__}: {e}) - posting with built-in music")
                media = None
        if media is None:
            print(f"Uploading reel {result['path']} ...")
            media = cl.clip_upload(result["path"], caption=caption, thumbnail=_thumb_path(result))
    else:
        print(f"Uploading photo {result['path']} ...")
        media = cl.photo_upload(result["path"], caption=caption)
    print(f"\nSUCCESS - published. Media ID: {media.pk}")


def _thumb_path(result):
    from pathlib import Path

    t = result.get("thumb")
    if not t:
        return None
    # Instagram wants a JPEG thumbnail; convert the PNG frame
    from PIL import Image

    jpg = Path(t).with_suffix(".jpg")
    Image.open(t).convert("RGB").save(jpg, "JPEG", quality=92)
    return jpg


SLOT_TIMES = {"morning": (8, 0), "quiz": (12, 0), "closing": (16, 0), "reel": (20, 0), "quote": (21, 0)}   # IST: the exact minute each post should go live


def wait_for_slot_time(slot):
    """Scheduled runs prepare the post early, then wait here so it goes live at the exact time. Manual test runs never wait."""
    if os.environ.get("WAIT_FOR_SLOT") != "1" or slot not in SLOT_TIMES:
        return
    import time as _t
    h, mi = SLOT_TIMES[slot]
    now = get_ist_now()
    target = now.replace(hour=h, minute=mi, second=0, microsecond=0) - __import__("datetime").timedelta(seconds=45)   # upload takes ~45 s
    secs = (target - now).total_seconds()
    if secs <= 0:
        print(f"Slot time {h:02d}:{mi:02d} IST already passed - posting now.", flush=True)
        return
    if secs > 50 * 60:
        print("Slot time is more than 50 minutes away - posting now.", flush=True)
        return
    print(f"Post is ready. Waiting {secs/60:.1f} minutes so it goes live at {h:02d}:{mi:02d} IST...", flush=True)
    _t.sleep(secs)


def _preview(slot, w, d, eng):
    import shutil
    if w == "morning":
        from explain_morning import render_morning; r = render_morning(d, engine=eng)
    elif w == "closing" and os.environ.get("SKIT_CLOSING", "1") != "0":
        from skit_reel import render_skit; r = render_skit(get_ist_now().date(), engine=eng)
    elif w == "closing":
        from explain_more import render_closing; r = render_closing(d, engine=eng)
    elif w == "quiz":
        from content_engine import TRADING_QUIZZES
        if os.environ.get("QUIZ_STORY", "1") != "0":
            from quiz_reel import render_quiz_story; r = render_quiz_story(d, TRADING_QUIZZES[0], day=get_ist_now().date(), engine=eng)
        else:
            from explain_more import render_quiz; r = render_quiz(d, TRADING_QUIZZES[0], engine=eng)
    elif w == "quote":
        from explain_more import render_quote; from quotes_daily import today_script
        r = render_quote(d, today_script(get_ist_now().date()), engine=eng)
    elif w.startswith("series_"):
        from explain_more import render_series; from series_nifty50 import SERIES
        sc = dict(SERIES["RELIANCE"][int(w[7:]) - 1]); sc.update(label="NIFTY 50 · WEEK 1", subtitle=f"Reliance · Day {w[7:]} of 7"); r = render_series(d, sc, engine=eng)
    else:
        from explain_more import render_lesson; r = render_lesson(d, "RELIANCE EXPLAINED" if w == "reel" else "BREAKOUT OR TRAP?", engine=eng)
    shutil.copy(r["path"], os.path.join("generated", f"{slot}.mp4"))
    return r


def _run_quote(now, dry_run, demo):
    """9 PM trading quote reel (hook -> quote + author -> explanation -> takeaway). Uses the Gemini voice like the other reels."""
    from data_fetcher import _demo_data
    from explain_more import render_quote
    from quotes_daily import today_script
    sc = today_script(now.date())
    print(f"Trading quote today: {sc['subtitle']} - {sc['topic']}")
    eng = os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto")
    try:
        result = render_quote(_demo_data(), sc, engine=eng)
    except Exception as e:
        print(f"\nSKIPPED - quote reel failed ({type(e).__name__}: {e}). Nothing was posted.")
        sys.exit(3)
    caption = result.get("caption") or sc["caption"]
    with open(os.path.join("generated", "quote_caption.txt"), "w", encoding="utf-8") as f:
        f.write(caption)
    print(f"Rendered {result['type']}: {result['path']}")
    has_creds = os.environ.get("IG_SESSIONID") or (os.environ.get("IG_USERNAME") and os.environ.get("IG_PASSWORD"))
    if demo or dry_run or not has_creds:
        print(f"\nDRY RUN - not posting.\n--- Caption ---\n{caption}")
        return
    wait_for_slot_time("quote")
    try:
        post(result, caption)
    except Exception as e:
        print(f"\nERROR during Instagram upload: {e}")
        low = str(e).lower() + " " + repr(e).lower()
        if any(k in low for k in ("429", "too many requests", "wait a few minutes", "feedback_required", "limit how often", "try again later")):
            with open("igblock.txt", "w") as bf:
                bf.write("Instagram rate limit\n")
            print("Instagram is limiting the account. Stopping for today - the bot will NOT retry until tomorrow.")
        sys.exit(1)


def _run_skit(now, dry_run, demo):
    """4 PM story-skit reel ('If Trading Mistakes Were Real Life'): no market data needed, Gemini voice narrates."""
    from skit_reel import render_skit, today_skit
    sk = today_skit(now.date()); print(f"4 PM skit today: {sk['name']}")
    eng = os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto")
    try:
        result = render_skit(now.date(), engine=eng)
    except Exception as e:
        print(f"\nSKIPPED - skit reel failed ({type(e).__name__}: {e}).")
        return False
    caption = result.get("caption") or sk["caption"]
    with open(os.path.join("generated", "closing_caption.txt"), "w", encoding="utf-8") as f:
        f.write(caption)
    print(f"Rendered {result['type']}: {result['path']}")
    has_creds = os.environ.get("IG_SESSIONID") or (os.environ.get("IG_USERNAME") and os.environ.get("IG_PASSWORD"))
    if demo or dry_run or not has_creds:
        print(f"\nDRY RUN - not posting.\n--- Caption ---\n{caption}")
        return True
    wait_for_slot_time("closing")
    try:
        post(result, caption)
    except Exception as e:
        print(f"\nERROR during Instagram upload: {e}")
        low = str(e).lower() + " " + repr(e).lower()
        if any(k in low for k in ("429", "too many requests", "wait a few minutes", "feedback_required", "limit how often", "try again later")):
            with open("igblock.txt", "w") as bf:
                bf.write("Instagram rate limit\n")
            print("Instagram is limiting the account. Stopping for today - the bot will NOT retry until tomorrow.")
        sys.exit(1)
    return True


def run(slot, dry_run=False, demo=False):
    os.makedirs("generated", exist_ok=True)      # the new animated reels do not create it, the old renderers did
    if slot == "voicetest_sarvam":   # a few Sarvam Hindi voices to compare (costs about Rs 1 per voice of your free credits). Never posts.
        import narrated_reel as N
        os.makedirs("generated", exist_ok=True)
        for spk in [x.strip() for x in os.environ.get("SARVAM_TEST_SPEAKERS", "priya,ritu,shubh,aditya").split(",") if x.strip()]:
            os.environ["SARVAM_SPEAKER"] = spk
            N.build(os.path.join("generated", f"voicetest_sarvam_{spk}.mp4"), engine="sarvam")
        return
    if slot == "voicetest_kokoro":   # free fast English voice (Kokoro): 4 voices to compare. Never posts.
        import narrated_reel as N
        from edu_scripts import SCRIPTS_EN
        os.makedirs("generated", exist_ok=True)
        sc = dict(SCRIPTS_EN["SUPPORT IS A ZONE, NOT A LINE"])
        for v in ("af_heart", "af_bella", "am_michael", "am_fenrir"):
            os.environ["KOKORO_VOICE_EN"] = v
            N.build(os.path.join("generated", f"voicetest_kokoro_{v}.mp4"), engine="kokoro", script=sc)
        return
    if slot == "preview_3d":
        from preview_3d import render_3d_preview
        return render_3d_preview()
    if slot.startswith("preview_"):   # new-format reel with SAMPLE numbers and the Gemini voice (1 request each; falls back to Edge). Never posts.
        import shutil
        from data_fetcher import _demo_data
        os.makedirs("generated", exist_ok=True)
        d = _demo_data(); w = slot[len("preview_"):]; eng = os.environ.get("PREVIEW_VOICE", "auto")
        class _Tee:      # also keep everything printed in generated/preview_log.txt, so it can be read from the downloaded artifact
            def __init__(s, f): s.f, s.o = f, sys.stdout
            def write(s, t): s.o.write(t); s.f.write(t); s.f.flush()
            def flush(s): s.o.flush()
        _lf = open(os.path.join("generated", "preview_log.txt"), "w", encoding="utf-8"); sys.stdout = _Tee(_lf)
        try:
            return _preview(slot, w, d, eng)
        finally:
            sys.stdout = sys.stdout.o; _lf.close()
    if slot == "voicetest_gemini":   # Gemini (Google AI Studio) Hindi voice on the morning reel, with demo numbers. Never posts. Uses ~8 of the ~10 free daily requests.
        import shutil
        from data_fetcher import _demo_data
        from explain_morning import render_morning
        os.makedirs("generated", exist_ok=True)
        r = render_morning(_demo_data(), engine="auto")
        shutil.copy(r["path"], os.path.join("generated", "voicetest_gemini.mp4"))
        return
    if slot == "voicetest_indicf5":   # free open-source Hindi voice (IndicF5) test. Never posts.
        import narrated_reel as N
        os.makedirs("generated", exist_ok=True)
        N.build(os.path.join("generated", "voicetest_indicf5.mp4"), engine="indicf5")
        return
    if slot == "voicetest_parler":   # free open-source Hindi voice test (slow: ~10-25 min). Never posts.
        import narrated_reel as N
        os.makedirs("generated", exist_ok=True)
        N.build(os.path.join("generated", "voicetest_parler.mp4"), engine="parler")
        return
    if slot == "voicetest":      # builds the narrated Hindi reel only (never posts) - for checking the voice
        import narrated_reel as N
        os.makedirs("generated", exist_ok=True)
        if N.google_configured():    # Google Chirp 3 HD Hindi - female and male, to compare
            for name, voice in (("female", "hi-IN-Chirp3-HD-Aoede"), ("male", "hi-IN-Chirp3-HD-Charon")):
                os.environ["GOOGLE_TTS_VOICE"] = voice
                N.build(os.path.join("generated", f"voicetest_google_{name}.mp4"), engine="google")
            return
        if N.eleven_configured():    # test the ElevenLabs voice once (uses ~400 of your free characters)
            N.build(os.path.join("generated", "voicetest_elevenlabs.mp4"), engine="eleven")
            return
        for name, voice in (("swara_female", "hi-IN-SwaraNeural"), ("madhur_male", "hi-IN-MadhurNeural")):
            N.VOICE = voice          # free Microsoft voices, so you can compare and choose
            N.build(os.path.join("generated", f"voicetest_{name}.mp4"), engine="auto")
        return
    now = get_ist_now()
    print(f"[{now.strftime('%Y-%m-%d %H:%M:%S IST')}] slot={slot} demo={demo} dry_run={dry_run}")

    if slot == "quote":      # 9 PM trading-quote reel: no market data needed
        return _run_quote(now, dry_run, demo)

    is_open, reason = is_market_open_today(now)
    print(f"Market: {'OPEN' if is_open else 'CLOSED'} ({reason})")

    if slot == "closing" and os.environ.get("SKIT_CLOSING", "1") != "0" and (is_open or demo):    # new 4 PM story skit; if it fails the old market-wrap reel below is used
        if _run_skit(now, dry_run, demo):
            return
        print("Falling back to the market-wrap closing reel.")

    if slot == "closing" and not is_open and not demo:
        print(f"\nSKIPPED - the market is closed today ({reason}), so there is no post-market report. Nothing was posted.")
        return

    # Only the two market-data slots need live numbers, and only on trading days
    needs_data = slot in ("morning", "closing") and is_open
    closed_reel = slot == "morning" and not is_open     # weekend / holiday: animated Week-in-Review / Week-Ahead reel
    try:
        if closed_reel:
            try:
                data = fetch_live_market_data(demo=demo, slot="weekend")
                data["weekend_ok"] = True
            except DataUnavailable as e:
                print(f"  Closed-day reel data unavailable ({e}) - using the simple checklist card instead.")
                data = fetch_live_market_data(demo=True)
                data["weekend_ok"] = False
        else:
            data = fetch_live_market_data(demo=demo, slot=slot if needs_data else None) if (needs_data or demo) \
                else fetch_live_market_data(demo=True)
    except DataUnavailable as e:
        print(f"\nABORTED - market data unavailable: {e}\nNothing was posted.")
        sys.exit(2)

    if needs_data and not demo:       # NSE's own numbers first (falls back to the normal source if NSE is blocked)
        try:
            from nse_levels import apply_nse
            data = apply_nse(data)
        except Exception as e:
            print(f"NSE step skipped ({type(e).__name__}: {e})")

    content = get_slot_content(slot, data)
    print(f"Content: [{content.get('tag')}] {content.get('title')}")

    result = None
    if slot == "reel":       # 8 PM: Hindi narrated lesson (voice + subtitles + music)
        try:
            from narrated_reel import QuotaExceeded, eleven_configured, render_edu
            try:
                import datetime as _dt
                from company_scripts import pick
                if os.environ.get("COMPANY_REELS", "1") == "1":
                    _t = pick(_dt.datetime.now(_dt.timezone(_dt.timedelta(hours=5, minutes=30))).date())
                    if _t:
                        content["lesson"] = dict(content.get("lesson") or {}, title=_t)
                        print(f"Company explainer today: {_t}")
            except Exception as e:
                print(f"Company pick skipped ({type(e).__name__}: {e})")
            _eng = os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto")
            if os.environ.get("SERIES_NIFTY50", "1") != "0":      # Nifty 50 series: 1 company a week, a new topic each day
                try:
                    import datetime as _d2
                    from series_nifty50 import today_script
                    _sc = today_script(_d2.datetime.now(_d2.timezone(_d2.timedelta(hours=5, minutes=30))).date())
                    if _sc:
                        from explain_more import render_series
                        print(f"Nifty 50 series: {_sc['company']} - {_sc['topic']}")
                        result = render_series(data, _sc, engine=_eng); content["caption"] = result.get("caption") or content.get("caption")
                except Exception as e:
                    print(f"Nifty 50 series reel failed ({type(e).__name__}: {e}) - using the normal 8 PM reel")
                    result = None
            if result is None and os.environ.get("XPLAIN_ALL", "1") != "0":
                try:
                    from explain_more import render_lesson
                    result = render_lesson(data, content["lesson"]["title"], engine=_eng)
                    if result.get("caption"): content["caption"] = result["caption"]
                except Exception as e:
                    print(f"Animated 8 PM reel failed ({type(e).__name__}: {e}) - using the standard narrated reel")
                    result = None
            if result is None:
                result, hindi_caption = render_edu(content["lesson"]["title"], engine=_eng)
                content["caption"] = hindi_caption
        except QuotaExceeded as e:
            print(f"\nSKIPPED today's educational reel - ElevenLabs free characters are used up ({e}).\n"
                  "Nothing was posted. The quota resets next month, or upgrade the plan to continue.")
            return
        except Exception as e:
            if eleven_configured() or os.environ.get("FORCE_VOICE"):   # ElevenLabs-only mode / forced voice test: a temporary error must not produce a weaker-voice reel
                print(f"\nSKIPPED - narrated reel failed ({type(e).__name__}: {e}). Nothing was posted.")
                sys.exit(3)
            print(f"Narrated reel failed ({type(e).__name__}: {e}) - using the simple reel instead")
            result = None
    if closed_reel and os.environ.get("XPLAIN_WEEKEND", "1") == "1":      # Saturday / Sunday / holiday: animated Hinglish Week in Review / Week Ahead
        try:
            import explain_more as EM
            wd = now.weekday(); kind = "sat" if wd == 5 else ("sun" if wd == 6 else "hol")
            result = EM.render_weekend(data, kind, engine=os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto"))
            if result.get("caption"): content["caption"] = result["caption"]
            result["own_hook"] = True
        except Exception as e:
            print(f"Animated weekend reel failed ({type(e).__name__}: {e}) - using the standard weekend card")
            result = None
    if slot == "morning" and not closed_reel and os.environ.get("XPLAIN_MORNING", "1") == "1":
        try:
            from explain_morning import render_morning
            result = render_morning(data, engine=os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto"))
        except Exception as e:
            print(f"Explained morning reel failed ({type(e).__name__}: {e}) - using the standard morning reel")
            result = None
    if slot in ("closing", "quiz") and not closed_reel and os.environ.get("XPLAIN_ALL", "1") != "0":
        try:
            import explain_more as EM
            _eng = os.environ.get("FORCE_VOICE", "").strip() or ("silent" if demo else "auto")
            if slot == "quiz" and os.environ.get("QUIZ_STORY", "1") != "0":
                try:
                    from quiz_reel import render_quiz_story
                    result = render_quiz_story(data, content["quiz"], day=get_ist_now().date(), engine=_eng)
                except Exception as e:
                    print(f"Animated quiz game reel failed ({type(e).__name__}: {e}) - using the previous quiz reel")
                    result = None
            if result is None:
                result = EM.render_closing(data, engine=_eng) if slot == "closing" else EM.render_quiz(data, content["quiz"], engine=_eng)
        except Exception as e:
            print(f"Animated {slot} reel failed ({type(e).__name__}: {e}) - using the standard reel")
            result = None
    if result is None:
        result = render_slot(slot, data, content)
    try:
        if result.get("own_hook"): raise RuntimeError("animated reel has its own title scene")
        if slot == "reel" and os.environ.get("HOOK_REEL", "0") != "1": raise RuntimeError("8 PM reel starts directly (no hook card)")
        from hook_engine import add_hook
        result = add_hook(slot, data, content, result)     # 2-second hook card in front of the reel + cover image
    except Exception as e:
        print(f"Hook skipped ({type(e).__name__}: {e})")
    try:
        from caption_polish import polish
        content["caption"] = polish(slot, content["caption"])      # short body, one question, max 8 hashtags
    except Exception as e:
        print(f"Caption polish skipped ({type(e).__name__}: {e})")
    print(f"Rendered {result['type']}: {result['path']}")

    with open(os.path.join("generated", f"{slot}_caption.txt"), "w", encoding="utf-8") as f:
        f.write(content["caption"])

    has_creds = os.environ.get("IG_SESSIONID") or (os.environ.get("IG_USERNAME") and os.environ.get("IG_PASSWORD"))
    if demo or dry_run or not has_creds:
        why = "demo data" if demo else "--dry-run" if dry_run else "no Instagram credentials"
        print(f"\nDRY RUN ({why}) - not posting.\n--- Caption ---\n{content['caption']}")
        return

    wait_for_slot_time(slot)
    try:
        post(result, content["caption"])
    except Exception as e:
        print(f"\nERROR during Instagram upload: {e}")
        low = str(e).lower() + " " + repr(e).lower()
        if any(k in low for k in ("429", "too many requests", "wait a few minutes", "feedback_required", "limit how often", "try again later")):
            with open("igblock.txt", "w") as bf:                  # tells the workflow: no more tries today
                bf.write("Instagram rate limit\n")
            print("Instagram is limiting the account. Stopping for today - the bot will NOT retry until tomorrow.")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slot", choices=["morning", "quiz", "closing", "reel", "quote", "preview_quote", "preview_3d", "voicetest", "voicetest_parler", "voicetest_indicf5", "voicetest_sarvam", "voicetest_kokoro", "voicetest_gemini", "preview_morning", "preview_quiz", "preview_closing", "preview_reel", "preview_weekend_reel"] + [f"preview_series_{i}" for i in range(1, 8)], default="morning")
    parser.add_argument("--dry-run", action="store_true", help="render only, never post")
    parser.add_argument("--demo", action="store_true", help="use sample numbers (never posts)")
    args = parser.parse_args()
    run(args.slot, dry_run=args.dry_run, demo=args.demo)
