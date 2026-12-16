# -*- coding: utf-8 -*-
"""NIFTY 50 SERIES, weeks 2 and 3: HDFC Bank (Mon 21 Dec 2026) and ICICI Bank (Mon 28 Dec 2026).
Facts only, from the banks' own FY26 results (year ended 31 Mar 2026) and their history pages. No views, no targets, no rankings.
Voice numbers are deliberately rounded (no decimals); the screen shows the exact figure."""
DISC = "\n\nEducational facts only · Not investment advice."
TAGS = "\n\n#nifty50 #stockmarketindia #learnstockmarket #sharemarket #investing #banking #tradestationn"
TW = lambda *a: [(w, i) for w, i in a]
def _c(topic, tail): return topic + "\n\n" + tail + DISC + TAGS
def I(*items): return {"type": "illo", "items": [list(i) for i in items]}
def CARDS(*items): return {"type": "cards", "items": [list(i) for i in items]}
def TL(*items): return {"type": "timeline", "items": [list(i) for i in items]}

# =============================================================== WEEK 2: HDFC BANK
HDFC_BANK = [
 dict(topic="WHO IS HDFC BANK?", title_words=TW(("WHO IS", 0), ("HDFC BANK?", 1)), art="bank",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: HOW IT EARNS", note="Nifty 50 series · Week 2 · Day 1 of 7"),
  caption=_c("HDFC Bank, Day 1: where it started 🏦", "1994: incorporated as HDFC Bank\n1995: licence received, first branch opened, IPO listed on BSE & NSE\n2008: merged with Centurion Bank of Punjab\n2023: parent HDFC Ltd merged into the bank\nToday: 9,689 branches (31 Mar 2026)\n\n📌 Save this series.\n💬 Which bank do you use?"),
  scenes=[
   ("आपके घर में किसी न किसी का इस बैंक में खाता ज़रूर होगा। आज एचडीएफ़सी बैंक की कहानी।", "Aapke ghar mein kisi na kisi ka is bank mein account zaroor hoga. Aaj HDFC Bank ki kahani.", None),
   ("साल 1994 में एचडीएफ़सी को निजी क्षेत्र का बैंक शुरू करने की रिज़र्व बैंक से मंज़ूरी मिली, और एचडीएफ़सी बैंक बना।", "Saal 1994 mein HDFC ko private sector ka bank shuru karne ki Reserve Bank se manzoori mili, aur HDFC Bank bana.", I(("bank", "HDFC Bank incorporated", "August 1994"))),
   ("1995 में बैंक का लाइसेंस मिला और पहली शाखा खुली। उसी दौर में इसका आईपीओ आया और शेयर बीएसई और एनएसई पर लिस्ट हुए।", "1995 mein bank ka licence mila aur pehli shakha khuli. Usi daur mein iska IPO aaya aur shares BSE aur NSE par list hue.", I(("bank", "Licence + first branch", "1995", "शाखा"), ("bell", "IPO and listing", "BSE and NSE", "आईपीओ"))),
   ("2008 में सेंचुरियन बैंक ऑफ़ पंजाब का विलय हुआ, और 2023 में इसकी पैरेंट कंपनी एचडीएफ़सी लिमिटेड भी इसी बैंक में मिल गई।", "2008 mein Centurion Bank of Punjab ka vilay hua, aur 2023 mein iski parent company HDFC Ltd bhi isi bank mein mil gayi.", I(("link", "Centurion Bank of Punjab", "Merged in 2008", "सेंचुरियन"), ("link", "HDFC Ltd", "Merged into the bank, 2023", "एचडीएफ़सी लिमिटेड"))),
   ("आज इसकी नौ हज़ार से ज़्यादा शाखाएँ हैं, और दो लाख से ज़्यादा कर्मचारी। कल देखेंगे कि बैंक कमाता कैसे है। फॉलो कीजिए।", "Aaj iski 9 hazaar se zyada shakhayein hain, aur 2 lakh se zyada karmchari. Kal dekhenge ki bank kamata kaise hai. Follow kijiye.", CARDS(["🏦", "Branches", "9,689 (31 Mar 2026)", "शाखाएँ"], ["👥", "Employees", "2.11 lakh+", "कर्मचारी"]))]),

 dict(topic="HOW A BANK EARNS", title_words=TW(("HOW A BANK", 0), ("EARNS", 1)), art="coins",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: PRODUCTS YOU KNOW", note="Nifty 50 series · Week 2 · Day 2 of 7"),
  caption=_c("HDFC Bank, Day 2: how a bank earns 💰", "1️⃣ You deposit money\n2️⃣ The bank lends it as loans\n3️⃣ Interest earned − interest paid = Net Interest Income\n\nJan–Mar 2026 quarter: NII ₹33,080 Cr, other income ₹13,200 Cr\n\nSource: HDFC Bank results, quarter ended 31 Mar 2026.\n\n📌 Save this."),
  scenes=[
   ("बैंक कमाता कैसे है? इसे आसान शब्दों में समझते हैं।", "Bank kamata kaise hai? Ise aasaan shabdon mein samajhte hain.", None),
   ("आप बैंक में पैसा जमा करते हैं, इसे डिपॉज़िट कहते हैं। बैंक इस पर आपको थोड़ा ब्याज देता है।", "Aap bank mein paisa jama karte hain, ise deposit kehte hain. Bank is par aapko thoda byaj deta hai.", I(("piggy", "Deposits", "Your savings. Bank pays you interest"))),
   ("फिर बैंक यही पैसा लोन के रूप में दूसरों को देता है, जैसे घर, गाड़ी या कारोबार के लिए, और उन पर ब्याज लेता है।", "Phir bank yahi paisa loan ke roop mein doosron ko deta hai, jaise ghar, gaadi ya karobar ke liye, aur un par byaj leta hai.", I(("home", "Loans", "Home, car, business. Bank earns interest"))),
   ("लोन पर मिला ब्याज और जमा पर दिया ब्याज, इन दोनों का फ़र्क बैंक की मुख्य कमाई है। इसे नेट इंटरेस्ट इनकम कहते हैं।", "Loan par mila byaj aur jama par diya byaj, in dono ka fark bank ki mukhya kamai hai. Ise Net Interest Income kehte hain.", CARDS(["🔁", "Net Interest Income", "Interest earned − interest paid"])),
   ("जनवरी से मार्च 2026 की तिमाही में यह करीब 33 हज़ार करोड़ रुपये रही। और कार्ड, फ़ीस जैसी दूसरी कमाई करीब 13 हज़ार करोड़।", "Jan se March 2026 ki timahi mein yeh kareeb 33 hazaar crore rupaye rahi. Aur card, fees jaisi doosri kamai kareeb 13 hazaar crore.", I(("coins", "Net Interest Income", "₹33,080 Cr · Jan–Mar 2026", "तैंतीस"), ("card", "Other income", "₹13,200 Cr · cards, fees", "तेरह"))),
   ("कल देखेंगे एचडीएफ़सी बैंक की वो सेवाएँ जो आप जानते हैं। फॉलो कीजिए।", "Kal dekhenge HDFC Bank ki woh sewayein jo aap jaante hain. Follow kijiye.", None)]),

 dict(topic="PRODUCTS YOU KNOW", title_words=TW(("PRODUCTS", 0), ("YOU KNOW", 1)), art="card",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: BIG MOMENTS", note="Nifty 50 series · Week 2 · Day 3 of 7"),
  caption=_c("HDFC Bank, Day 3: what you already use 💳📱", "💳 Credit & debit cards\n📱 NetBanking & mobile banking app\n💸 PayZapp (payments app)\n🛍️ SmartBuy (rewards & offers)\n🏠 Home, car & personal loans\n\n📌 Save this.\n💬 Which one do you use?"),
  scenes=[
   ("अगर आपका खाता एचडीएफ़सी बैंक में है, तो इनमें से कुछ चीज़ें आपने ज़रूर इस्तेमाल की होंगी।", "Agar aapka account HDFC Bank mein hai, toh inmein se kuch cheezein aapne zaroor istemaal ki hongi.", None),
   ("क्रेडिट कार्ड और डेबिट कार्ड, जो रोज़ की खरीदारी में चलते हैं।", "Credit card aur debit card, jo roz ki kharidari mein chalte hain.", I(("card", "Credit and debit cards", "Everyday payments"))),
   ("नेटबैंकिंग और मोबाइल बैंकिंग ऐप, जिनसे आप घर बैठे पैसे भेज सकते हैं।", "Netbanking aur mobile banking app, jinse aap ghar baithe paise bhej sakte hain.", I(("phone", "NetBanking and mobile app", "Send money from home"))),
   ("पेज़ैप, बैंक का पेमेंट ऐप, और स्मार्टबाय, जहाँ कार्ड से ऑनलाइन खरीदारी पर ऑफ़र मिलते हैं।", "PayZapp, bank ka payment app, aur SmartBuy, jahan card se online kharidari par offers milte hain.", I(("phone", "PayZapp", "Payments app", "पेज़ैप"), ("bag", "SmartBuy", "Rewards and offers portal", "स्मार्टबाय"))),
   ("और घर, गाड़ी और पर्सनल लोन भी, जिनके लिए लोग बैंक जाते हैं।", "Aur ghar, gaadi aur personal loan bhi, jinke liye log bank jaate hain.", I(("home", "Home, car and personal loans", "Borrowing from the bank"))),
   ("आप इनमें से कौन सी सेवा इस्तेमाल करते हैं? कमेंट में बताइए। कल: बैंक के बड़े पल।", "Aap inmein se kaun si seva istemaal karte hain? Comment mein bataiye. Kal: bank ke bade pal.", None)]),

 dict(topic="THE BIG MOMENTS", title_words=TW(("THE BIG", 0), ("MOMENTS", 1)), art="bell",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: THE NUMBERS", note="Nifty 50 series · Week 2 · Day 4 of 7"),
  caption=_c("HDFC Bank, Day 4: the timeline ⏳", "1994 · 1995 · 1999 · 2000 · 2001 · 2008 · 2019 · 2023\nFrom one branch to thousands.\n\nSource: HDFC Bank's own timeline and press release.\n\n📌 Save this."),
  scenes=[
   ("कोई बैंक एक दिन में बड़ा नहीं बनता। एचडीएफ़सी बैंक के बड़े पलों की टाइमलाइन देखिए।", "Koi bank ek din mein bada nahin banta. HDFC Bank ke bade palon ki timeline dekhiye.", None),
   ("1994 में बैंक बना। 1995 में लाइसेंस, पहली शाखा और आईपीओ। और 1999 में नेटबैंकिंग शुरू हुई।", "1994 mein bank bana. 1995 mein licence, pehli shakha aur IPO. Aur 1999 mein netbanking shuru hui.", TL(["1994", "HDFC Bank incorporated", "bank"], ["1995", "Licence, first branch, IPO", "bell"], ["1999", "Real-time NetBanking", "phone"])),
   ("बैंक की अपनी टाइमलाइन के मुताबिक 2000 में एसएमएस वाली मोबाइल बैंकिंग आई, और 2001 में न्यूयॉर्क स्टॉक एक्सचेंज पर लिस्टिंग हुई।", "Bank ki apni timeline ke mutabik 2000 mein SMS wali mobile banking aayi, aur 2001 mein New York Stock Exchange par listing hui.", TL(["2000", "SMS mobile banking", "phone"], ["2001", "Listed on NYSE", "bell"])),
   ("2008 में सेंचुरियन बैंक ऑफ़ पंजाब का विलय हुआ। 2019 में पाँच हज़ारवीं शाखा खुली। और 2023 में एचडीएफ़सी लिमिटेड बैंक में मिल गई।", "2008 mein Centurion Bank of Punjab ka vilay hua. 2019 mein 5 hazaarvi shakha khuli. Aur 2023 mein HDFC Ltd bank mein mil gayi.", TL(["2008", "Merger with Centurion Bank of Punjab", "link"], ["2019", "5,000th branch", "bank"], ["2023", "HDFC Ltd merged into the bank", "link"])),
   ("एक शाखा से हज़ारों शाखाओं तक, यही इस बैंक का सफ़र है। कल: इसके आँकड़े।", "Ek shakha se hazaaron shakhaon tak, yahi is bank ka safar hai. Kal: iske aankde.", None)]),

 dict(topic="NUMBERS MADE SIMPLE", title_words=TW(("NUMBERS", 0), ("MADE SIMPLE", 1)), art="chart",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: COMPETITORS", note="Nifty 50 series · Week 2 · Day 5 of 7"),
  caption=_c("HDFC Bank, Day 5: FY26 numbers in plain words 📊", "💰 Net revenue: ₹1.91 lakh Cr\n✅ Profit after tax: ₹74,670 Cr (up 10.9%)\n🐷 Deposits: ₹31.05 lakh Cr (up 14.4%)\n🏠 Loans (advances): ₹29.6 lakh Cr (up 12.0%)\n\nSource: HDFC Bank results, year ended 31 Mar 2026 (standalone).\nThese are reported facts, not a recommendation.\n\n📌 Save this."),
  scenes=[
   ("बैंक की सेहत समझनी हो, तो तीन चीज़ें देखिए: कमाई, मुनाफ़ा, और जमा व लोन की रकम।", "Bank ki sehat samajhni ho, toh 3 cheezein dekhiye: kamai, munafa, aur jama va loan ki rakam.", None),
   ("वित्त वर्ष 2026 में बैंक की नेट रेवेन्यू, यानी ब्याज और दूसरी कमाई मिलाकर, करीब एक लाख 91 हज़ार करोड़ रुपये रही।", "FY26 mein bank ki net revenue, yaani byaj aur doosri kamai milakar, kareeb 1 lakh 91 hazaar crore rupaye rahi.", I(("coins", "Net revenue", "₹1.91 lakh Cr · FY26"))),
   ("टैक्स के बाद मुनाफ़ा करीब 75 हज़ार करोड़ रुपये रहा, पिछले साल से करीब 11 प्रतिशत ज़्यादा।", "Tax ke baad munafa kareeb 75 hazaar crore rupaye raha, pichhle saal se kareeb 11 percent zyada.", I(("chart", "Profit after tax", "₹74,670 Cr · up 10.9%"))),
   ("31 मार्च 2026 को ग्राहकों की जमा रकम करीब 31 लाख करोड़ रुपये थी, और दिए हुए लोन करीब 30 लाख करोड़।", "31 March 2026 ko grahakon ki jama rakam kareeb 31 lakh crore rupaye thi, aur diye hue loan kareeb 30 lakh crore.", I(("piggy", "Deposits", "₹31.05 lakh Cr · up 14.4%", "deposits"), ("home", "Loans (advances)", "₹29.6 lakh Cr · up 12%", "loan"))),
   ("ये बैंक के घोषित नतीजे हैं, और इनका मकसद सिर्फ़ समझाना है, खरीदने या बेचने की सलाह नहीं। कल: प्रतिस्पर्धी।", "Ye bank ke ghoshit nateeje hain, aur inka maksad sirf samjhana hai, kharidne ya bechne ki salah nahin. Kal: pratispardhi.", None)]),

 dict(topic="WHO COMPETES?", title_words=TW(("WHO", 0), ("COMPETES?", 1)), art="vs",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: RECAP + QUIZ", note="Nifty 50 series · Week 2 · Day 6 of 7"),
  caption=_c("HDFC Bank, Day 6: it's not alone 🥊", "🏦 Private banks: ICICI Bank, Axis Bank, Kotak Mahindra Bank\n🏛️ Public sector: State Bank of India\n\nThese are same-space players. No ranking, no opinion.\n\n📌 Save this."),
  scenes=[
   ("बैंकिंग में एचडीएफ़सी बैंक अकेला नहीं है। देखते हैं और कौन से बड़े नाम हैं।", "Banking mein HDFC Bank akela nahin hai. Dekhte hain aur kaun se bade naam hain.", None),
   ("निजी क्षेत्र में आईसीआईसीआई बैंक, एक्सिस बैंक और कोटक महिंद्रा बैंक हैं।", "Private sector mein ICICI Bank, Axis Bank aur Kotak Mahindra Bank hain.", I(("bank", "ICICI Bank", "Private sector", "आईसीआईसीआई"), ("bank", "Axis Bank", "Private sector", "एक्सिस"), ("bank", "Kotak Mahindra Bank", "Private sector", "कोटक"))),
   ("और सरकारी क्षेत्र में भारतीय स्टेट बैंक, यानी एसबीआई है।", "Aur sarkari kshetra mein Bharatiya State Bank, yaani SBI hai.", I(("bank", "State Bank of India", "Public sector bank"))),
   ("कौन बेहतर है, यह हम नहीं कहते, क्योंकि हर बैंक का मॉडल अलग है। कल: हफ़्ते का रिकैप और क्विज़।", "Kaun behtar hai, yeh hum nahin kehte, kyunki har bank ka model alag hai. Kal: hafte ka recap aur quiz.", None)]),

 dict(topic="WEEK RECAP + QUIZ", title_words=TW(("WEEK", 0), ("RECAP + QUIZ", 1)), art="trophy",
  cta=dict(a="NEXT WEEK", b="ICICI BANK", note="Starts Monday · Follow so you don't miss it"),
  caption=_c("HDFC Bank, Day 7: recap + quiz 🧠", "3 things to remember:\n1️⃣ Incorporated in 1994\n2️⃣ Bank earns the gap between interest on loans and on deposits\n3️⃣ FY26 profit after tax: ₹74,670 Cr\n\n❓ Where does a bank's main income come from? Answer in the comments (hint: Day 2).\n\nNext week: ICICI Bank 🏦\n\n📌 Save this series."),
  scenes=[
   ("हफ़्ते भर में हमने एचडीएफ़सी बैंक को समझा। चलिए, तीन बातें याद करते हैं।", "Hafte bhar mein humne HDFC Bank ko samjha. Chaliye, 3 baatein yaad karte hain.", None),
   ("एक: बैंक 1994 में बना। दो: बैंक जमा पर ब्याज देता है, लोन पर ब्याज लेता है, और दोनों का फ़र्क उसकी मुख्य कमाई है। तीन: वित्त वर्ष 2026 में मुनाफ़ा करीब 75 हज़ार करोड़ रुपये रहा।", "Ek: bank 1994 mein bana. Do: bank jama par byaj deta hai, loan par byaj leta hai, aur dono ka fark uski mukhya kamai hai. Teen: FY26 mein munafa kareeb 75 hazaar crore rupaye raha.", None),
   ("अब एक सवाल: बैंक की मुख्य कमाई किससे आती है? ए, ब्याज के फ़र्क से। बी, सिर्फ़ कार्ड की फ़ीस से। सी, सिर्फ़ एटीएम चार्ज से। डी, सिर्फ़ शेयर बाज़ार से। जवाब कमेंट में लिखिए। जवाब मंगलवार के रील में है।", "Ab ek sawaal: bank ki mukhya kamai kisse aati hai? A, byaj ke fark se. B, sirf card ki fees se. C, sirf ATM charge se. D, sirf share bazaar se. Jawab comment mein likhiye. Jawab Tuesday ke reel mein hai.", I(("coins", "A. The interest gap", "", "ब्याज के फ़र्क"), ("card", "B. Only card fees", "", "कार्ड की फ़ीस"), ("atm", "C. Only ATM charges", "", "एटीएम"), ("chart", "D. Only the stock market", "", "शेयर बाज़ार"))),
   ("अगले हफ़्ते सोमवार से: आईसीआईसीआई बैंक की पूरी कहानी। फॉलो कीजिए।", "Agle hafte somwar se: ICICI Bank ki poori kahani. Follow kijiye.", None)]),
]

# =============================================================== WEEK 3: ICICI BANK
ICICI_BANK = [
 dict(topic="WHO IS ICICI BANK?", title_words=TW(("WHO IS", 0), ("ICICI BANK?", 1)), art="bank",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: HOW IT EARNS", note="Nifty 50 series · Week 3 · Day 1 of 7"),
  caption=_c("ICICI Bank, Day 1: where it started 🏦", "1955: ICICI formed, at the initiative of the World Bank\n1994: ICICI Bank incorporated\n1999: first Indian company listed on the NYSE\n2002: ICICI and two retail finance companies merged into the bank\nToday: 7,511 branches (31 Mar 2026)\n\n📌 Save this series.\n💬 Do you have an ICICI account?"),
  scenes=[
   ("एटीएम से लेकर मोबाइल ऐप तक, आईसीआईसीआई बैंक का नाम आपने ज़रूर सुना होगा। आज इसकी कहानी।", "ATM se lekar mobile app tak, ICICI Bank ka naam aapne zaroor suna hoga. Aaj iski kahani.", None),
   ("शुरुआत बैंक से नहीं, 1955 में आईसीआईसीआई नाम की संस्था से हुई। इसे वर्ल्ड बैंक की पहल पर, भारत सरकार और भारतीय उद्योग के साथ मिलकर बनाया गया।", "Shuruaat bank se nahin, 1955 mein ICICI naam ki sanstha se hui. Ise World Bank ki pahal par, Bharat sarkar aur Bharatiya udyog ke saath milkar banaya gaya.", I(("bank", "ICICI formed", "1955 · World Bank's initiative"))),
   ("1994 में आईसीआईसीआई बैंक बना, ग्रुप के हिस्से के रूप में। और 1999 में आईसीआईसीआई न्यूयॉर्क स्टॉक एक्सचेंज में लिस्ट होने वाली पहली भारतीय कंपनी बनी।", "1994 mein ICICI Bank bana, group ke hisse ke roop mein. Aur 1999 mein ICICI New York Stock Exchange mein list hone wali pehli Bharatiya company bani.", I(("bank", "ICICI Bank incorporated", "1994", "बैंक बना"), ("bell", "Listed on the NYSE", "1999 · first Indian company", "न्यूयॉर्क"))),
   ("फिर 2002 में आईसीआईसीआई और उसकी दो रिटेल फ़ाइनेंस कंपनियाँ बैंक में मिल गईं, और पूरा कारोबार एक ही जगह आ गया।", "Phir 2002 mein ICICI aur uski do retail finance companies bank mein mil gayin, aur poora karobar ek hi jagah aa gaya.", I(("link", "Merger into ICICI Bank", "2002 · wholesale + retail in one bank"))),
   ("आज बैंक की साढ़े सात हज़ार से ज़्यादा शाखाएँ हैं। कल देखेंगे कि बैंक कमाता कैसे है। फॉलो कीजिए।", "Aaj bank ki saade saat hazaar se zyada shakhayein hain. Kal dekhenge ki bank kamata kaise hai. Follow kijiye.", CARDS(["🏦", "Branches", "7,511 (31 Mar 2026)"], ["🏧", "ATMs + cash recyclers", "12,087"]))]),

 dict(topic="HOW THE BANK EARNS", title_words=TW(("HOW THE BANK", 0), ("EARNS", 1)), art="coins",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: PRODUCTS YOU KNOW", note="Nifty 50 series · Week 3 · Day 2 of 7"),
  caption=_c("ICICI Bank, Day 2: how it earns 💰", "1️⃣ Deposits come in\n2️⃣ Loans go out\n3️⃣ Interest earned − interest paid = Net Interest Income\n\nFY26: Net Interest Income ₹88,075 Cr\nJan–Mar 2026 quarter: ₹22,979 Cr\n\nSource: ICICI Bank performance review, year ended 31 Mar 2026.\n\n📌 Save this."),
  scenes=[
   ("एक बैंक का पैसा आता कहाँ से है और जाता कहाँ है? आसान भाषा में देखते हैं।", "Ek bank ka paisa aata kahan se hai aur jaata kahan hai? Aasaan bhasha mein dekhte hain.", None),
   ("लोग बैंक में पैसा जमा करते हैं, इसे डिपॉज़िट कहते हैं। 31 मार्च 2026 को आईसीआईसीआई बैंक के पास करीब 18 लाख करोड़ रुपये की जमा रकम थी।", "Log bank mein paisa jama karte hain, ise deposit kehte hain. 31 March 2026 ko ICICI Bank ke paas kareeb 18 lakh crore rupaye ki jama rakam thi.", I(("piggy", "Deposits", "₹17.95 lakh Cr · 31 Mar 2026"))),
   ("बैंक यही पैसा लोन के रूप में देता है, जो उस दिन करीब साढ़े पंद्रह लाख करोड़ रुपये था।", "Bank yahi paisa loan ke roop mein deta hai, jo us din kareeb saade pandrah lakh crore rupaye tha.", I(("home", "Loans (advances)", "₹15.54 lakh Cr · 31 Mar 2026"))),
   ("लोन पर मिले ब्याज और जमा पर दिए ब्याज का फ़र्क नेट इंटरेस्ट इनकम कहलाता है। वित्त वर्ष 2026 में यह करीब 88 हज़ार करोड़ रुपये रही।", "Loan par mile byaj aur jama par diye byaj ka fark Net Interest Income kehlata hai. FY26 mein yeh kareeb 88 hazaar crore rupaye rahi.", CARDS(["🔁", "Net Interest Income", "₹88,075 Cr · FY26"])),
   ("जनवरी से मार्च 2026 की तिमाही में यह करीब 23 हज़ार करोड़ रुपये रही। कल: आईसीआईसीआई बैंक की वो सेवाएँ जो आप जानते हैं। फॉलो कीजिए।", "Jan se March 2026 ki timahi mein yeh kareeb 23 hazaar crore rupaye rahi. Kal: ICICI Bank ki woh sewayein jo aap jaante hain. Follow kijiye.", None)]),

 dict(topic="PRODUCTS YOU KNOW", title_words=TW(("PRODUCTS", 0), ("YOU KNOW", 1)), art="phone",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: BIG MOMENTS", note="Nifty 50 series · Week 3 · Day 3 of 7"),
  caption=_c("ICICI Bank, Day 3: what you already use 📱💳", "📱 iMobile Pay (mobile banking app)\n💼 InstaBIZ (app for business banking)\n💳 Credit & debit cards\n🏠 Home, car & personal loans\n🛡️ Group companies in insurance & mutual funds: ICICI Prudential Life, ICICI Lombard, ICICI Prudential AMC\n\n📌 Save this.\n💬 Which one do you use?"),
  scenes=[
   ("आपके फ़ोन में या आपके बटुए में आईसीआईसीआई बैंक की कोई न कोई चीज़ ज़रूर हो सकती है। देखिए।", "Aapke phone mein ya aapke batue mein ICICI Bank ki koi na koi cheez zaroor ho sakti hai. Dekhiye.", None),
   ("आईमोबाइल पे, बैंक का मोबाइल ऐप, जिससे पैसे भेजना और बिल भरना आसान होता है।", "iMobile Pay, bank ka mobile app, jisse paise bhejna aur bill bharna aasaan hota hai.", I(("phone", "iMobile Pay", "Mobile banking app"))),
   ("छोटे कारोबारियों के लिए इंस्टाबिज़ नाम का बिज़नेस बैंकिंग ऐप भी है।", "Chhote karobariyon ke liye InstaBIZ naam ka business banking app bhi hai.", I(("store", "InstaBIZ", "Business banking app"))),
   ("क्रेडिट कार्ड और डेबिट कार्ड, और घर, गाड़ी और पर्सनल लोन भी आम सेवाओं में आते हैं।", "Credit card aur debit card, aur ghar, gaadi aur personal loan bhi aam sewaon mein aate hain.", I(("card", "Credit and debit cards", "Everyday payments", "card"), ("home", "Home, car, personal loans", "Borrowing", "loan"))),
   ("ग्रुप में बीमा और म्यूचुअल फ़ंड की कंपनियाँ भी हैं: आईसीआईसीआई प्रूडेंशियल लाइफ़, आईसीआईसीआई लोम्बार्ड, और आईसीआईसीआई प्रूडेंशियल एएमसी।", "Group mein bima aur mutual fund ki companies bhi hain: ICICI Prudential Life, ICICI Lombard, aur ICICI Prudential AMC.", I(("shield", "ICICI Prudential Life", "Life insurance", "लाइफ़"), ("shield", "ICICI Lombard", "General insurance", "लोम्बार्ड"), ("coins", "ICICI Prudential AMC", "Mutual funds", "एएमसी"))),
   ("आप इनमें से क्या इस्तेमाल करते हैं? कमेंट में बताइए। कल: बैंक के बड़े पल।", "Aap inmein se kya istemaal karte hain? Comment mein bataiye. Kal: bank ke bade pal.", None)]),

 dict(topic="THE BIG MOMENTS", title_words=TW(("THE BIG", 0), ("MOMENTS", 1)), art="bell",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: THE NUMBERS", note="Nifty 50 series · Week 3 · Day 4 of 7"),
  caption=_c("ICICI Bank, Day 4: the timeline ⏳", "1955 · 1994 · 1999 · 2002 · 2026\nFrom a development institution to a full-service bank.\n\nSource: ICICI Bank history page and FY26 performance review.\n\n📌 Save this."),
  scenes=[
   ("आईसीआईसीआई बैंक का सफ़र बैंक बनने से बहुत पहले शुरू हुआ था। टाइमलाइन देखिए।", "ICICI Bank ka safar bank banne se bahut pehle shuru hua tha. Timeline dekhiye.", None),
   ("1955 में आईसीआईसीआई बनी। 1994 में आईसीआईसीआई बैंक बना। और 1999 में न्यूयॉर्क स्टॉक एक्सचेंज में लिस्टिंग हुई।", "1955 mein ICICI bani. 1994 mein ICICI Bank bana. Aur 1999 mein New York Stock Exchange mein listing hui.", TL(["1955", "ICICI formed (World Bank initiative)", "bank"], ["1994", "ICICI Bank incorporated", "bank"], ["1999", "Listed on the NYSE", "bell"])),
   ("2002 में आईसीआईसीआई और दो रिटेल फ़ाइनेंस कंपनियाँ बैंक में मिलीं। और वित्त वर्ष 2026 में बैंक ने 528 नई शाखाएँ जोड़ीं।", "2002 mein ICICI aur do retail finance companies bank mein milin. Aur FY26 mein bank ne 528 nayi shakhayein jodin.", TL(["2002", "ICICI merged into ICICI Bank", "link"], ["FY26", "528 new branches added", "bank"])),
   ("एक संस्था से देश भर के बैंक तक, यही इसका सफ़र है। कल: इसके आँकड़े।", "Ek sanstha se desh bhar ke bank tak, yahi iska safar hai. Kal: iske aankde.", None)]),

 dict(topic="NUMBERS MADE SIMPLE", title_words=TW(("NUMBERS", 0), ("MADE SIMPLE", 1)), art="chart",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: COMPETITORS", note="Nifty 50 series · Week 3 · Day 5 of 7"),
  caption=_c("ICICI Bank, Day 5: FY26 numbers in plain words 📊", "✅ Profit after tax: ₹50,147 Cr (up 6.2%)\n🔁 Net Interest Income: ₹88,075 Cr\n🐷 Deposits: ₹17.95 lakh Cr (up 11.4%)\n🏠 Loans: ₹15.54 lakh Cr (up 15.8%)\n\nSource: ICICI Bank performance review, year ended 31 Mar 2026.\nThese are reported facts, not a recommendation.\n\n📌 Save this."),
  scenes=[
   ("बैंक के आँकड़े समझने के लिए चार चीज़ें काफ़ी हैं: मुनाफ़ा, ब्याज की कमाई, जमा और लोन।", "Bank ke aankde samajhne ke liye 4 cheezein kaafi hain: munafa, byaj ki kamai, jama aur loan.", None),
   ("वित्त वर्ष 2026 में आईसीआईसीआई बैंक का टैक्स के बाद मुनाफ़ा करीब 50 हज़ार करोड़ रुपये रहा, पिछले साल से करीब 6 प्रतिशत ज़्यादा।", "FY26 mein ICICI Bank ka tax ke baad munafa kareeb 50 hazaar crore rupaye raha, pichhle saal se kareeb 6 percent zyada.", I(("chart", "Profit after tax", "₹50,147 Cr · up 6.2%"))),
   ("नेट इंटरेस्ट इनकम, यानी ब्याज की कमाई, करीब 88 हज़ार करोड़ रुपये रही।", "Net Interest Income, yaani byaj ki kamai, kareeb 88 hazaar crore rupaye rahi.", I(("coins", "Net Interest Income", "₹88,075 Cr · FY26"))),
   ("31 मार्च 2026 को जमा रकम करीब 18 लाख करोड़ रुपये थी, पिछले साल से करीब 11 प्रतिशत ज़्यादा। और लोन करीब साढ़े पंद्रह लाख करोड़, करीब 16 प्रतिशत ज़्यादा।", "31 March 2026 ko jama rakam kareeb 18 lakh crore rupaye thi, pichhle saal se kareeb 11 percent zyada. Aur loan kareeb saade pandrah lakh crore, kareeb 16 percent zyada.", I(("piggy", "Deposits", "₹17.95 lakh Cr · up 11.4%", "deposits"), ("home", "Loans", "₹15.54 lakh Cr · up 15.8%", "loan"))),
   ("ये बैंक के घोषित नतीजे हैं, और इनका मकसद सिर्फ़ समझाना है, खरीदने या बेचने की सलाह नहीं। कल: प्रतिस्पर्धी।", "Ye bank ke ghoshit nateeje hain, aur inka maksad sirf samjhana hai, kharidne ya bechne ki salah nahin. Kal: pratispardhi.", None)]),

 dict(topic="WHO COMPETES?", title_words=TW(("WHO", 0), ("COMPETES?", 1)), art="vs",
  cta=dict(a="FOLLOW FOR", b="TOMORROW: RECAP + QUIZ", note="Nifty 50 series · Week 3 · Day 6 of 7"),
  caption=_c("ICICI Bank, Day 6: it's not alone 🥊", "🏦 Private banks: HDFC Bank, Axis Bank, Kotak Mahindra Bank\n🏛️ Public sector: State Bank of India\n\nThese are same-space players. No ranking, no opinion.\n\n📌 Save this."),
  scenes=[
   ("आईसीआईसीआई बैंक के सामने भी कई बड़े नाम हैं। देखते हैं कौन-कौन।", "ICICI Bank ke saamne bhi kai bade naam hain. Dekhte hain kaun-kaun.", None),
   ("निजी क्षेत्र में एचडीएफ़सी बैंक, एक्सिस बैंक और कोटक महिंद्रा बैंक हैं।", "Private sector mein HDFC Bank, Axis Bank aur Kotak Mahindra Bank hain.", I(("bank", "HDFC Bank", "Private sector", "एचडीएफ़सी"), ("bank", "Axis Bank", "Private sector", "एक्सिस"), ("bank", "Kotak Mahindra Bank", "Private sector", "कोटक"))),
   ("और सरकारी क्षेत्र में भारतीय स्टेट बैंक, यानी एसबीआई है।", "Aur sarkari kshetra mein Bharatiya State Bank, yaani SBI hai.", I(("bank", "State Bank of India", "Public sector bank"))),
   ("कौन बेहतर है, यह हम नहीं कहते, क्योंकि हर बैंक का मॉडल अलग है। कल: हफ़्ते का रिकैप और क्विज़।", "Kaun behtar hai, yeh hum nahin kehte, kyunki har bank ka model alag hai. Kal: hafte ka recap aur quiz.", None)]),

 dict(topic="WEEK RECAP + QUIZ", title_words=TW(("WEEK", 0), ("RECAP + QUIZ", 1)), art="trophy",
  cta=dict(a="FOLLOW FOR", b="MORE NIFTY 50 COMPANIES", note="Nifty 50 series · Week 3 · Day 7 of 7"),
  caption=_c("ICICI Bank, Day 7: recap + quiz 🧠", "3 things to remember:\n1️⃣ ICICI was formed in 1955; ICICI Bank in 1994\n2️⃣ Net Interest Income = interest earned − interest paid\n3️⃣ FY26 profit after tax: ₹50,147 Cr\n\n❓ ICICI was formed in 1955 at whose initiative? Answer in the comments (hint: Day 1).\n\nMore Nifty 50 companies coming up 🏦\n\n📌 Save this series."),
  scenes=[
   ("हफ़्ते भर में हमने आईसीआईसीआई बैंक को समझा। चलिए, तीन बातें याद करते हैं।", "Hafte bhar mein humne ICICI Bank ko samjha. Chaliye, 3 baatein yaad karte hain.", None),
   ("एक: आईसीआईसीआई 1955 में बनी, और आईसीआईसीआई बैंक 1994 में। दो: नेट इंटरेस्ट इनकम यानी ब्याज की कमाई, घटा ब्याज का खर्च। तीन: वित्त वर्ष 2026 में मुनाफ़ा करीब 50 हज़ार करोड़ रुपये रहा।", "Ek: ICICI 1955 mein bani, aur ICICI Bank 1994 mein. Do: Net Interest Income yaani byaj ki kamai, ghata byaj ka kharch. Teen: FY26 mein munafa kareeb 50 hazaar crore rupaye raha.", None),
   ("अब एक सवाल: 1955 में आईसीआईसीआई किसकी पहल पर बनी? ए, वर्ल्ड बैंक। बी, रिज़र्व बैंक। सी, एलआईसी। डी, सेबी। जवाब कमेंट में लिखिए। जवाब सोमवार के रील में है।", "Ab ek sawaal: 1955 mein ICICI kiski pahal par bani? A, World Bank. B, Reserve Bank. C, LIC. D, SEBI. Jawab comment mein likhiye. Jawab Monday ke reel mein hai.", I(("bank", "A. World Bank", "", "वर्ल्ड बैंक"), ("bank", "B. Reserve Bank", "", "रिज़र्व बैंक"), ("shield", "C. LIC", "", "एलआईसी"), ("chart", "D. SEBI", "", "सेबी"))),
   ("इस सीरीज़ में आगे और निफ्टी पचास कंपनियाँ आएँगी। फॉलो कीजिए।", "Is series mein aage aur Nifty 50 companies aayengi. Follow kijiye.", None)]),
]

SERIES = {"HDFC BANK": HDFC_BANK, "ICICI BANK": ICICI_BANK}
