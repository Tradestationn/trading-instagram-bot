"""Detailed animated explanations for the 12 PM quiz (one entry per question in content_engine.TRADING_QUIZZES).
Each entry = 3 scenes: (title, hindi_voice, viz). viz types: cx (candles), hbar, curve, cards, formula, checklist, bars.
Keys (4th value of an item / row) are words from the voice text that tell the animation when to show that item."""
X = "✕"
def _wrong(items): return {"type": "cards", "items": items}
def _rem(items): return {"type": "checklist", "items": items}

EXPL = {
"Which candlestick signals a bearish": [
 ("WHY SHOOTING STAR?", "भाव ऊपर चढ़ता हुआ रेज़िस्टेंस ज़ोन तक पहुँचा। वहाँ खरीदारों ने भाव को ऊपर धकेला। लेकिन विक्रेताओं ने उसे वापस नीचे गिरा दिया, इसलिए ऊपर की बत्ती लंबी बनी। और कैंडल लगभग निचले स्तर पर बंद हुई, जो बेयरिश रिवर्सल का संकेत है।",
  {"type": "cx", "title": "SHOOTING STAR AT RESISTANCE", "vol": True,
   "candles": [[100,103,99,102,40],[102,106,101,105,45],[105,108,104,107,50],[107,111,106,110,55],[110,114,109,113,60],[113,125,112,114,95],[114,115,108,109,75]],
   "lines": [[124, "RESISTANCE", "b"]],
   "items": [["Buyers push price up", "g", 5, "खरीदारों"], ["Sellers reject it: long upper wick", "r", 5, "विक्रेताओं"], ["Closes near the low: bearish", "r", 5, "बंद हुई"]]}),
 ("WHY NOT THE OTHERS?", "बाकी विकल्प क्यों गलत हैं? बुलिश एंगल्फिंग तेज़ी का पैटर्न है। सपोर्ट पर डोजी खरीदारों के ज़ोन की बात है। और बीच की रेंज में हैमर का कोई मज़बूत मतलब नहीं होता।",
  _wrong([[X, "Bullish Engulfing", "A bullish pattern, not bearish", "बुलिश एंगल्फिंग"], [X, "Doji at support", "Support is the buyers' zone", "सपोर्ट पर डोजी"], [X, "Hammer at mid-range", "No key level, weak signal", "हैमर"]])),
 ("REMEMBER", "लंबी ऊपर की बत्ती। रेज़िस्टेंस ज़ोन पर। और अगली कैंडल से पुष्टि का इंतज़ार।",
  _rem(["Long upper wick", "Forms at a resistance zone", "Wait for next candle to confirm"]))],

"Which pattern signals a potential bullish": [
 ("WHY HAMMER?", "लगातार गिरावट के बाद हैमर बना। इसकी निचली बत्ती बॉडी से करीब दोगुनी लंबी है। विक्रेताओं ने भाव को नीचे धकेला, लेकिन खरीदारों ने उसे वापस ऊपर उठा दिया। और कैंडल ऊँचे स्तर के पास बंद हुई, जो तेज़ी के रिवर्सल का संकेत है।",
  {"type": "cx", "title": "HAMMER AFTER A DOWNTREND", "vol": True,
   "candles": [[120,121,116,117,60],[117,118,112,113,65],[113,114,108,109,70],[109,110,104,105,75],[105,106,100,101,80],[101,102,92,102,115],[102,108,101,107,90]],
   "lines": [[92, "LOW REJECTED", "b"]],
   "items": [["Long lower shadow, about 2x the body", "b", 5, "निचली बत्ती"], ["Sellers pushed low, buyers rejected it", "g", 5, "खरीदारों ने"], ["Closes near the high: bullish reversal", "g", 5, "ऊँचे स्तर"]]}),
 ("WHY NOT THE OTHERS?", "बाकी तीनों बेयरिश पैटर्न हैं। बेयरिश एंगल्फिंग गिरावट का संकेत देती है। ईवनिंग स्टार तेज़ी के बाद उलटफेर दिखाता है। और शूटिंग स्टार भी ऊपर जाकर गिरावट का संकेत है।",
  _wrong([[X, "Bearish Engulfing", "Signals a fall, not a rise", "बेयरिश एंगल्फिंग"], [X, "Evening Star", "Reversal after an uptrend", "ईवनिंग स्टार"], [X, "Shooting Star", "Bearish signal at the top", "शूटिंग स्टार"]])),
 ("REMEMBER", "पहले गिरावट का ट्रेंड। फिर लंबी निचली बत्ती। और अगली हरी कैंडल से पुष्टि।",
  _rem(["Comes after a downtrend", "Lower shadow is 2x the body", "Confirm with the next green candle"]))],

"What is the commonly recommended maximum": [
 ("WHY 1 TO 2 PERCENT?", "मान लीजिए लगातार दस ट्रेड में नुकसान हुआ। एक प्रतिशत जोखिम पर करीब नब्बे प्रतिशत पूँजी बची रहती है। दो प्रतिशत पर करीब बयासी प्रतिशत। लेकिन दस प्रतिशत जोखिम पर सिर्फ पैंतीस प्रतिशत बचती है। और पच्चीस प्रतिशत पर तो लगभग सब खत्म हो जाता है।",
  {"type": "hbar", "title": "CAPITAL LEFT AFTER 10 LOSSES IN A ROW",
   "rows": [["1% risk per trade", 90, "g", "एक प्रतिशत"], ["2% risk per trade", 82, "g", "दो प्रतिशत"], ["10% risk per trade", 35, "a", "दस प्रतिशत"], ["25% risk per trade", 6, "r", "पच्चीस प्रतिशत"]]}),
 ("WHY NOT THE OTHERS?", "दस प्रतिशत जोखिम में कुछ ही हार के बाद बड़ा नुकसान हो जाता है। पच्चीस प्रतिशत में चार हार पूँजी का बड़ा हिस्सा खा जाती हैं। और मार्जिन जितना जोखिम लेना खाता खत्म करने का सबसे तेज़ रास्ता है।",
  _wrong([[X, "10% of capital", "A few losses cause deep damage", "दस प्रतिशत"], [X, "25% of capital", "Four losses wipe out most of it", "पच्चीस प्रतिशत"], [X, "As much as margin allows", "The fastest way to blow an account", "मार्जिन"]])),
 ("REMEMBER", "हर ट्रेड में एक से दो प्रतिशत जोखिम। हमेशा स्टॉप-लॉस लगाइए। और पोज़िशन साइज़ स्टॉप की दूरी से तय कीजिए।",
  _rem(["Risk 1 to 2% per trade", "Always use a stop-loss", "Size the position from the stop distance"]))],

"In options, what does the Greek": [
 ("WHY THETA?", "थीटा बताता है कि समय बीतने के साथ ऑप्शन का प्रीमियम कितना घटता है। एक्सपायरी दूर हो, तो घटाव धीमा रहता है। नज़दीक आते ही घटाव तेज़ हो जाता है। और आख़िरी दिन टाइम वैल्यू लगभग शून्य हो जाती है।",
  {"type": "curve", "title": "OPTION PREMIUM vs TIME TO EXPIRY",
   "items": [["Far from expiry: slow decay", "b", 0.15, "दूर"], ["Near expiry: decay speeds up", "r", 0.75, "तेज़"], ["Expiry: time value goes to zero", "r", 1.0, "शून्य"]]}),
 ("OTHER GREEKS", "बाकी ग्रीक्स अलग चीज़ें मापते हैं। डेल्टा स्पॉट प्राइस के बदलाव को मापता है। वेगा वोलैटिलिटी की संवेदनशीलता को। और रो ब्याज दर के असर को।",
  _wrong([["Δ", "Delta", "Change vs spot price", "डेल्टा"], ["V", "Vega", "Sensitivity to volatility", "वेगा"], ["ρ", "Rho", "Interest rate impact", "रो"]])),
 ("REMEMBER", "ऑप्शन खरीदने वाले थीटा से लड़ते हैं। बेचने वाले उसे कमाते हैं। और एक्सपायरी के पास घटाव तेज़ होता है।",
  _rem(["Buyers fight time decay", "Sellers collect time decay", "Decay speeds up near expiry"]))],

"Price breaks above a major resistance": [
 ("WHY A FALSE BREAKOUT?", "भाव रेज़िस्टेंस के ऊपर निकला, तो लगा कि ब्रेकआउट हो गया। लेकिन वॉल्यूम बहुत कम रहा, यानी असली खरीदार नहीं आए। अगले ही दिन भाव वापस रेज़िस्टेंस के नीचे आ गया, और यह बुल ट्रैप बन गया।",
  {"type": "cx", "title": "BREAKOUT ON LOW VOLUME", "vol": True,
   "candles": [[100,102,99,101,60],[101,103,100,102,55],[102,104,101,103,58],[103,104.5,102,103.5,50],[103.5,105,103,104.5,52],[104.5,109,104,108.5,18],[108.5,109,102,102.5,80]],
   "lines": [[105, "RESISTANCE", "b"]],
   "items": [["Breaks above resistance", "b", 5, "ऊपर निकला"], ["Volume is LOW: few real buyers", "r", 5, "वॉल्यूम बहुत कम"], ["Price falls back: bull trap", "r", 6, "वापस"]]}),
 ("WHY NOT THE OTHERS?", "मज़बूत संस्थागत खरीदारी में वॉल्यूम ऊँचा होता। रैली की कोई गारंटी नहीं होती। और वॉल्यूम बहुत कुछ बताता है, इसलिए कुछ नहीं कहना भी गलत है।",
  _wrong([[X, "Strong institutional buying", "That would show HIGH volume", "संस्थागत"], [X, "A guaranteed rally", "Nothing in markets is guaranteed", "गारंटी"], [X, "Nothing at all", "Volume is the key clue", "वॉल्यूम बहुत"]])),
 ("REMEMBER", "ब्रेकआउट के साथ बढ़ता वॉल्यूम असली संकेत है। कम वॉल्यूम पर ट्रैप का खतरा। और ऊपर बंद होने की पुष्टि का इंतज़ार।",
  _rem(["Breakout + rising volume = real", "Low volume = trap risk", "Wait for a confirmed close above"]))],

"Capital": [
 ("HOW TO SIZE IT", "पहले कुल जोखिम देखिए: दो लाख का एक प्रतिशत, यानी दो हज़ार रुपये। फिर हर शेयर पर जोखिम: पाँच सौ में से चार सौ नब्बे घटाइए, तो दस रुपये। अब दो हज़ार को दस से भाग दीजिए, तो दो सौ शेयर।",
  {"type": "formula", "lines": ["Risk = 2,00,000 x 1% = Rs 2,000", "Per share = 500 - 490 = Rs 10", "Shares = 2,000 / 10 = 200"]}),
 ("WHY NOT THE OTHERS?", "सौ शेयर लेने पर जोखिम सिर्फ एक हज़ार होता। चार सौ शेयर में जोखिम चार हज़ार, यानी दो प्रतिशत। और बीस शेयर में सिर्फ दो सौ रुपये।",
  _wrong([[X, "100 shares", "Risks only Rs 1,000", "सौ शेयर"], [X, "400 shares", "Risks Rs 4,000 = 2%", "चार सौ"], [X, "20 shares", "Risks just Rs 200", "बीस"]])),
 ("REMEMBER", "जोखिम की रकम पूँजी गुणा जोखिम प्रतिशत। हर शेयर का जोखिम एंट्री माइनस स्टॉप-लॉस। और क्वांटिटी, रकम भाग हर शेयर का जोखिम।",
  _rem(["Risk amount = capital x risk %", "Per-share risk = entry - stop-loss", "Quantity = risk amount / per-share risk"]))],

"At a 1:3 risk-reward ratio": [
 ("WHY 25 PERCENT?", "मान लीजिए आप चार ट्रेड लेते हैं। एक जीतता है और तीन हारते हैं। जीत पर तीन आर मिलते हैं, तीन हार में तीन आर जाते हैं। नतीजा शून्य, यानी बराबरी। इसलिए ज़रूरी जीत दर सिर्फ पच्चीस प्रतिशत है।",
  {"type": "bars", "win_r": 3, "loss_r": 1, "seq": [1, 0, 0, 0], "items": [["", "", "", "एक जीतता"], ["", "", "", "नतीजा"]]}),
 ("WHY NOT THE OTHERS?", "पचास प्रतिशत जीत दर पर तो चार ट्रेड में चार आर का मुनाफ़ा है। पचहत्तर प्रतिशत पर आठ आर। और तैंतीस प्रतिशत पर भी बराबरी से ऊपर रहते हैं।",
  _wrong([[X, "50% win rate", "+4R per 4 trades: already profit", "पचास प्रतिशत"], [X, "75% win rate", "+8R per 4 trades: far above", "पचहत्तर प्रतिशत"], [X, "33% win rate", "About +1R: above break-even", "तैंतीस प्रतिशत"]])),
 ("REMEMBER", "ब्रेक-ईवन जीत दर, एक भाग एक जमा रिवॉर्ड बटा रिस्क। एक अनुपात तीन पर, एक भाग चार, यानी पच्चीस प्रतिशत। और खर्च व टैक्स इसे थोड़ा बढ़ा देते हैं।",
  _rem(["Break-even win % = 1 / (1 + R:R)", "1:3 gives 1 / 4 = 25%", "Costs and tax push it slightly higher"]))],

"RSI reads 78 on a strongly trending": [
 ("WHY NOT AN AUTO SELL?", "आरएसआई अठहत्तर है, यानी सत्तर के ऊपर, जिसे ओवरबॉट कहते हैं। लेकिन ट्रेंड मज़बूत हो, तो आरएसआई लंबे समय तक ऊँचा रह सकता है। भाव भी लगातार ऊँचे हाई बना रहा है। इसलिए यह अपने आप बिकवाली का संकेत नहीं है।",
  {"type": "cx", "title": "STRONG UPTREND, RSI 78", "vol": True,
   "candles": [[100,104,99,103,50],[103,107,102,106,55],[106,110,105,109,60],[109,113,108,112,65],[112,116,111,115,70],[115,119,114,118,72],[118,122,117,121,75],[121,125,120,124,78]],
   "lines": [],
   "items": [["RSI 78: above 70 = overbought", "r", 7, "ओवरबॉट"], ["Strong trend: RSI can stay high", "g", 7, "मज़बूत"], ["Higher highs keep forming", "g", 7, "ऊँचे हाई"]]}),
 ("WHY NOT THE OTHERS?", "अपने आप बिकवाली का संकेत कभी नहीं होता। एक दिन में भाव गिरना ही चाहिए, यह भी तय नहीं। और अठहत्तर एक सामान्य रीडिंग है, आरएसआई खराब नहीं है।",
  _wrong([[X, "Automatic sell signal", "RSI alone is never automatic", "अपने आप"], [X, "Price must fall tomorrow", "RSI cannot predict one day", "एक दिन"], [X, "RSI is broken", "78 is a normal reading", "सामान्य"]])),
 ("REMEMBER", "सत्तर के ऊपर ओवरबॉट है, सेल सिग्नल नहीं। पहले प्राइस स्ट्रक्चर देखिए। और आरएसआई को अकेले इस्तेमाल मत कीजिए।",
  _rem(["Above 70 = overbought, not 'sell'", "Check price structure first", "Never use RSI alone"]))],

"India VIX rises sharply": [
 ("WHAT VIX TELLS YOU", "इंडिया वीआईएक्स बाज़ार का डर नापता है। जब वीआईएक्स तेज़ी से बढ़ता है, तो बाज़ार को बड़े उतार-चढ़ाव की उम्मीद होती है। निफ्टी ऊपर भी जा सकता है और नीचे भी। और ऑप्शन के प्रीमियम महँगे हो जाते हैं।",
  {"type": "cards", "items": [["😨", "VIX rises", "Fear grows in the market", "डर"], ["↕", "Bigger swings expected", "Nifty can move more, either way", "उतार-चढ़ाव"], ["💰", "Option premiums rise", "More uncertainty, higher price", "प्रीमियम"]]}),
 ("WHY NOT THE OTHERS?", "शांति की उम्मीद तो गिरते वीआईएक्स में दिखती है। वीआईएक्स चाल का आकार बताता है, दिशा नहीं। और ऊँचे वीआईएक्स में प्रीमियम बढ़ते हैं, घटते नहीं।",
  _wrong([[X, "Market expects calm", "That is a falling VIX", "शांति"], [X, "Nifty must rise", "VIX shows size, not direction", "दिशा"], [X, "Option premiums will fall", "Higher VIX raises premiums", "बढ़ते हैं"]])),
 ("REMEMBER", "ऊँचा वीआईएक्स, यानी बड़े उतार-चढ़ाव। वीआईएक्स दिशा नहीं, आकार बताता है। और स्टॉप-लॉस चौड़ी चाल को ध्यान में रखकर बनाइए।",
  _rem(["High VIX = bigger swings", "VIX shows size, not direction", "Plan stop-loss for wider swings"]))],

"A stock gaps up at the open": [
 ("WHY STRENGTH?", "शेयर पिछले हाई से ऊपर गैप अप खुला, और वॉल्यूम भी ज़्यादा रहा। फिर भाव उस गैप के ऊपर टिका रहा। यानी खरीदार गैप को डिफेंड कर रहे हैं, और इसे मज़बूती का संकेत माना जाता है।",
  {"type": "cx", "title": "GAP UP THAT HOLDS", "vol": True,
   "candles": [[100,102,99,101,50],[101,103,100,102,50],[102,104,101,103,55],[108,111,107.5,110,105],[110,112,108.5,111,75],[111,113,109,112,70]],
   "lines": [[108, "GAP ZONE", "b"], [104, "PREVIOUS HIGH", "b"]],
   "items": [["Gaps up on high volume", "g", 3, "गैप अप"], ["Holds above the gap", "g", 4, "टिका"], ["Buyers are defending the gap", "g", 5, "डिफेंड"]]}),
 ("WHY NOT THE OTHERS?", "गैप टिकना कमज़ोरी नहीं है। वॉल्यूम के साथ टिकना जानकारी देता है, शोर नहीं। और कोई भी पैटर्न पक्का उलटफेर नहीं होता।",
  _wrong([[X, "Weak, sell immediately", "Holding a gap is not weakness", "कमज़ोरी"], [X, "Meaningless noise", "Volume plus a hold is information", "शोर"], [X, "A guaranteed reversal", "No pattern is guaranteed", "पक्का"]])),
 ("REMEMBER", "गैप और ऊँचा वॉल्यूम, यानी दिलचस्पी। गैप के ऊपर टिकना, यानी मज़बूती। और गैप जल्दी भर जाए, तो चेतावनी।",
  _rem(["Gap + high volume = interest", "Holding above the gap = strength", "Gap fills fast = warning sign"]))],
}

def explain_for(question):
    for k, v in EXPL.items():
        if question.startswith(k): return v
    return None
