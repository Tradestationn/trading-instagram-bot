# -*- coding: utf-8 -*-
"""NIFTY 50 SERIES: one company per week, a different topic each day (Mon..Sun). Hindi voice + Hinglish captions + animated cards.
Facts: Reliance FY26 results (media release 24 Apr 2026) and ril.com history. Educational facts only - no views, no targets.
To add a company: add its name to ORDER (already there) and add a SERIES entry with 7 day-scripts. If a week has no script the bot falls back to the normal 8 PM reel."""
import datetime as dt

START = dt.date(2026, 12, 14)       # Monday = Week 1, Day 1
ORDER = ["RELIANCE", "HDFC BANK", "ICICI BANK", "BHARTI AIRTEL", "LARSEN & TOUBRO", "STATE BANK OF INDIA", "INFOSYS", "AXIS BANK", "KOTAK MAHINDRA BANK", "MAHINDRA & MAHINDRA",
         "TATA CONSULTANCY SERVICES", "ITC", "HINDUSTAN UNILEVER", "BAJAJ FINANCE", "MARUTI SUZUKI", "SUN PHARMA", "NTPC", "TITAN", "ULTRATECH CEMENT", "POWER GRID"]   # check against the live Nifty 50 list before each batch
DISC = "\n\nEducational facts only · Not investment advice."
TAGS = "\n\n#nifty50 #stockmarketindia #learnstockmarket #sharemarket #investing #tradestationn"
TW = lambda *a: [(w, i) for w, i in a]

def _c(topic, tail): return topic + "\n\n" + tail + DISC + TAGS

RELIANCE = [
 dict(topic="WHO IS RELIANCE?", title_words=TW(("WHO IS", 0), ("RELIANCE?", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: HOW IT EARNS", note="Nifty 50 series · Week 1 · Day 1 of 7"),
  caption=_c("Reliance Industries, Day 1: where it all began 🏭", "1957: yarn trading in Mumbai\n1977: the IPO\nEarly 1980s: polyester\nToday: 4 big businesses.\n\n📌 Save this series.\n💬 Which company next?"),
  scenes=[
   ("आप रिलायंस का इस्तेमाल हर हफ़्ते करते हैं, शायद बिना जाने। आज इसकी शुरुआत की कहानी।", "Aap Reliance ka istemaal har hafte karte hain, shayad bina jaane. Aaj iski shuruaat ki kahani.", None),
   ("1957 में धीरूभाई अंबानी ने मुंबई में धागे के व्यापार से शुरुआत की।", "1957 mein Dhirubhai Ambani ne Mumbai mein dhaage ke vyapaar se shuruaat ki.", {"type": "cards", "items": [["🧵", "Yarn trading", "Mumbai, 1957"]]}),
   ("1977 में कंपनी शेयर बाज़ार में आई, यानी उसका IPO आया, और आम लोग शेयरधारक बने।", "1977 mein company share bazaar mein aayi, yaani uska IPO aaya, aur aam log shareholder bane.", {"type": "cards", "items": [["📈", "Goes public", "IPO in 1977"]]}),
   ("फिर पॉलिएस्टर धागे का प्लांट लगा, और कंपनी कपड़े से केमिकल की दुनिया में पहुँची।", "Phir polyester dhaage ka plant laga, aur company kapde se chemical ki duniya mein pahunchi.", {"type": "cards", "items": [["🏭", "Polyester plant", "Patalganga, early 1980s"]]}),
   ("आज रिलायंस चार बड़े कारोबार चलाती है: तेल और केमिकल, रिटेल, जियो, और तेल व गैस उत्पादन।", "Aaj Reliance 4 bade karobar chalati hai: tel aur chemical, retail, Jio, aur tel va gas utpadan.", {"type": "cards", "items": [["⛽", "Oil to Chemicals"], ["🛒", "Retail"], ["📱", "Jio"], ["🛢️", "Oil & Gas"]]}),
   ("कल देखेंगे कि ये चारों कारोबार कितना कमाते हैं। फॉलो कीजिए।", "Kal dekhenge ki ye chaaron karobar kitna kamate hain. Follow kijiye.", None)]),

 dict(topic="HOW RELIANCE EARNS", title_words=TW(("HOW RELIANCE", 0), ("EARNS", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: THE BRANDS", note="Nifty 50 series · Week 1 · Day 2 of 7"),
  caption=_c("Reliance, Day 2: 4 engines, 4 sizes 💰", "FY26 revenue by business:\n⛽ Oil to Chemicals ₹6.6 lakh Cr\n🛒 Retail ₹3.7 lakh Cr\n📱 Jio ₹1.8 lakh Cr\n🛢️ Oil & Gas ₹24,000 Cr\n\nBut the biggest operating profit (EBITDA)? 👀 Watch till the end.\n\nSource: Reliance FY26 results.\n\n📌 Save this."),
  scenes=[
   ("एक कंपनी, चार इंजन। कौन सा कितना कमाता है?", "Ek company, 4 engine. Kaun sa kitna kamata hai?", None),
   ("सबसे बड़ा हिस्सा तेल और केमिकल का है। वित्त वर्ष 2026 में इसका राजस्व करीब 6.6 लाख करोड़ रुपये रहा।", "Sabse bada hissa tel aur chemical ka hai. FY26 mein iska revenue kareeb 6.6 lakh crore rupaye raha.", {"type": "cards", "items": [["⛽", "Oil to Chemicals", "₹6.6 lakh Cr revenue"]]}),
   ("दूसरे नंबर पर रिटेल है, करीब 3.7 लाख करोड़ रुपये।", "Doosre number par retail hai, kareeb 3.7 lakh crore rupaye.", {"type": "cards", "items": [["🛒", "Retail", "₹3.7 lakh Cr revenue"]]}),
   ("जियो, यानी डिजिटल सर्विसेज़, का राजस्व करीब 1.8 लाख करोड़ रुपये रहा। और तेल व गैस उत्पादन का करीब 24 हज़ार करोड़।", "Jio, yaani digital services, ka revenue kareeb 1.8 lakh crore rupaye raha. Aur tel va gas utpadan ka kareeb 24 hazaar crore.", {"type": "cards", "items": [["📱", "Jio", "₹1.8 lakh Cr revenue"], ["🛢️", "Oil & Gas", "₹24,000 Cr revenue"]]}),
   ("लेकिन राजस्व और मुनाफ़ा अलग चीज़ें हैं। ऑपरेटिंग मुनाफ़ा, यानी EBITDA में जियो सबसे आगे है, करीब 76 हज़ार करोड़। फिर तेल और केमिकल, करीब 60 हज़ार करोड़। और रिटेल, करीब 27 हज़ार करोड़।", "Lekin revenue aur munafa alag cheezein hain. Operating munafa, yaani EBITDA mein Jio sabse aage hai, kareeb 76 hazaar crore. Phir tel aur chemical, kareeb 60 hazaar crore. Aur retail, kareeb 27 hazaar crore.", {"type": "cards", "items": [["📱", "Jio EBITDA", "₹76.6k Cr"], ["⛽", "Oil to Chemicals EBITDA", "₹60.5k Cr"], ["🛒", "Retail EBITDA", "₹27k Cr"]]}),
   ("कल देखेंगे वो ब्रांड जिन्हें आप रोज़ पहचानते हैं। फॉलो कीजिए।", "Kal dekhenge woh brands jinhe aap roz pehchante hain. Follow kijiye.", None)]),

 dict(topic="BRANDS YOU KNOW", title_words=TW(("BRANDS", 0), ("YOU KNOW", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: BIG MOMENTS", note="Nifty 50 series · Week 1 · Day 3 of 7"),
  caption=_c("Reliance, Day 3: brands you already use 📱🛒", "📱 Jio: 52 crore+ users\n🛒 20,000+ retail stores\n👗 Trends · AJIO · Reliance Digital · JioMart · Campa\n\nSource: Reliance FY26 results.\n\n📌 Save this.\n💬 Which of these do you use?"),
  scenes=[
   ("आपके फ़ोन से आपके मोहल्ले की दुकान तक, रिलायंस के ब्रांड हर जगह हैं।", "Aapke phone se aapke mohalle ki dukaan tak, Reliance ke brands har jagah hain.", None),
   ("जियो के पास करीब 52 करोड़ ग्राहक हैं, जिनमें से करीब 27 करोड़ 5G पर हैं।", "Jio ke paas kareeb 52 crore grahak hain, jinmein se kareeb 27 crore 5G par hain.", {"type": "cards", "items": [["📱", "Jio users", "52 crore+, 27 crore on 5G"]]}),
   ("रिलायंस रिटेल के बीस हज़ार से ज़्यादा स्टोर हैं, और करीब 39 करोड़ रजिस्टर्ड ग्राहक।", "Reliance Retail ke 20 hazaar se zyada store hain, aur kareeb 39 crore registered grahak.", {"type": "cards", "items": [["🛒", "Retail stores", "20,000+ across India"], ["👥", "Registered customers", "about 39 crore"]]}),
   ("आपने शायद इनमें से कोई ब्रांड देखा होगा: रिलायंस डिजिटल, ट्रेंड्स, अजियो, जियोमार्ट और कैम्पा।", "Aapne shayad inmein se koi brand dekha hoga: Reliance Digital, Trends, AJIO, JioMart aur Campa.", {"type": "cards", "items": [["📺", "Reliance Digital", "Electronics"], ["👗", "Trends", "Fashion stores"], ["🛍️", "AJIO", "Online fashion"], ["🥬", "JioMart", "Grocery"], ["🥤", "Campa", "Cold drinks"]]}),
   ("आपने इनमें से कौन सा ब्रांड इस्तेमाल किया है? कमेंट में बताइए। कल: रिलायंस के बड़े पल।", "Aapne inmein se kaun sa brand istemaal kiya hai? Comment mein bataiye. Kal: Reliance ke bade pal.", None)]),

 dict(topic="THE BIG MOMENTS", title_words=TW(("THE BIG", 0), ("MOMENTS", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: THE NUMBERS", note="Nifty 50 series · Week 1 · Day 4 of 7"),
  caption=_c("Reliance, Day 4: the timeline ⏳", "1957 · 1977 · 2000 · 2006 · 2016 · 2021\nFrom yarn to refining, retail, telecom and new energy.\n\nSource: ril.com\n\n📌 Save this."),
  scenes=[
   ("कोई कंपनी एक दिन में बड़ी नहीं बनती। रिलायंस के सबसे बड़े पलों की टाइमलाइन देखिए।", "Koi company ek din mein badi nahin banti. Reliance ke sabse bade palon ki timeline dekhiye.", None),
   ("1957 में धागे का व्यापार, 1977 में IPO, और साल 2000 में जामनगर की रिफ़ाइनरी शुरू हुई।", "1957 mein dhaage ka vyapaar, 1977 mein IPO, aur saal 2000 mein Jamnagar ki refinery shuru hui.", {"type": "timeline", "items": [["1957", "Yarn trading begins"], ["1977", "IPO"], ["2000", "Jamnagar refining complex"]]}),
   ("2006 में रिलायंस रिटेल शुरू हुआ, 2016 में जियो आया, और 2020 में मेटा और गूगल जैसी कंपनियों से साझेदारी हुई।", "2006 mein Reliance Retail shuru hua, 2016 mein Jio aaya, aur 2020 mein Meta aur Google jaisi companies se sajhedari hui.", {"type": "timeline", "items": [["2006", "Reliance Retail launched"], ["2016", "Jio launched"], ["2020", "Meta & Google partnerships"]]}),
   ("2021 में नई ऊर्जा का कारोबार घोषित हुआ, और 2023 में जियो फ़ाइनेंशियल और ब्लैकरॉक की साझेदारी बनी।", "2021 mein nayi urja ka karobar ghoshit hua, aur 2023 mein Jio Financial aur BlackRock ki sajhedari bani.", {"type": "timeline", "items": [["2021", "New Energy business announced"], ["2023", "Jio Financial + BlackRock JV"]]}),
   ("धागे से तेल, रिटेल, टेलीकॉम और नई ऊर्जा तक, यही रिलायंस का सफ़र है। कल: इसके आँकड़े।", "Dhaage se tel, retail, telecom aur nayi urja tak, yahi Reliance ka safar hai. Kal: iske aankde.", None)]),

 dict(topic="NUMBERS MADE SIMPLE", title_words=TW(("NUMBERS", 0), ("MADE SIMPLE", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: COMPETITORS", note="Nifty 50 series · Week 1 · Day 5 of 7"),
  caption=_c("Reliance, Day 5: FY26 numbers in plain words 📊", "💰 Revenue: ₹11.76 lakh Cr (up 9.8%)\n⚙️ Operating profit (EBITDA): ₹2.08 lakh Cr\n✅ Net profit: ₹95,610 Cr (up 18.3%)\n\nSource: Reliance FY26 results, year ended Mar 2026.\nThese are reported facts, not a recommendation.\n\n📌 Save this."),
  scenes=[
   ("किसी कंपनी की सेहत समझनी हो, तो तीन आँकड़े काफ़ी हैं: राजस्व, ऑपरेटिंग मुनाफ़ा और नेट मुनाफ़ा।", "Kisi company ki sehat samajhni ho, toh 3 aankde kaafi hain: revenue, operating munafa aur net munafa.", None),
   ("वित्त वर्ष 2026 में रिलायंस का कुल राजस्व करीब 11.76 लाख करोड़ रुपये रहा, पिछले साल से करीब 9.8 प्रतिशत ज़्यादा।", "FY26 mein Reliance ka kul revenue kareeb 11.76 lakh crore rupaye raha, pichhle saal se kareeb 9.8 percent zyada.", {"type": "cards", "items": [["💰", "Revenue", "₹11.76 lakh Cr · up 9.8%"]]}),
   ("कमाई में से खर्च घटाने के बाद ऑपरेटिंग मुनाफ़ा, यानी EBITDA, करीब 2.08 लाख करोड़ रहा।", "Kamai mein se kharch ghatane ke baad operating munafa, yaani EBITDA, kareeb 2.08 lakh crore raha.", {"type": "cards", "items": [["⚙️", "Operating profit (EBITDA)", "₹2.08 lakh Cr"]]}),
   ("और सारे खर्च और टैक्स के बाद नेट मुनाफ़ा करीब 95 हज़ार 610 करोड़ रुपये रहा, यानी करीब 18 प्रतिशत की बढ़त।", "Aur saare kharch aur tax ke baad net munafa kareeb 95 hazaar 610 crore rupaye raha, yaani kareeb 18 percent ki badhat.", {"type": "cards", "items": [["✅", "Net profit", "₹95,610 Cr · up 18.3%"]]}),
   ("ये आँकड़े कंपनी के घोषित नतीजों से हैं, और इनका मतलब सिर्फ़ समझना है, खरीदने या बेचने की सलाह नहीं। कल: प्रतिस्पर्धी।", "Ye aankde company ke ghoshit nateejon se hain, aur inka matlab sirf samajhna hai, kharidne ya bechne ki salah nahin. Kal: pratispardhi.", None)]),

 dict(topic="WHO COMPETES?", title_words=TW(("WHO", 0), ("COMPETES?", 1)),
  cta=dict(a="FOLLOW FOR", b="TOMORROW: RECAP + QUIZ", note="Nifty 50 series · Week 1 · Day 6 of 7"),
  caption=_c("Reliance, Day 6: it's not alone 🥊", "📱 Telecom: Bharti Airtel, Vodafone Idea\n🛒 Retail: DMart, Tata brands, Amazon, Flipkart\n⛽ Refining: Indian Oil and other refiners\n\nThese are the same-space players. No ranking, no opinion.\n\n📌 Save this."),
  scenes=[
   ("हर कारोबार में रिलायंस अकेली नहीं है। देखते हैं हर जगह और कौन है।", "Har karobar mein Reliance akeli nahin hai. Dekhte hain har jagah aur kaun hai.", None),
   ("टेलीकॉम में जियो के सामने भारती एयरटेल और वोडाफ़ोन आइडिया हैं।", "Telecom mein Jio ke saamne Bharti Airtel aur Vodafone Idea hain.", {"type": "cards", "items": [["📱", "Telecom", "Bharti Airtel, Vodafone Idea"]]}),
   ("रिटेल में डीमार्ट, टाटा के ब्रांड, और ऑनलाइन में अमेज़न और फ़्लिपकार्ट हैं।", "Retail mein DMart, Tata ke brands, aur online mein Amazon aur Flipkart hain.", {"type": "cards", "items": [["🛒", "Retail", "DMart, Tata brands"], ["📦", "Online", "Amazon, Flipkart"]]}),
   ("और तेल रिफ़ाइनिंग में इंडियन ऑयल जैसी सरकारी कंपनियाँ भी बड़ी हैं।", "Aur tel refining mein Indian Oil jaisi sarkari companies bhi badi hain.", {"type": "cards", "items": [["⛽", "Refining", "Indian Oil, other refiners"]]}),
   ("कौन बेहतर है, यह हम नहीं कहते, क्योंकि हर कंपनी का मॉडल अलग है। कल: हफ़्ते का रिकैप और क्विज़।", "Kaun behtar hai, yeh hum nahin kehte, kyunki har company ka model alag hai. Kal: hafte ka recap aur quiz.", None)]),

 dict(topic="WEEK RECAP + QUIZ", title_words=TW(("WEEK", 0), ("RECAP + QUIZ", 1)),
  cta=dict(a="NEXT WEEK", b="HDFC BANK", note="Starts Monday · Follow so you don't miss it"),
  caption=_c("Reliance, Day 7: recap + quiz 🧠", "3 things to remember:\n1️⃣ 4 businesses, 1 company\n2️⃣ Jio has the biggest operating profit\n3️⃣ FY26 revenue: ₹11.76 lakh Cr\n\n❓ Which business has the highest EBITDA? Answer in the comments (hint: Day 2).\n\nNext week: HDFC Bank 🏦\n\n📌 Save this series."),
  scenes=[
   ("हफ़्ते भर में हमने रिलायंस को समझा। चलिए, तीन बातें याद करते हैं।", "Hafte bhar mein humne Reliance ko samjha. Chaliye, 3 baatein yaad karte hain.", None),
   ("एक: चार कारोबार, एक कंपनी। दो: ऑपरेटिंग मुनाफ़ा सबसे ज़्यादा जियो का है। तीन: वित्त वर्ष 2026 का राजस्व करीब 11.76 लाख करोड़ रुपये।", "Ek: 4 karobar, ek company. Do: operating munafa sabse zyada Jio ka hai. Teen: FY26 ka revenue kareeb 11.76 lakh crore rupaye.", {"type": "checklist", "items": ["4 engines, 1 company", "Jio: top EBITDA earner", "Revenue: ₹11.76 lakh Cr"]}),
   ("अब एक सवाल: रिलायंस के चार कारोबार में सबसे ज़्यादा EBITDA किसका है? तेल और केमिकल, रिटेल, जियो, या तेल और गैस? जवाब कमेंट में लिखिए। जवाब मंगलवार के रील में है।", "Ab ek sawaal: Reliance ke 4 karobar mein sabse zyada EBITDA kiska hai? Tel aur chemical, retail, Jio, ya tel aur gas? Jawab comment mein likhiye. Jawab mangalwar ke reel mein hai.", {"type": "cards", "items": [["A", "Oil to Chemicals"], ["B", "Retail"], ["C", "Jio"], ["D", "Oil & Gas"]]}),
   ("अगले हफ़्ते सोमवार से: एचडीएफ़सी बैंक की पूरी कहानी। फॉलो कीजिए।", "Agle hafte somwar se: HDFC Bank ki poori kahani. Follow kijiye.", None)]),
]

# ---- animated illustrations (drawn by template_xplain.html). viz item = [art, title, subtitle, keyword spoken when it should appear]
def _illo(*items): return {"type": "illo", "items": [list(i) for i in items]}
def _set(week, day, scene, viz): week[day]["scenes"][scene] = week[day]["scenes"][scene][:2] + (viz,)
_R = RELIANCE
for _d, _a in enumerate(["spool", "coins", "tower", "solar", "chart", "vs", "trophy"]): _R[_d]["art"] = _a
_set(_R, 0, 1, _illo(("spool", "Yarn trading", "Mumbai, 1957")))
_set(_R, 0, 2, _illo(("bell", "Goes public", "IPO in 1977")))
_set(_R, 0, 3, _illo(("factory", "Polyester plant", "Patalganga, early 1980s")))
_set(_R, 0, 4, _illo(("refinery", "Oil to Chemicals", "", "तेल और केमिकल"), ("store", "Retail", "", "रिटेल"), ("tower", "Jio", "", "जियो"), ("rig", "Oil & Gas", "", "तेल व गैस")))
_set(_R, 1, 1, _illo(("refinery", "Oil to Chemicals", "₹6.6 lakh Cr revenue")))
_set(_R, 1, 2, _illo(("store", "Retail", "₹3.7 lakh Cr revenue")))
_set(_R, 1, 3, _illo(("tower", "Jio", "₹1.8 lakh Cr revenue", "जियो"), ("rig", "Oil & Gas", "₹24,000 Cr revenue", "तेल व गैस")))
_set(_R, 1, 4, _illo(("tower", "Jio", "EBITDA ₹76.6k Cr", "जियो सबसे"), ("refinery", "Oil to Chemicals", "EBITDA ₹60.5k Cr", "फिर तेल"), ("store", "Retail", "EBITDA ₹27k Cr", "और रिटेल")))
_set(_R, 2, 1, _illo(("tower", "Jio users", "52 crore+ · 27 crore on 5G")))
_set(_R, 2, 2, _illo(("store", "Retail stores", "20,000+ across India", "स्टोर"), ("cart", "Registered customers", "about 39 crore", "रजिस्टर्ड")))
_set(_R, 2, 3, _illo(("tv", "Reliance Digital", "Electronics", "रिलायंस डिजिटल"), ("dress", "Trends", "Fashion stores", "ट्रेंड्स"), ("bag", "AJIO", "Online fashion", "अजियो"), ("basket", "JioMart", "Grocery", "जियोमार्ट"), ("bottle", "Campa", "Cold drinks", "कैम्पा")))
_set(_R, 3, 1, {"type": "timeline", "items": [["1957", "Yarn trading begins", "spool"], ["1977", "IPO", "bell"], ["2000", "Jamnagar refining complex", "refinery"]]})
_set(_R, 3, 2, {"type": "timeline", "items": [["2006", "Reliance Retail launched", "store"], ["2016", "Jio launched", "tower"], ["2020", "Meta & Google partnerships", "link"]]})
_set(_R, 3, 3, {"type": "timeline", "items": [["2021", "New Energy business announced", "solar"], ["2023", "Jio Financial + BlackRock JV", "coins"]]})
_set(_R, 4, 1, _illo(("coins", "Revenue", "₹11.76 lakh Cr · up 9.8%")))
_set(_R, 4, 2, _illo(("gear", "Operating profit (EBITDA)", "₹2.08 lakh Cr")))
_set(_R, 4, 3, _illo(("chart", "Net profit", "₹95,610 Cr · up 18.3%")))
_set(_R, 5, 1, _illo(("tower", "Telecom", "Bharti Airtel, Vodafone Idea")))
_set(_R, 5, 2, _illo(("store", "Retail", "DMart, Tata brands", "डीमार्ट"), ("cart", "Online", "Amazon, Flipkart", "ऑनलाइन")))
_set(_R, 5, 3, _illo(("pump", "Refining", "Indian Oil, other refiners")))
_set(_R, 6, 2, _illo(("refinery", "A. Oil to Chemicals", "", "तेल और केमिकल"), ("store", "B. Retail", "", "रिटेल"), ("tower", "C. Jio", "", "जियो,"), ("rig", "D. Oil & Gas", "", "तेल और गैस")))

SERIES = {"RELIANCE": RELIANCE}
try:
    import series_banks
    SERIES.update(series_banks.SERIES)
except Exception as _e:
    print("series_banks not loaded:", _e)

def series_info(day):
    """(week_index, day_index, company) for a date, or None before the start."""
    n = (day - START).days
    if n < 0: return None
    w, i = divmod(n, 7)
    return (w, i, ORDER[w] if w < len(ORDER) else None)

def today_script(day):
    """Script for today's 8 PM reel, or None (before the start / no script written yet -> normal 8 PM reel)."""
    info = series_info(day)
    if not info or not info[2] or info[2] not in SERIES: return None
    w, i, name = info
    sc = dict(SERIES[name][i]); sc["label"] = f"NIFTY 50 · WEEK {w + 1}"; sc["company"] = name
    _nm = {"HDFC BANK": "HDFC Bank", "ICICI BANK": "ICICI Bank"}.get(name, name.title())
    sc["subtitle"] = f"{_nm} · Day {i + 1} of 7"
    return sc
