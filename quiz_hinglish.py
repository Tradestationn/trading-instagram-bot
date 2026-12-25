"""Hinglish (Roman) text for the 12 PM quiz questions: (screen question, screen options, voice question, voice options).
Matched by the start of the English question. Unknown questions fall back to the English text."""
H = [
 ("Which candlestick signals a bearish", "Resistance zone par bana kaun sa candlestick bearish reversal dikhata hai?",
  ["Bullish Engulfing", "Shooting Star", "Support par Doji", "Beech range mein Hammer"], None, None),
 ("Which pattern signals a potential bullish", "Downtrend ke baad kaun sa pattern bullish reversal ka signal deta hai?",
  ["Bearish Engulfing", "Hammer", "Evening Star", "Shooting Star"], None, None),
 ("What is the commonly recommended maximum", "Ek trade mein capital ka sabse zyada kitna risk lena recommended hai?",
  ["Capital ka 1% se 2%", "Capital ka 10%", "Capital ka 25%", "Jitna margin allow kare"], None,
  ["Capital ka 1 se 2 percent", "Capital ka 10 percent", "Capital ka 25 percent", "Jitna margin allow kare"]),
 ("In options, what does the Greek", "Options mein Greek 'Theta' kya measure karta hai?",
  ["Spot price ke saath change", "Premium ka time decay", "Volatility ke prati sensitivity", "Interest rate ka asar"], None, None),
 ("Price breaks above a major resistance", "Price bade resistance ke upar bahut KAM volume par breakout kare, to ye aam taur par kya batata hai?",
  ["Strong institutional buying", "Shayad false breakout (trap)", "Pakka rally", "Kuch bhi nahi"], None, None),
 ("Capital", "Capital \u20b92,00,000, risk 1% per trade, entry \u20b9500, stop-loss \u20b9490. Kitne shares kharid sakte hain?",
  ["100", "200", "400", "20"], "Capital 2 lakh rupaye, risk 1 percent per trade, entry 500 rupaye, stop-loss 490 rupaye. Kitne shares kharid sakte hain?", None),
 ("At a 1:3 risk-reward ratio", "1 ratio 3 risk-reward par, sirf break-even ke liye kitna win rate chahiye? (costs ignore karke)",
  ["25%", "50%", "75%", "33%"], "Ek ratio teen risk-reward par, sirf break-even ke liye kitna win rate chahiye? Costs ignore karke.",
  ["25 percent", "50 percent", "75 percent", "33 percent"]),
 ("RSI reads 78 on a strongly trending", "Strong trending stock par RSI 78 hai. Sabse sahi reading kya hai?",
  ["Automatic sell signal", "Overbought; strong trend mein overbought rah sakta hai", "Kal price girna hi hai", "RSI kharab hai"], None, None),
 ("India VIX rises sharply", "India VIX achanak badhta hai. Ye aam taur par kya batata hai?",
  ["Market bade swings expect kar raha hai", "Market shaanti expect kar raha hai", "Nifty badhega hi", "Option premium girega"], None, None),
 ("A stock gaps up at the open", "Stock high volume ke saath gap up open hota hai, phir gap ke upar tika rehta hai. Ise aam taur par kya samjha jata hai?",
  ["Weak, turant becho", "Strength: buyers gap ko bachate hain", "Bekaar noise", "Pakka reversal"], None, None),
]

def hinglish_quiz(question, opts):
    for key, hq, ho, vq, vo in H:
        if question.startswith(key) and len(ho) == len(opts):
            return hq, ho, vq or hq, vo or ho
    return question, opts, question, opts
