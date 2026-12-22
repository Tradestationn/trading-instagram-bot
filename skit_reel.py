"""4 PM reel: a short Hinglish story skit ('If Trading Mistakes Were Real Life').
Characters and scenes are drawn in code (skit_engine.html); the Gemini voice narrates each scene and the animation is stretched to the voice.
Behavioural humour only: no stocks, no prices, no advice."""
import os, json, shutil, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

SKITS = [
    dict(id="mithai", name="Mithai Pehle Baant Di",
         voice=["आज की कहानी: राजू के घर चावल अभी चढ़े ही हैं, लेकिन राजू को लगता है कि चावल तो बन ही गए।",
                "वो मिठाई का डिब्बा खोलकर पड़ोसी को बाँटने लगता है। अभी सीटी भी नहीं बजी, और जश्न शुरू।",
                "तभी cooker से धुआँ उठा, और चावल जल गए। माँ ने माथा पकड़ लिया।",
                "राजू ने सीखा: जश्न से पहले चावल का पकना ज़रूरी है।",
                "ट्रेड बंद होने से पहले जश्न मनाना, सीटी से पहले मिठाई बाँटने जैसा है। पूरा होने दो, फिर celebrate करो। ये सिर्फ़ educational है, investment advice नहीं।"],
         caption="Trade band hone se pehle jashn = seeti se pehle mithai 🍬😅\n\nPoora hone do, phir celebrate karo.\n\n📌 Save karo  |  📤 Us dost ko bhejo jo roz yehi galti karta hai\n\nEducational only · Not investment advice.\n\n#tradingmemes #stockmarketindia #tradersofindia #tradingpsychology #risk #nifty #tradestationn"),
    dict(id="brake", name="Bina Brake Ki Scooter",
         voice=["आज की कहानी: राजू की नई scooter। बस एक दिक्कत है: इसमें brake है ही नहीं।",
                "राजू की स्पीड बढ़ती गई, और तभी सामने गाय आ गई।",
                "राजू चिल्लाया, brake कहाँ है? और फिर धड़ाम! सीधा भूसे के ढेर में।",
                "दोस्त बोला, मैंने कहा था ना, पहले brake लगवा ले।",
                "बिना stop-loss के trade करना, बिना brake की scooter चलाने जैसा है। पहले brake, फिर speed। ये सिर्फ़ educational है, investment advice नहीं।"],
         caption="Bina stop-loss ka trade = bina brake ki scooter 🛵💥\n\nPehle brake, phir speed.\n\n📌 Save karo  |  📤 Us dost ko bhejo jo roz yehi galti karta hai\n\nEducational only · Not investment advice.\n\n#tradingmemes #stockmarketindia #tradersofindia #tradingpsychology #stoploss #nifty #tradestationn"),
    dict(id="salt", name="WhatsApp Wali Recipe",
         voice=["आज की कहानी: राजू को WhatsApp पर दाल की एक forwarded recipe मिली, जिसमें लिखा था, एक चम्मच नमक, guaranteed taste।",
                "राजू ने सोचा, थोड़ा और डालता हूँ, guarantee है ना। और पूरा पैकेट पलट दिया।",
                "माँ ने चखा, और बोलीं, ये दाल है या समुंदर?",
                "राजू समझ गया: forward पर भरोसा किया, अपना test नहीं किया।",
                "सिर्फ़ tip देखकर trade लेना, forward वाली recipe बनाने जैसा है। अपनी रिसर्च, अपना test। ये सिर्फ़ educational है, investment advice नहीं।"],
         caption="Tip dekh ke trade lena = WhatsApp forward wali dal 🧂😂\n\nApna research, apna test.\n\n📌 Save karo  |  📤 Us dost ko bhejo jo roz yehi galti karta hai\n\nEducational only · Not investment advice.\n\n#tradingmemes #stockmarketindia #tradersofindia #tradingpsychology #research #nifty #tradestationn"),
    dict(id="coins", name="Phati Jeb Me Aur Sikke",
         voice=["आज की कहानी: राजू की जेब में एक छेद है, पर उसे इसकी खबर नहीं।",
                "सिक्के गिरते रहे, और राजू बोला, और डाल देता हूँ, शायद रुक जाएँ।",
                "दोस्त ने कहा, पहले जेब सिलवा ले भाई।",
                "राजू बोला, अरे, छेद तो यहाँ है। पहले वजह देखनी चाहिए थी।",
                "घाटे वाले trade में और पैसा डालना, फटी जेब में और सिक्के डालने जैसा है। पहले वजह देखो। ये सिर्फ़ educational है, investment advice नहीं।"],
         caption="Ghate wale trade me aur paisa daalna = phati jeb me aur sikke 🪙😅\n\nPehle wajah dekho, phir paisa.\n\n📌 Save karo  |  📤 Us dost ko bhejo jo roz yehi galti karta hai\n\nEducational only · Not investment advice.\n\n#tradingmemes #stockmarketindia #tradersofindia #tradingpsychology #riskmanagement #nifty #tradestationn"),
    dict(id="roti", name="Jali Roti, Tawe Ka Dosh",
         voice=["आज की कहानी: रोटी तवे पर है, और राजू फ़ोन में बिज़ी है।",
                "धुआँ उठा, और रोटी जल गई।",
                "राजू बोला, तवा ही खराब है! गैस वाले की गलती है! माँ बोलीं, flame तूने ही तेज़ की थी।",
                "बहाने से रोटी नहीं बचती। अपनी गलती देखनी पड़ती है।",
                "नुकसान के बाद operator या news को दोष देना, जली रोटी पर तवे को दोष देने जैसा है। अपना plan check करो। ये सिर्फ़ educational है, investment advice नहीं।"],
         caption="Loss ke baad operator ko dosh dena = jali roti pe tawe ko dosh 🫓😂\n\nApna plan check karo.\n\n📌 Save karo  |  📤 Us dost ko bhejo jo roz yehi galti karta hai\n\nEducational only · Not investment advice.\n\n#tradingmemes #stockmarketindia #tradersofindia #tradingpsychology #discipline #nifty #tradestationn"),
]

try:
    import skit_more
    SKITS += skit_more.MORE
except Exception as e:
    print('extra skits not loaded:', e)

def today_skit(day=None):
    day = day or dt.date.today()
    return SKITS[day.toordinal() % len(SKITS)]

def render_skit(day=None, skit_id=None, out=None, engine="auto"):
    import explain_more as EM, explain_morning as M
    sk = next((s for s in SKITS if s["id"] == skit_id), None) if skit_id else today_skit(day)
    out = out or os.path.join(HERE, "out_skit"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/f")
    nominal = [0, 9, 16, 22, 26.8, 32]
    S = [("les", v, [], "", {}) for v in sk["voice"]]
    eng = EM._engine("skit", engine)
    import narrated_reel as N
    if eng == "silent":
        res = [N.synth(r[1], i, out, "silent")[:2] for i, r in enumerate(S)]; nm = "silent"
    else:
        res, nm = M.synth_all(S, out, eng)
    files, starts, mp, t = [], [], [[0.0, 0.0]], 0.0
    for i, (p, dur) in enumerate(res):
        nl = nominal[i + 1] - nominal[i]
        sd = max(dur + 0.9, 0.6 * nl, 2.5); files.append(p); starts.append(t + 0.25)
        t += sd; mp.append([round(t, 3), nominal[i + 1]])
    print("skit:", sk["id"], "| voice:", nm, "| scene seconds:", [round(mp[i + 1][0] - mp[i][0], 1) for i in range(len(res))], "| total", round(t, 1))
    day_ = day or dt.date.today()
    D = dict(skit=sk["id"], cfg=sk.get("cfg"), map=mp, nom=nominal, total=round(t, 3), date=day_.strftime("%d %b %Y"))
    html = open(os.path.join(HERE, "skit_engine.html"), encoding="utf-8").read().replace("window.__DATA__=__DATA__;", "window.__DATA__=" + json.dumps(D) + ";")
    open(out + "/p.html", "w", encoding="utf-8").write(html)
    import base64
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 720, "height": 1280}); pg.on("pageerror", lambda e: print("page error:", e))
        pg.goto("file://" + out + "/p.html"); pg.wait_for_timeout(500)
        for i in range(int(t * FPS)):
            d = pg.evaluate(f"render({i/FPS});document.getElementById('c').toDataURL('image/jpeg',.9)")
            open(f"{out}/f/{i:05d}.jpg", "wb").write(base64.b64decode(d.split(",")[1]))
        b.close()
    mix = N.mix_audio(files, starts, t, out)
    mp4 = f"{out}/skit_reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", out + "/f/%05d.jpg", "-i", mix, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4], check=True)
    thumb = f"{out}/cover.jpg"
    try: shutil.copy(f"{out}/f/{min(int(mp[2][0] * FPS) - 3, int(t * FPS) - 1):05d}.jpg", thumb)
    except Exception as e: print("cover skipped:", e); thumb = f"{out}/f/00040.jpg"
    print("DONE", mp4)
    return {"type": "video", "path": mp4, "thumb": thumb, "caption": sk["caption"], "has_hook": True}
