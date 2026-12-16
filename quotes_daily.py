# -*- coding: utf-8 -*-
"""9 PM TRADING QUOTE reel: hook -> quote + author -> explanation -> takeaway. One quote a day, in order (START + n days, repeating the list).
Only short one-line quotes whose author is well documented; explanations are written in our own words. No tips, no calls, no return claims."""
import datetime as dt
START = dt.date(2026, 12, 16)
DISC = "\n\nEducational only · Not investment advice."
TAGS = "\n\n#tradingquotes #stockmarketindia #tradingpsychology #learnstockmarket #sharemarket #tradestationn"
TW = lambda *a: [(w, i) for w, i in a]
def CARDS(*items): return {"type": "cards", "items": [list(i) for i in items]}
def TL(*items): return {"type": "timeline", "items": [list(i) for i in items]}
def Q(text, author, note=""): return {"type": "quote", "text": text, "author": author, "note": note}

GRAHAM = dict(topic="VOTING OR WEIGHING?", title_words=TW(("VOTING OR", 0), ("WEIGHING?", 1)), art="vs", subtitle="Benjamin Graham", level="Intermediate",
  cta=dict(a="FOLLOW FOR", b="TOMORROW'S QUOTE", note="Trading quote of the day · 9 PM"),
  caption="Today's trading quote 💬\n\n\"In the short run, the market is a voting machine, but in the long run it is a weighing machine.\"\n— Benjamin Graham\n\nShort term: price follows mood and news.\nLong term: price follows the real value of the business.\n\n📌 Save this.\n💬 Which quote should we explain next?" + DISC + TAGS,
  scenes=[
   ("बाज़ार रोज़ ऊपर नीचे क्यों होता है? एक लाइन में जवाब सुनिए।", "Bazaar roz upar neeche kyun hota hai? Ek line mein jawab suniye.", None),
   ("बेंजामिन ग्राहम ने कहा: In the short run, the market is a voting machine, but in the long run it is a weighing machine.", "Benjamin Graham ne kaha: short run mein market voting machine hai, long run mein weighing machine.",
      Q("In the short run, the market is a voting machine, but in the long run it is a weighing machine.", "Benjamin Graham", "Investor and author")),
   ("Short run में price मूड पर चलता है, यानी news, डर और लालच के वोट पर। Long run में वो कंपनी की असली value के पास आता है।", "Short run mein price mood par chalta hai, yaani news, dar aur laalach ke vote par. Long run mein woh company ki asli value ke paas aata hai.",
      CARDS(("🗳️", "Short run: voting machine", "News, fear, greed", "Short run"), ("⚖️", "Long run: weighing machine", "Real business value", "Long run"))),
   ("नीली लाइन price है, हरी लाइन value। शुरू में price खूब हिलता है, फिर value के पास आता जाता है।", "Neeli line price hai, hari line value. Shuru mein price khoob hilta hai, phir value ke paas aata jaata hai.",
      {"type": "wobble", "title": "PRICE vs VALUE (illustration)", "a": "Short run: price swings with mood", "b": "Long run: price follows value"}),
   ("सीख: हर गिरावट का मतलब ये नहीं कि कंपनी बदल गई। पहले सोचिए: ये vote है, या weight? ये सिर्फ़ शिक्षा है, सलाह नहीं।", "Seekh: har girawat ka matlab ye nahin ki company badal gayi. Pehle sochiye: ye vote hai, ya weight?",
      CARDS(("📉", "A fall is not always a verdict", "Mood moves first", "गिरावट"), ("🔎", "Ask: vote or weight?", "Mood or value", "vote"))),
   ("ऐसे ही रोज़ रात नौ बजे एक नया ट्रेडिंग कोट। फॉलो कीजिए।", "Aise hi roz raat 9 baje ek naya trading quote. Follow kijiye.", None)])

COVEL = dict(topic="OBEY YOUR SYSTEM", title_words=TW(("OBEY YOUR", 0), ("SYSTEM", 1)), art="gear", subtitle="Michael Covel", level="Intermediate",
  cta=dict(a="FOLLOW FOR", b="TOMORROW'S QUOTE", note="Trading quote of the day · 9 PM"),
  caption="Today's trading quote 💬\n\n\"Never, ever argue with your trading system.\"\n— Michael Covel\n\nRules written when you are calm beat decisions made when you are scared or excited.\n\n📌 Save this.\n💬 Do you follow written rules?" + DISC + TAGS,
  scenes=[
   ("ज़्यादातर ट्रेडर अपने ही नियम क्यों तोड़ देते हैं? आज का कोट इसी पर है।", "Zyadatar trader apne hi niyam kyun tod dete hain? Aaj ka quote isi par hai.", None),
   ("माइकल कोवेल कहते हैं: Never, ever argue with your trading system.", "Michael Covel kehte hain: Never, ever argue with your trading system.",
      Q("Never, ever argue with your trading system.", "Michael Covel", "Author, Trend Following")),
   ("Trading system यानी आपके लिखे नियम: कब entry, कहाँ stop-loss, कितनी quantity।", "Trading system yaani aapke likhe niyam: kab entry, kahan stop-loss, kitni quantity.",
      CARDS(("📝", "Entry rule", "When you get in", "entry"), ("🛑", "Stop-loss rule", "Where you get out", "stop-loss"), ("⚖️", "Quantity rule", "How much you risk", "quantity"))),
   ("नियम शांत दिमाग से बनते हैं। पर ट्रेड में डर या लालच आता है, और मन कहता है: बस एक बार नियम तोड़ दो। यही system से बहस है।", "Niyam shaant dimaag se bante hain. Par trade mein dar ya laalach aata hai, aur mann kehta hai: bas ek baar niyam tod do. Yahi system se behes hai.",
      TL(("1", "Rules made while calm", "", "शांत"), ("2", "Trade starts, emotion rises", "", "डर"), ("3", "You argue with the rules", "", "बहस"))),
   ("सीख: system बदलना है, तो ट्रेड के बाद ठंडे दिमाग से बदलिए, बीच में नहीं। ये सिर्फ़ शिक्षा है, सलाह नहीं।", "Seekh: system badalna hai, toh trade ke baad thande dimaag se badaliye, beech mein nahin.",
      CARDS(("🧊", "Change rules when calm", "After the trade", "ठंडे"), ("🚫", "Not in the middle of a trade", "Emotion is a bad judge", "बीच"))),
   ("ऐसे ही रोज़ रात नौ बजे एक नया ट्रेडिंग कोट। फॉलो कीजिए।", "Aise hi roz raat 9 baje ek naya trading quote. Follow kijiye.", None)])

QUOTES = [GRAHAM, COVEL]
def today_script(day):
    n = (day - START).days
    sc = dict(QUOTES[n % len(QUOTES)] if n >= 0 else QUOTES[0])
    sc["label"] = "TRADING QUOTE"
    return sc
