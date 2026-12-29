"""Hindi narration + animation recipe for each 8 PM lesson. Keys match EDU_LESSONS titles in content_engine.py."""

TAGS = ("#TradingTips #PriceAction #Nifty50 #BankNifty #StockMarketIndia #TradingReels #HindiTrading "
        "#TraderMindset #RiskManagement #LearnTrading #DayTrading #SwingTrading #StockMarket #Investing")

SCRIPTS = {
    "THE 1:3 RISK-REWARD FORMULA": {
        "kind": "generic", "plabel": "RISK : REWARD · EXAMPLE",
        "title": "1:3 रिस्क-रिवॉर्ड फ़ॉर्मूला", "subtitle": "प्रो ट्रेडर ब्लूप्रिंट",
        "title_words": [("1:3", 1), ("रिस्क-रिवॉर्ड", 0), ("फ़ॉर्मूला", 1)],
        "takeaway": "1:3 पर 10 में से सिर्फ़ 4 ट्रेड जीतकर भी आप +6R में रहते हैं।",
        "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
        "scenes": [
            "क्या आप जानते हैं, पैसा कमाने के लिए ज़्यादातर ट्रेड जीतना ज़रूरी नहीं है?",
            "सबसे पहले स्टॉप लॉस तय कीजिए। अगर स्टॉप नहीं बन रहा, तो ट्रेड मत लीजिए।",
            "कम से कम एक अनुपात दो रखिए। स्टॉप चालीस पॉइंट का है, तो टारगेट अस्सी पॉइंट से ऊपर होना चाहिए।",
            "एक अनुपात तीन पर, दस में से सिर्फ़ चार ट्रेड जीतने पर भी आप छह आर के फ़ायदे में रहते हैं।",
            "जीतने की दर नहीं, अपने अनुपात को बचाइए। रोज़ ऐसे ट्रेडिंग सबक के लिए फॉलो कीजिए।",
        ],
        "viz": [None,
                {"type": "rr", "risk": 40, "reward": 0, "note": "STOP पहले, एंट्री बाद में"},
                {"type": "rr", "risk": 40, "reward": 80, "ratio": "1 : 2", "note": "कम से कम 1 : 2"},
                {"type": "bars", "seq": [0, 1, 0, 0, 1, 0, 1, 0, 1, 0], "win_r": 3, "loss_r": 1},
                None],
        "caption": ("पैसा कमाने के लिए ज़्यादातर ट्रेड जीतना ज़रूरी नहीं 👇\n\n"
                    "1️⃣ पहले स्टॉप लॉस तय करें, फिर एंट्री।\n2️⃣ कम से कम 1:2 का रिस्क-रिवॉर्ड रखें।\n"
                    "3️⃣ 1:3 पर 10 में से 4 ट्रेड जीतकर भी +6R का फ़ायदा।\n\n"
                    "📌 इसे सेव करें और अगले ट्रेड से पहले देखें।\n💬 आपका नंबर वन ट्रेडिंग रूल क्या है? कमेंट करें!"),
    },
    "POSITION SIZING 101": {
        "kind": "generic", "plabel": "POSITION SIZE · EXAMPLE",
        "title": "पोज़ीशन साइज़िंग 101", "subtitle": "पहले बचिए, फिर कमाइए",
        "title_words": [("पोज़ीशन", 0), ("साइज़िंग", 0), ("101", 1)],
        "takeaway": "ज़्यादातर अकाउंट खराब सेटअप से नहीं, ज़रूरत से बड़ी पोज़ीशन से डूबते हैं।",
        "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
        "scenes": [
            "एक ही फ़ॉर्मूला तय करता है कि आप ट्रेडिंग का पहला साल बचा पाएँगे या नहीं।",
            "हर ट्रेड में सिर्फ़ एक प्रतिशत रिस्क लीजिए। दो लाख की पूँजी पर, ये दो हज़ार रुपये से ज़्यादा नहीं।",
            "क्वांटिटी स्टॉप से तय होती है। स्टॉप चौड़ा है, तो शेयर कम लीजिए, रिस्क वही रखिए।",
            "दिन का नुकसान दो से तीन प्रतिशत पर पहुँचे, तो ट्रेडिंग बंद कर दीजिए। कल मार्केट फिर खुलेगा।",
            "बड़ी पोज़ीशन नहीं, सही पोज़ीशन आपको मार्केट में टिकाए रखती है। फॉलो कीजिए रोज़ के सबक के लिए।",
        ],
        "viz": [None,
                {"type": "formula", "lines": ["कैपिटल  ₹2,00,000", "× रिस्क  1%", "= ₹2,000 मैक्स लॉस"]},
                {"type": "formula", "lines": ["एंट्री ₹500 · स्टॉप ₹490", "रिस्क = ₹10 प्रति शेयर", "₹2,000 ÷ ₹10 = 200 शेयर"]},
                {"type": "meter", "value": 3, "limit": 3, "stamp": "आज बस!"},
                None],
        "caption": ("एक फ़ॉर्मूला जो आपका अकाउंट बचा सकता है 👇\n\n"
                    "1️⃣ हर ट्रेड में सिर्फ़ 1% रिस्क (₹2 लाख पर ₹2,000)।\n"
                    "2️⃣ क्वांटिटी = रिस्क ₹ ÷ (एंट्री − स्टॉप)।\n3️⃣ दिन का नुकसान 2–3% हो तो ट्रेडिंग बंद।\n\n"
                    "📌 सेव करें, अगले ट्रेड से पहले कैलकुलेट करें।\n💬 आप कितना रिस्क लेते हैं? बताइए!"),
    },
    "SUPPORT IS A ZONE, NOT A LINE": {
        "kind": "zone", "plabel": "PRICE ACTION · ILLUSTRATION",
        "title": "सपोर्ट एक ज़ोन है, लाइन नहीं", "subtitle": "स्टॉप लॉस हिट होना बंद करें",
        "title_words": [("सपोर्ट", 0), ("एक", 0), ("ज़ोन", 1), ("है,", 1), ("लाइन", 0), ("नहीं", 1)],
        "takeaway": "ज़ोन पर कीमत की प्रतिक्रिया को ट्रेड कीजिए, अंदाज़े को नहीं।",
        "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
        "scenes": [
            "क्या आपका स्टॉप लॉस हर बार, मार्केट पलटने से ठीक पहले हिट हो जाता है?",
            "कीमत गिरती है, और खरीदार बार-बार उसी इलाके में आ जाते हैं।",
            "यही सपोर्ट है। लेकिन ये एक ज़ोन है, कोई पतली लाइन नहीं। टच गिनिए। एक। दो। तीन।",
            "अब कन्फर्मेशन कैंडल का इंतज़ार कीजिए। उसके बाद एंट्री लीजिए, स्टॉप लॉस ज़ोन के ठीक नीचे रखिए, और टारगेट अगले लेवल पर।",
            "ज़ोन पर कीमत की प्रतिक्रिया को ट्रेड कीजिए, अंदाज़े को नहीं। रोज़ ऐसे ट्रेडिंग सबक के लिए फॉलो कीजिए।",
        ],
        "viz": [None, None, None, None, None],
        "caption": ("क्या आपका स्टॉप लॉस मार्केट पलटने से ठीक पहले हिट हो जाता है? 👇\n\n"
                    "1️⃣ सपोर्ट एक ज़ोन है, पतली लाइन नहीं।\n2️⃣ ज़ोन के टच गिनिए और कन्फर्मेशन कैंडल का इंतज़ार कीजिए।\n"
                    "3️⃣ स्टॉप लॉस ज़ोन के ठीक नीचे, टारगेट अगले लेवल पर।\n\n"
                    "📌 सेव करें।\n💬 आपका स्टॉप सबसे ज़्यादा कहाँ हिट होता है? कमेंट करें!"),
    },
    "STOP REVENGE TRADING": {
        "kind": "generic", "plabel": "TRADING PSYCHOLOGY",
        "title": "रिवेंज ट्रेडिंग बंद कीजिए", "subtitle": "ट्रेडिंग साइकोलॉजी",
        "title_words": [("रिवेंज", 1), ("ट्रेडिंग", 0), ("बंद", 1), ("कीजिए", 0)],
        "takeaway": "मार्केट आपका नुकसान आपको वापस नहीं लौटाएगा। प्रोसेस को लौटाइए।",
        "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
        "scenes": [
            "अकाउंट डुबाने का सबसे तेज़ तरीका, किसी चार्ट पैटर्न में नहीं छिपा है।",
            "लगातार दो लॉस हों, तो टर्मिनल बंद कीजिए। तीस मिनट टहलकर आइए।",
            "हर ट्रेड लिखिए: एंट्री, स्टॉप, टारगेट और अपना मूड। गलतियों के पैटर्न जल्दी दिख जाते हैं।",
            "ट्रेड को प्रोसेस से परखिए, प्रॉफ़िट से नहीं। प्लान फ़ॉलो किया, स्टॉप लगाया, साइज़ सही रखा।",
            "मार्केट आपका नुकसान वापस नहीं लौटाएगा। रोज़ ऐसे सबक के लिए फॉलो कीजिए।",
        ],
        "viz": [None,
                {"type": "losses", "minutes": 30},
                {"type": "journal", "rows": [["ENTRY", "₹500"], ["STOP", "₹490"], ["TARGET", "₹530"], ["MOOD", "शांत / गुस्सा?"]]},
                {"type": "checklist", "items": ["प्लान फ़ॉलो किया", "स्टॉप लगाया", "साइज़ सही रखा"]},
                None],
        "caption": ("अकाउंट डुबाने का सबसे तेज़ तरीका 👇 रिवेंज ट्रेडिंग!\n\n"
                    "1️⃣ लगातार 2 लॉस के बाद 30 मिनट का ब्रेक।\n2️⃣ हर ट्रेड जर्नल में लिखें: एंट्री, स्टॉप, टारगेट, मूड।\n"
                    "3️⃣ ट्रेड को प्रोसेस से परखें, प्रॉफ़िट से नहीं।\n\n📌 सेव करें।\n💬 आपने आख़िरी बार रिवेंज ट्रेड कब किया था?"),
    },
    "BREAKOUT OR TRAP?": {
        "kind": "generic", "plabel": "BREAKOUT · EXAMPLE",
        "title": "ब्रेकआउट या ट्रैप?", "subtitle": "वॉल्यूम सच बताता है",
        "title_words": [("ब्रेकआउट", 0), ("या", 0), ("ट्रैप?", 1)],
        "takeaway": "बिना वॉल्यूम का ब्रेकआउट, सिर्फ़ एक अफ़वाह है।",
        "cta": "रोज़ के ट्रेडिंग सबक के लिए फॉलो करें", "foot": "सिर्फ़ शैक्षिक जानकारी · निवेश सलाह नहीं",
        "scenes": [
            "असली ब्रेकआउट और बुल ट्रैप में फ़र्क कैसे पहचानें?",
            "वॉल्यूम देखिए। असली ब्रेकआउट में वॉल्यूम औसत से काफ़ी ज़्यादा होता है।",
            "रीटेस्ट का इंतज़ार कीजिए। मज़बूत ब्रेकआउट अक्सर टूटे हुए लेवल पर लौटकर टिकता है।",
            "जो कैंडल रेज़िस्टेंस के ऊपर जाकर नीचे बंद हो, वो सिग्नल नहीं, चेतावनी है।",
            "बिना वॉल्यूम का ब्रेकआउट, सिर्फ़ एक अफ़वाह है। रोज़ के सबक के लिए फॉलो कीजिए।",
        ],
        "viz": [None, {"type": "brk", "mode": "vol"}, {"type": "brk", "mode": "retest"}, {"type": "brk", "mode": "trap"}, None],
        "caption": ("असली ब्रेकआउट या बुल ट्रैप? 👇\n\n1️⃣ वॉल्यूम औसत से ज़्यादा हो।\n"
                    "2️⃣ रीटेस्ट पर लेवल टिके।\n3️⃣ रेज़िस्टेंस के ऊपर जाकर नीचे बंद होने वाली कैंडल एक चेतावनी है।\n\n"
                    "📌 सेव करें।\n💬 आपने कौन-सा ट्रैप सबसे ज़्यादा झेला है?"),
    },
}


# Roman Hinglish subtitles shown on screen (one line per scene, same order as "scenes"). The voice stays Hindi.
SUBS = {
    "THE 1:3 RISK-REWARD FORMULA": [
        "Kya aap jaante hain, paisa kamaane ke liye zyaadatar trade jeetna zaroori nahi hai?",
        "Sabse pehle stop loss tay kijiye. Agar stop nahi ban raha, toh trade mat lijiye.",
        "Kam se kam 1 ratio 2 rakhiye. Stop 40 point ka hai, toh target 80 point se upar hona chahiye.",
        "1 ratio 3 par, 10 mein se sirf 4 trade jeetne par bhi aap 6R ke faayde mein rehte hain.",
        "Jeetne ki dar nahi, apne ratio ko bachaiye. Roz aise trading sabak ke liye follow kijiye.",
    ],
    "POSITION SIZING 101": [
        "Ek hi formula tay karta hai ki aap trading ka pehla saal bacha paayenge ya nahi.",
        "Har trade mein sirf 1 percent risk lijiye. 2 lakh ki poonji par, ye 2 hazaar rupaye se zyaada nahi.",
        "Quantity stop se tay hoti hai. Stop chaudaa hai, toh share kam lijiye, risk wahi rakhiye.",
        "Din ka nuksaan 2 se 3 percent par pahunche, toh trading band kar dijiye. Kal market phir khulega.",
        "Badi position nahi, sahi position aapko market mein tikaye rakhti hai. Roz ke sabak ke liye follow kijiye.",
    ],
    "SUPPORT IS A ZONE, NOT A LINE": [
        "Kya aapka stop loss har baar, market palatne se theek pehle hit ho jaata hai?",
        "Keemat girti hai, aur kharidaar baar-baar usi ilaake mein aa jaate hain.",
        "Yahi support hai. Lekin ye ek zone hai, koi patli line nahi. Touch giniye. Ek. Do. Teen.",
        "Ab confirmation candle ka intezaar kijiye. Uske baad entry lijiye, stop zone ke theek neeche rakhiye, aur target agle level par.",
        "Zone par keemat ki pratikriya ko trade kijiye, andaze ko nahi. Roz aise trading sabak ke liye follow kijiye.",
    ],
    "STOP REVENGE TRADING": [
        "Account doobane ka sabse tez tareeka, kisi chart pattern mein nahi chhipa hai.",
        "Lagaataar do loss hon, toh terminal band kijiye. Tees minute tehal kar aaiye.",
        "Har trade likhiye: entry, stop, target aur apna mood. Galatiyon ke pattern jaldi dikh jaate hain.",
        "Trade ko process se parakhiye, profit se nahi. Plan follow kiya, stop lagaya, size sahi rakha.",
        "Market aapka nuksaan wapas nahi lautayega. Roz aise sabak ke liye follow kijiye.",
    ],
    "BREAKOUT OR TRAP?": [
        "Asli breakout aur bull trap mein farq kaise pehchaanein?",
        "Volume dekhiye. Asli breakout mein volume average se kaafi zyaada hota hai.",
        "Retest ka intezaar kijiye. Mazboot breakout aksar toote hue level par lautkar tikta hai.",
        "Jo candle resistance ke upar jaakar neeche band ho, woh signal nahi, chetavani hai.",
        "Bina volume ka breakout, sirf ek afwaah hai. Roz ke sabak ke liye follow kijiye.",
    ],
}


# ---------------------------------------------------------------- ENGLISH version (default). Same animations, English voice + captions.
TAGS_EN = ("#TradingTips #PriceAction #Nifty50 #BankNifty #StockMarketIndia #TradingReels "
           "#TraderMindset #RiskManagement #LearnTrading #DayTrading #SwingTrading #StockMarket #Investing")
_CTA = "FOLLOW FOR DAILY TRADING LESSONS"
_FOOT = "Educational content only · Not investment advice"

SCRIPTS_EN = {
    "THE 1:3 RISK-REWARD FORMULA": {
        "kind": "generic", "plabel": "RISK : REWARD · EXAMPLE",
        "title": "THE 1:3 RISK-REWARD FORMULA", "subtitle": "Pro Trader Blueprint",
        "title_words": [("THE", 0), ("1:3", 1), ("RISK-REWARD", 0), ("FORMULA", 1)],
        "takeaway": "At 1:3, winning just 4 of 10 trades still nets +6R.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "Did you know you don't need to win most of your trades to make money?",
            "First, decide your stop loss. If you can't place a logical stop, don't take the trade.",
            "Aim for at least one to two. If your stop is forty points away, your target should be more than eighty.",
            "At one to three, winning just four trades out of ten still leaves you six R in profit.",
            "Protect your ratio, not your win rate. Follow for daily trading lessons.",
        ],
        "viz": [None,
                {"type": "rr", "risk": 40, "reward": 0, "note": "STOP FIRST, ENTRY LATER"},
                {"type": "rr", "risk": 40, "reward": 80, "ratio": "1 : 2", "note": "AT LEAST 1 : 2"},
                {"type": "bars", "seq": [0, 1, 0, 0, 1, 0, 1, 0, 1, 0], "win_r": 3, "loss_r": 1},
                None],
        "caption": ("You don't need to win most trades to make money 👇\n\n"
                    "1️⃣ Decide the stop-loss first, then the entry.\n2️⃣ Aim for at least 1:2 risk-reward.\n"
                    "3️⃣ At 1:3, 4 wins out of 10 trades still nets +6R.\n\n"
                    "📌 Save this and check it before your next trade.\n💬 What's your #1 trading rule? Comment below!"),
    },
    "POSITION SIZING 101": {
        "kind": "generic", "plabel": "POSITION SIZE · EXAMPLE",
        "title": "POSITION SIZING 101", "subtitle": "Survive First, Profit Later",
        "title_words": [("POSITION", 0), ("SIZING", 0), ("101", 1)],
        "takeaway": "Most accounts are blown by oversized positions, not bad setups.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "One formula decides whether you survive your first year of trading.",
            "Risk only one percent per trade. On two lakh rupees of capital, that is two thousand rupees at most.",
            "Quantity comes from the stop. A wider stop means fewer shares, with the same risk.",
            "If your loss for the day reaches two to three percent, stop trading. The market will be there tomorrow.",
            "The right position keeps you in the game, not the big one. Follow for daily lessons.",
        ],
        "viz": [None,
                {"type": "formula", "lines": ["Capital  ₹2,00,000", "× Risk  1%", "= ₹2,000 max loss"]},
                {"type": "formula", "lines": ["Entry ₹500 · Stop ₹490", "Risk = ₹10 per share", "₹2,000 ÷ ₹10 = 200 shares"]},
                {"type": "meter", "value": 3, "limit": 3, "stamp": "DONE FOR TODAY!"},
                None],
        "caption": ("One formula that can save your account 👇\n\n"
                    "1️⃣ Risk only 1% per trade (₹2,000 on ₹2 lakh).\n"
                    "2️⃣ Quantity = risk ₹ ÷ (entry − stop).\n3️⃣ Down 2-3% for the day? Stop trading.\n\n"
                    "📌 Save it and calculate before your next trade.\n💬 How much do you risk per trade? Tell us!"),
    },
    "SUPPORT IS A ZONE, NOT A LINE": {
        "kind": "zone", "plabel": "PRICE ACTION · ILLUSTRATION",
        "title": "SUPPORT IS A ZONE, NOT A LINE", "subtitle": "Stop Getting Stopped Out",
        "title_words": [("SUPPORT", 0), ("IS A", 0), ("ZONE,", 1), ("NOT A", 0), ("LINE", 1)],
        "takeaway": "Trade the reaction at the zone, not the prediction before it.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "Why does your stop loss keep getting hit, right before the market moves?",
            "Price falls, and buyers keep stepping in around the same area.",
            "That area is support. But it is a zone, not a thin line. Count the touches. One. Two. Three.",
            "Now wait for a confirmation candle. Enter after it, keep your stop just below the zone, and aim for the next level.",
            "Trade the reaction at the zone, not the prediction before it. Follow for daily trading lessons.",
        ],
        "viz": [None, None, None, None, None],
        "caption": ("Does your stop loss get hit right before the market turns? 👇\n\n"
                    "1️⃣ Support is a zone, not a thin line.\n2️⃣ Count the touches and wait for a confirmation candle.\n"
                    "3️⃣ Stop just below the zone, target the next level.\n\n"
                    "📌 Save this.\n💬 Where does your stop get hit the most? Comment below!"),
    },
    "STOP REVENGE TRADING": {
        "kind": "generic", "plabel": "TRADING PSYCHOLOGY",
        "title": "STOP REVENGE TRADING", "subtitle": "Trading Psychology",
        "title_words": [("STOP", 1), ("REVENGE", 1), ("TRADING", 0)],
        "takeaway": "The market won't give your loss back. Give your process back.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "The fastest way to blow up your account is not hiding in any chart pattern.",
            "After two losses in a row, close the terminal. Go for a thirty minute walk.",
            "Write down every trade: entry, stop, target, and your mood. Your mistake patterns show up fast.",
            "Judge a trade by process, not profit. Did you follow the plan, place the stop, and keep the size right?",
            "The market will not give your loss back. Follow for daily trading lessons.",
        ],
        "viz": [None,
                {"type": "losses", "minutes": 30},
                {"type": "journal", "rows": [["ENTRY", "₹500"], ["STOP", "₹490"], ["TARGET", "₹530"], ["MOOD", "CALM / ANGRY?"]]},
                {"type": "checklist", "items": ["Followed the plan", "Placed the stop", "Right size"]},
                None],
        "caption": ("The fastest way to blow up an account 👇 Revenge trading!\n\n"
                    "1️⃣ Take a 30 minute break after 2 losses in a row.\n2️⃣ Journal every trade: entry, stop, target, mood.\n"
                    "3️⃣ Judge trades by process, not profit.\n\n📌 Save this.\n💬 When was your last revenge trade?"),
    },
    "BREAKOUT OR TRAP?": {
        "kind": "generic", "plabel": "BREAKOUT · EXAMPLE",
        "title": "BREAKOUT OR TRAP?", "subtitle": "Volume Tells The Truth",
        "title_words": [("BREAKOUT", 0), ("OR", 0), ("TRAP?", 1)],
        "takeaway": "A breakout without volume is just a rumor.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "How do you tell a real breakout from a bull trap?",
            "Check the volume. A real breakout comes with volume well above average.",
            "Wait for the retest. A strong breakout often comes back to the broken level and holds.",
            "A candle that pushes above resistance but closes back below is not a signal. It is a warning.",
            "A breakout without volume is just a rumor. Follow for daily trading lessons.",
        ],
        "viz": [None, {"type": "brk", "mode": "vol"}, {"type": "brk", "mode": "retest"}, {"type": "brk", "mode": "trap"}, None],
        "caption": ("Real breakout or bull trap? 👇\n\n1️⃣ Volume should be above average.\n"
                    "2️⃣ The level should hold on the retest.\n3️⃣ A candle that closes back below resistance is a warning.\n\n"
                    "📌 Save this.\n💬 Which trap hurt you the most?"),
    },
    "STOP LOSS HUNT: REAL LIFE VS CHART": {
        "kind": "generic", "plabel": "REAL LIFE → CHART",
        "title": "STOP LOSS HUNT", "subtitle": "Real Life vs Real Chart",
        "title_words": [("STOP", 1), ("LOSS", 1), ("HUNT", 0)],
        "takeaway": "Wait for the SL sweep + green reclaim candle before entering.",
        "cta": _CTA, "foot": _FOOT,
        "scenes": [
            "Ever noticed how a hidden speed breaker on a dark highway catches speeding cars?",
            "In the market, big players hunt the exact spot where everyone hides their stop loss.",
            "Now look at the real chart. Price dips below support to trigger stops, then reverses hard.",
            "Do not enter early. Wait for the sweep candle to close back above support with volume.",
            "Trade the trap, not the crowd. Follow for daily trading lessons.",
        ],
        "viz": [
            {"type": "illo", "items": [["highway_night", "HIDDEN TRAP", "Speeding cars hit it"]]},
            {"type": "illo", "items": [["crowd_trap", "CROWD STOP LOSS", "Everyone exits together"]]},
            {"type": "cx", "title": "REAL CHART · SL SWEEP & REVERSAL", "vol": True,
             "lines": [[102, "RETAIL SL ZONE", "r"], [105, "SUPPORT", "b"]],
             "candles": [[107,108,106,106.5,40],[106.5,107,105.2,105.6,38],[105.6,106.2,104.8,105.1,42],[105.1,105.6,100.4,104.8,125],[104.8,108.5,104.6,108.2,110],[108.2,111.5,107.9,111.2,118]],
             "items": [["1. Wick sweeps SL zone", "r", 3], ["2. Green reclaim + volume", "g", 4]]},
            {"type": "brk", "mode": "retest"},
            None,
        ],
        "caption": ("Why does the market hit your Stop Loss and immediately reverse? 👇\n\n"
                    "1️⃣ Big players look for clusters of retail stop losses.\n"
                    "2️⃣ A sharp wick sweeps the SL zone to collect liquidity.\n"
                    "3️⃣ Wait for the green reclaim candle with volume before entering.\n\n"
                    "📌 Save this.\n💬 Has an SL sweep ever kicked you out right before a big move?"),
    },
}

# company explainer scripts (8 PM, Mon-Fri)
try:
    from company_scripts import SCRIPTS_CO, TAGS_CO
    SCRIPTS_EN.update(SCRIPTS_CO)
except Exception as _e:
    TAGS_CO = TAGS_EN
