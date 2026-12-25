"""12 PM quiz reel as an animated game show: host + contestant, question board, options, countdown, reveal, short explanation board.
Voice: Gemini (one batch request). Animation is stretched to the voice (time-warp map)."""
import os, re, json, shutil, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
NOMINAL = [0, 0, 5, 13, 18, 25, 35, 40, 46]      # engine phases
SCENE_END = [5, 13, 18, 22, 24, 35, 40]           # nominal end of each voice scene

def _bullets(ex):
    """Short on-screen takeaways from quiz_explain.EXPL (first scene viz + REMEMBER checklist)."""
    viz = ex[0][2] if ex else {}
    extra, candles, lines = [], None, None
    if viz.get("type") == "cx":
        candles, lines = viz.get("candles"), viz.get("lines")
        extra = [it[0] for it in viz.get("items", [])][:3]
    else:
        for it in viz.get("items", []) or []:
            extra.append(it if isinstance(it, str) else (it[1] if len(it) > 2 and len(str(it[0])) < 3 else it[0]))
        for r in viz.get("rows", []) or []:
            extra.append(r[0])
        extra = [e for e in extra if e][:2]
    rem = []
    if ex and len(ex) >= 3 and ex[-1][2].get("type") == "checklist":
        rem = [str(x) for x in ex[-1][2]["items"]][:3]
    b = (extra if candles else extra[:2]) + ([] if candles and extra else rem)
    if candles: b = extra[:3]
    else: b = (extra[:2] + rem)[:5]
    return candles, lines, b

def render_quiz_story(d, q, day=None, out=None, engine="auto"):
    import explain_more as EM, explain_morning as M
    from quiz_explain import explain_for
    out = out or os.path.join(HERE, "out_quiz"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/f")
    opts = [re.sub(r"^\s*[A-Da-d][\.\)]\s*", "", o) for o in q["options"]]
    ans = "ABCD".index(q["answer"].strip().upper()[0]); L = "ए बी सी डी".split()[ans]
    cap_o = " ".join(f"{'ABCD'[i]}. {o}." for i, o in enumerate(opts))
    ex = explain_for(q["question"])
    if ex:
        vA, vB = ex[0][1], ex[-1][1]; title = ex[0][0]
        candles, lines, bullets = _bullets(ex)
    else:
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", q.get("explanation", "")) if s.strip()]
        vA = " ".join(sents[:2]) or "यही सही जवाब है।"; vB = " ".join(sents[2:4]) or "याद रखिए: जवाब से ज़्यादा ज़रूरी है वजह।"
        title, candles, lines, bullets = "WHY THIS ANSWER?", None, None, sents[:3]
    from quiz_hinglish import hinglish_quiz
    hq, hopts, vq, vopts = hinglish_quiz(q["question"], opts)
    opts = hopts
    cap_o = " ".join(f"Option {'ABCD'[i]}, {o}." for i, o in enumerate(vopts))
    voice = ["Sawaal: " + vq, cap_o, "Ab sochiye. Teen. Do. Ek.", f"Sahi jawab hai option {'ABCD'[ans]}. {vopts[ans]}.",
             "Yahi sahi answer kyun hai?", "Samjhata hoon. " + vA, vB + " आपने क्या जवाब दिया? कमेंट में बताइए, और रोज़ के क्विज़ के लिए फॉलो कीजिए।"]
    q = dict(q, question=hq)
    S = [("les", v, [], "", {}) for v in voice]
    eng = EM._engine("quiz", engine)
    import narrated_reel as N
    if eng == "silent":
        res = [N.synth(r[1], i, out, "silent")[:2] for i, r in enumerate(S)]; nm = "silent"
    else:
        res, nm = M.synth_all(S, out, eng)
    # nominal scene boundaries: 7 voice scenes -> NOMINAL has 9 points (last scene's end card is extra 6 s after voice)
    nb = NOMINAL; files, starts, mp, t, prev = [], [], [[0.0, 0.0]], 0.0, 0
    for i, (p, dur) in enumerate(res):
        nl = SCENE_END[i] - prev
        sd = max(dur + 0.9, 0.6 * nl, 2.2); files.append(p); starts.append(t + 0.25); t += sd; mp.append([round(t, 3), SCENE_END[i]]); prev = SCENE_END[i]
    t += 5.5; mp.append([round(t, 3), nb[8]])
    optf, tot, acc = [], sum(len(o) + 4 for o in opts), 0
    for o in opts: optf.append(round(acc / tot * 0.9, 3)); acc += len(o) + 4
    print("quiz:", nm, "| scene s:", [round(mp[i + 1][0] - mp[i][0], 1) for i in range(len(mp) - 1)], "| total", round(t, 1))
    Dd = dict(q=dict(question=q["question"], ans=ans), opts=opts, optf=optf, expl=dict(title=title, candles=candles, lines=lines, bullets=bullets),
              map=mp, nom=nb, total=round(t, 3), date=(day or dt.date.today()).strftime("%d %b %Y"))
    html = open(os.path.join(HERE, "quiz_engine.html"), encoding="utf-8").read().replace("window.__DATA__=__DATA__;", "window.__DATA__=" + json.dumps(Dd) + ";")
    open(out + "/p.html", "w", encoding="utf-8").write(html)
    import base64
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 720, "height": 1280}); pg.on("pageerror", lambda e: print("page error:", e))
        pg.goto("file://" + out + "/p.html"); pg.wait_for_timeout(500)
        for i in range(int(t * FPS)):
            dd = pg.evaluate(f"render({i/FPS});document.getElementById('c').toDataURL('image/jpeg',.9)")
            open(f"{out}/f/{i:05d}.jpg", "wb").write(base64.b64decode(dd.split(",")[1]))
        b.close()
    mix = N.mix_audio(files, starts, t, out)
    mp4 = f"{out}/quiz_reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", out + "/f/%05d.jpg", "-i", mix, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4], check=True)
    thumb = f"{out}/cover.jpg"
    try: shutil.copy(f"{out}/f/{int(mp[4][0] * FPS) - 3:05d}.jpg", thumb)
    except Exception as e: print("cover skipped:", e); thumb = f"{out}/f/00040.jpg"
    print("DONE", mp4)
    return {"type": "video", "path": mp4, "thumb": thumb, "has_hook": True, "own_hook": True}
