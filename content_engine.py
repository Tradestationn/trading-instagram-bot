"""
Trading Content Generation Engine
Builds the copy (caption, hashtags, card text) for the 4 daily slots from the SAME data that the
cards are rendered from, so caption and graphic never disagree.

Quiz and lesson banks rotate by calendar day (deterministic: the 12:00 quiz caption and the
quiz graphic always match, and nothing repeats until the whole bank has been used).
"""

from market_calendar import closed_kind, get_ist_now, is_market_open_today

DISCLAIMER = "Educational purposes only. Not SEBI-registered investment advice."
MAX_CAPTION = 2200  # Instagram's hard limit

# --------------------------------------------------------------------------- 12:00 PM quiz bank
# "options" are the 4 answer texts (A-D in order); "answer" is the correct letter.
TRADING_QUIZZES = [
    {"question": "Which candlestick signals a bearish reversal when it forms at a resistance zone?",
     "options": ["Bullish Engulfing", "Shooting Star", "Doji at support", "Hammer at mid-range"],
     "answer": "B",
     "explanation": "A Shooting Star has a long upper wick: buyers pushed price up but sellers rejected it and closed it near the low."},
    {"question": "Which pattern signals a potential bullish reversal after a downtrend?",
     "options": ["Bearish Engulfing", "Hammer", "Evening Star", "Shooting Star"],
     "answer": "B",
     "explanation": "A Hammer has a long lower shadow (about 2x the body) at the end of a fall, showing buyers rejected the lower prices."},
    {"question": "What is the commonly recommended maximum capital risk on a single trade?",
     "options": ["1% to 2% of capital", "10% of capital", "25% of capital", "As much as margin allows"],
     "answer": "A",
     "explanation": "Risking 1-2% per trade means even a string of 10 losses leaves most of your capital intact."},
    {"question": "In options, what does the Greek 'Theta' measure?",
     "options": ["Change vs spot price", "Time decay of premium", "Sensitivity to volatility", "Interest rate impact"],
     "answer": "B",
     "explanation": "Theta is the daily erosion of an option's time value as expiry nears. Option buyers fight it; sellers collect it."},
    {"question": "Price breaks above a major resistance on very LOW volume. What does it usually suggest?",
     "options": ["Strong institutional buying", "A likely false breakout (trap)", "A guaranteed rally", "Nothing at all"],
     "answer": "B",
     "explanation": "Real breakouts need expanding volume. Low-volume breakouts often fail and turn into bull traps."},
    {"question": "Capital ₹2,00,000, risk 1% per trade, entry ₹500, stop-loss ₹490. How many shares can you buy?",
     "options": ["100", "200", "400", "20"],
     "answer": "B",
     "explanation": "Risk = ₹2,000. Risk per share = ₹10. Quantity = 2,000 / 10 = 200 shares."},
    {"question": "At a 1:3 risk-reward ratio, what win rate do you need just to break even (ignoring costs)?",
     "options": ["25%", "50%", "75%", "33%"],
     "answer": "A",
     "explanation": "Break-even win rate = 1 / (1 + reward/risk) = 1 / 4 = 25%. Brokerage and taxes push the real number slightly higher."},
    {"question": "RSI reads 78 on a strongly trending stock. What is the best reading?",
     "options": ["Automatic sell signal", "Overbought; strong trends can stay overbought", "Price must fall tomorrow", "RSI is broken"],
     "answer": "B",
     "explanation": "Above 70 is overbought, but in a strong trend RSI can stay high for a long time. Use it with price structure, not alone."},
    {"question": "India VIX rises sharply. What does it generally tell you?",
     "options": ["Market expects bigger swings", "Market expects calm", "Nifty must rise", "Option premiums will fall"],
     "answer": "A",
     "explanation": "VIX measures expected volatility from option prices. Higher VIX means larger expected moves and richer option premiums."},
    {"question": "A stock gaps up at the open on high volume, then holds above the gap. This is commonly read as:",
     "options": ["Weak, sell immediately", "Strength: buyers defending the gap", "Meaningless noise", "A guaranteed reversal"],
     "answer": "B",
     "explanation": "A gap that holds shows buyers absorbing supply. A gap that fills quickly is the warning sign instead."},
]

# --------------------------------------------------------------------------- 8:00 PM lesson bank
EDU_LESSONS = [
    {"title": "THE 1:3 RISK-REWARD FORMULA", "subtitle": "Pro Trader Blueprint",
     "tips": [("Decide the stop-loss first", "Fix your exit before you enter. If you can't place a logical stop, there is no trade."),
              ("Aim for at least 1:2", "If your stop is 40 points away, your target should be 80+ points away. Skip trades that don't pay."),
              ("Win rate is overrated", "At 1:3 you only need 25% winners to break even before costs. Protect the ratio, not your ego.")],
     "takeaway": "At 1:3, winning just 4 of 10 trades still nets +6R (12R gained, 6R lost).",
     "hook": "You don't need to be right most of the time to make money 👇"},
    {"title": "POSITION SIZING 101", "subtitle": "Survive First, Profit Later",
     "tips": [("Risk 1% per trade", "On ₹2,00,000 capital that is ₹2,000 maximum loss per trade, no matter how 'sure' you feel."),
              ("Size from the stop", "Quantity = risk in ₹ ÷ (entry − stop-loss). Wider stop means fewer shares, not more risk."),
              ("Cap your daily loss", "Hit 2-3% down for the day? Stop trading. Tomorrow's market will still be there.")],
     "takeaway": "Most accounts are blown by oversized positions, not bad setups.",
     "hook": "This one formula decides whether you survive your first year 👇"},
    {"title": "SUPPORT IS A ZONE, NOT A LINE", "subtitle": "Stop Getting Stopped Out",
     "tips": [("Draw zones, not thin lines", "Mark a 20-30 point band around key swing highs and lows; price rarely reverses at one exact tick."),
              ("Count the touches", "1st touch creates the level, 2nd validates it, 3rd is often where the best entry appears, or the level breaks."),
              ("Wait for confirmation", "Enter after a rejection candle with volume, not because price merely touched your line.")],
     "takeaway": "Trade the reaction at the zone, not the prediction before it.",
     "hook": "Why your stop-loss keeps getting hit right before the move 👇"},
    {"title": "STOP REVENGE TRADING", "subtitle": "Trading Psychology",
     "tips": [("Set a 2-loss rule", "Two losses in a row? Close the terminal for 30 minutes. Walk away before you 'win it back'."),
              ("Write down every trade", "Journal entry, stop, target and your mood. Patterns in your mistakes show up fast."),
              ("Process over P&L", "Judge each trade by whether you followed your plan, not by whether it made money.")],
     "takeaway": "The market doesn't owe you your losses back.",
     "hook": "The fastest way to blow an account has nothing to do with charts 👇"},
    {"title": "STOP LOSS HUNT: REAL LIFE VS CHART", "subtitle": "Real Life vs Real Chart",
     "tips": [("Spot the retail SL cluster", "Big players know most traders place stops right below obvious support."),
              ("Watch the sweep wick", "A sharp wick dips below support to trigger stops and collect liquidity."),
              ("Enter on the reclaim", "Wait for a strong green close back above support with volume.")],
     "takeaway": "Wait for the SL sweep + green reclaim candle before entering.",
     "hook": "Why your stop-loss gets hit right before the market shoots up 👇"},
    {"title": "BREAKOUT OR TRAP?", "subtitle": "Volume Tells the Truth",
     "tips": [("Check the volume", "A real breakout comes with volume well above recent average. Weak volume means weak conviction."),
              ("Look for the retest", "Strong breakouts often return to the broken level and hold it. That retest is a lower-risk entry."),
              ("Mind the close", "A candle that pokes above resistance but closes back below it is a warning, not a signal.")],
     "takeaway": "A breakout without volume is just a rumour.",
     "hook": "How to tell a real breakout from a bull trap 👇"},
]

# --------------------------------------------------------------------------- weekend / holiday
CLOSED_DAY_LESSONS = [
    {"title": "The Golden Rule of Position Sizing",
     "points": [
         {"header": "Account Risk", "detail": "Never risk more than 1-2% of capital on one trade."},
         {"header": "Stop-Loss Math", "detail": "Quantity = risk in ₹ ÷ (entry price − stop-loss price)."},
         {"header": "Emotional Control", "detail": "Right-sized positions stop market swings causing panic."},
         {"header": "Survival First", "detail": "Capital preservation is job #1. Profits follow."}],
     "caption": "Most traders blow accounts through poor position sizing, not bad setups.\n\nThis is the formula to run before you hit buy. Save it 📌"},
    {"title": "3 Signs of a High-Probability Setup",
     "points": [
         {"header": "Higher Timeframe Agrees", "detail": "Take 15-min entries only in the direction of the daily trend."},
         {"header": "Confluence", "detail": "Key zone + 20 EMA + a Fibonacci level meeting together."},
         {"header": "Clear Invalidation", "detail": "A precise price where the idea is proven wrong."},
         {"header": "Minimum 1:2 R:R", "detail": "Never risk 100 points to make 50."}],
     "caption": "Stop taking random trades! Check for these confluence factors before every entry.\n\nWhich indicator do you trust most? Tell us below 👇"},
]


def _rotate(bank, now):
    return bank[now.toordinal() % len(bank)]


def _finish(caption, hashtags):
    tail = f"\n\n{hashtags}\n\n*{DISCLAIMER}*"
    body = caption.strip()
    if len(body) + len(tail) > MAX_CAPTION:
        body = body[: MAX_CAPTION - len(tail) - 1].rstrip() + "…"
    return body + tail


def get_slot_content(slot_name, data):
    """
    Returns a dict:
      mode        "template" (HTML card/video) or "card" (Pillow text card, used on closed days)
      tag/title/subtitle/bullet_points   used by the Pillow card
      caption, hashtags
      quiz / lesson                      the exact items the graphic must use
    """
    now = get_ist_now()
    is_open, reason = is_market_open_today(now)
    date_str = now.strftime("%d %b %Y")
    out = {"mode": "template", "quiz": None, "lesson": None}

    # ------------------------------------------------------------------ 09:00 morning
    if slot_name == "morning":
        hashtags = "#Nifty50 #BankNifty #StockMarketIndia #IndianShareMarket #NSE #PriceAction #IntradayTrading"
        if is_open:
            nl, bl = data["nifty_levels"], data["banknifty_levels"]
            g = data["gift_nifty"]
            out.update(tag="PRE-MARKET OUTLOOK", title="Nifty & Bank Nifty Setup",
                       subtitle=f"Key levels for {date_str}")
            lines = [f"🚨 MORNING MARKET OUTLOOK | {date_str}", "",
                     f"📊 Nifty 50 (prev close {data['nifty']['price']}, {data['nifty']['pct']})",
                     f"   Support: {nl['s1']} / {nl['s2']}  |  Resistance: {nl['r1']} / {nl['r2']}",
                     f"🏦 Bank Nifty (prev close {data['banknifty']['price']}, {data['banknifty']['pct']})",
                     f"   Support: {bl['s1']} / {bl['s2']}  |  Resistance: {bl['r1']} / {bl['r2']}",
                     f"😨 India VIX: {data['vix']['price']} ({data['vix']['pct']})"]
            if g["price"] != "—":
                lines.append(f"🌍 {g.get('title', 'Gift Nifty').split(' –')[0]}: {g['price']} ({g['change']}) → {g['bias']}")
            cues = data.get("global_cues") or []
            if cues:
                lines.append("🌍 Global cues: " + ", ".join(f"{c['name'].rstrip(':')} {c['val']}" for c in cues))
            ws_ = data.get("watch_sectors") or []
            if ws_:
                lines.append("🎯 Sectors to watch: " + ", ".join(f"{x['name'].title()} ({x['why'].split(' ', 2)[0].lower()})" for x in ws_))
            wk_ = data.get("watch_stocks") or []
            if wk_:
                lines.append("🔍 Stocks to watch: " + ", ".join(x["name"] for x in wk_))
            lines += ["", f"🟢 Bullish above {nl['r1']}   🔴 Bearish below {nl['s1']}", "",
                      "Levels are classical pivot points from the previous session.",
                      "💡 Avoid impulsive 9:15 trades. Let the first 15-minute range form.",
                      "📌 Save this post for market hours!"]
            out["bullet_points"] = [
                {"header": "Nifty 50 Levels", "detail": f"S: {nl['s1']} / {nl['s2']}  R: {nl['r1']} / {nl['r2']}"},
                {"header": "Bank Nifty Levels", "detail": f"S: {bl['s1']} / {bl['s2']}  R: {bl['r1']} / {bl['r2']}"},
                {"header": "Plan", "detail": data["trading_plan"]["bullish"]},
                {"header": "Discipline", "detail": "Wait for the first 15-min range before acting."}]
            out["caption"] = _finish("\n".join(lines), hashtags)
        else:
            lesson = _rotate(CLOSED_DAY_LESSONS, now)
            out.update(mode="card", tag="MARKET CLOSED", title="Weekly Prep Checklist",
                       subtitle=f"{reason} | {date_str}",
                       bullet_points=[
                           {"header": "Market Status", "detail": f"NSE/BSE closed today ({reason})."},
                           {"header": "Review Your Journal", "detail": "What worked, what didn't, last week?"},
                           {"header": "Mark Key Levels", "detail": "Update weekly support/resistance zones."},
                           {"header": "Plan the Week", "detail": "List events: results, RBI, global data."}])
            if data.get("weekend_ok"):
                kind = closed_kind(now) or "sun"
                wk = data.get("weekly") or {}
                nl = data["nifty_levels"]
                head = {"sat": f"📅 WEEK IN REVIEW | {date_str}", "sun": f"🗓️ WEEK AHEAD | {date_str}",
                        "hol": f"🎉 MARKET HOLIDAY ({reason.replace('Holiday: ', '')}) | {date_str}"}[kind]
                L = [head, "", "NSE & BSE are closed today."]
                ix = wk.get("index") or {}
                if kind != "hol" and ix.get("nifty") is not None:
                    L.append(f"📊 Nifty 50 {ix['nifty']:+.2f}% this week · Bank Nifty {ix['banknifty']:+.2f}% · Sensex {ix['sensex']:+.2f}%")
                secs = wk.get("sectors") or []
                if secs:
                    L.append(f"🔥 Best sectors: {', '.join(x['name'].replace('Nifty ', '') + ' ' + x['pct'] for x in secs[:2])}")
                    L.append(f"🧊 Weakest: {', '.join(x['name'].replace('Nifty ', '') + ' ' + x['pct'] for x in secs[::-1][:2])}")
                if kind == "sat" and wk.get("gainers"):
                    L.append("🏆 Top weekly gainers: " + ", ".join(f"{x['name']} {x['pct']}" for x in wk["gainers"][:3]))
                if kind != "sat":
                    L.append(f"🔭 Nifty levels for the next session: support {nl['s1']} / {nl['s2']}, resistance {nl['r1']} / {nl['r2']}")
                cm = data.get("commodities")
                if cm:
                    L.append("🪙 Commodities: " + " · ".join(f"{c['name'].title()} {c['pct']:+.1f}%" for c in cm))
                L += ["", {"sat": "Review your journal and what worked this week.", "sun": "Plan your risk and key levels before Monday.",
                           "hol": "Use the break to review your trades and plan the next session."}[kind],
                      "📌 Save this post!"]
                out["mode"] = "weekend_reel"
                out["reason"] = reason
                out["caption"] = _finish("\n".join(L), hashtags)
                return out
            out["caption"] = _finish(
                f"☕ MARKET CLOSED ({reason}) | {date_str}\n\nUse the downtime to do what most retail traders skip: "
                "review your journal, redraw weekly levels, and plan your risk before Monday.\n\n📌 Save this checklist.",
                hashtags)

    # ------------------------------------------------------------------ 12:00 quiz
    elif slot_name == "quiz":
        quiz = _rotate(TRADING_QUIZZES, now)
        idx = "ABCD".index(quiz["answer"])
        opts = "\n".join(f"{l}) {t}" for l, t in zip("ABCD", quiz["options"]))
        out.update(tag="DAILY TRADING QUIZ", title="Test Your Trading IQ",
                   subtitle=f"Interactive Quiz | {date_str}", quiz=quiz, bullet_points=[])
        hashtags = "#TradingQuiz #LearnTrading #PriceAction #StockMarketQuiz #TechnicalAnalysis #OptionsTrading #DayTrading"
        out["caption"] = _finish(
            f"🧠 TRADING QUIZ OF THE DAY | {date_str}\n\n❓ {quiz['question']}\n\n{opts}\n\n"
            "💬 Comment your answer (A, B, C or D) BEFORE reading on!\n\n"
            "· · · · · · · · · ·\n· · · · · · · · · ·\n\n"
            f"✅ Answer: {quiz['answer']}) {quiz['options'][idx]}\n💡 {quiz['explanation']}\n\n"
            "Follow for a new trading quiz every day 🚀", hashtags)

    # ------------------------------------------------------------------ 16:00 closing
    elif slot_name == "closing":
        hashtags = "#PostMarketReport #NiftyAnalysis #MarketClose #NSEIndia #Sensex #BankNifty #StockMarketIndia"
        if is_open:
            n, b, s = data["nifty"], data["banknifty"], data["sensex"]
            out.update(tag="POST-MARKET WRAP", title="Daily Market Closing Summary",
                       subtitle=f"NSE & BSE Wrap-Up | {date_str}")
            g = ", ".join(f"{x['name']} {x['pct']}" for x in data["top_gainers"])
            l = ", ".join(f"{x['name']} {x['pct']}" for x in data["top_losers"])
            tp, ws = data["top_performers"][0], data["weak_sectors"][0]
            fd = data["fii_dii"]
            lines = [f"📈 MARKET CLOSING WRAP | {date_str}", "",
                     f"Nifty 50: {n['price']} ({n['change']}, {n['pct']})",
                     f"Sensex: {s['price']} ({s['pct']})",
                     f"Bank Nifty: {b['price']} ({b['pct']})",
                     f"India VIX: {data['vix']['price']} ({data['vix']['pct']})", ""]
            if g.replace("—", "").strip(" ,%"):
                lines += [f"🟢 Top gainers: {g}", f"🔴 Top losers: {l}"]
            if tp["name"] != "—":
                lines.append(f"🏭 Best sector: {tp['name']} {tp['pct']}  |  Weakest: {ws['name']} {ws['pct']}")
            if fd["fii"] != "—":
                lines.append(f"💰 FII {fd['fii']}  |  DII {fd['dii']}")
            nl = data["nifty_levels"]
            cm = data.get("commodities")
            if cm:
                lines.append("🪙 Commodities: " + " · ".join(f"{c['name'].title()} {c['pct']:+.1f}%" for c in cm))
            ath = data.get("ath")
            if ath and ath["hit"]:
                lines.append("🚀 All-time high today: " + ", ".join(r["name"] for r in ath["hit"]))
            lines += ["", f"👀 Tomorrow: Nifty support {nl['s1']} / {nl['s2']}, resistance {nl['r1']} / {nl['r2']}.", "",
                      "💬 Green 🟢 or red 🔴 day for you? Tell us below 👇"]
            out["bullet_points"] = [
                {"header": "Nifty 50", "detail": f"{n['price']} ({n['pct']})"},
                {"header": "Bank Nifty", "detail": f"{b['price']} ({b['pct']})"},
                {"header": "Sensex", "detail": f"{s['price']} ({s['pct']})"},
                {"header": "Tomorrow", "detail": f"S: {nl['s1']}  R: {nl['r1']}"}]
            out["caption"] = _finish("\n".join(lines), hashtags)
        else:
            lesson = _rotate(CLOSED_DAY_LESSONS, now)
            out.update(mode="card", tag="TRADER MINDSET", title=lesson["title"],
                       subtitle=f"Pro Trader Framework | {date_str}", bullet_points=lesson["points"])
            out["caption"] = _finish(f"💡 {lesson['title']} | {date_str}\n\n{lesson['caption']}", hashtags)

    # ------------------------------------------------------------------ 20:00 reel
    else:
        lesson = _rotate(EDU_LESSONS, now)
        out.update(tag="KNOWLEDGE REEL", title=lesson["title"].title(), subtitle=lesson["subtitle"],
                   lesson=lesson, bullet_points=[])
        hashtags = ("#TradingTips #PriceAction #Nifty50 #BankNifty #StockMarketIndia #TradingReels "
                    "#TraderMindset #Candlestick #RiskManagement #LearnTrading #OptionsTrading "
                    "#DayTrading #SwingTrading #StockMarket #Investing")
        steps = "\n\n".join(f"{i}️⃣ {h}: {t}" for i, (h, t) in enumerate(lesson["tips"], 1))
        out["caption"] = _finish(
            f"{lesson['hook']}\n\n{lesson['title'].title()}\n\n{steps}\n\n🎯 {lesson['takeaway']}\n\n"
            "📌 Save this reel for your next trading session.\n💬 What's your #1 trading rule? Tell us below!",
            hashtags)

    out["hashtags"] = hashtags
    return out
