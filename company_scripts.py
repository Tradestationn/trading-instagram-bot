"""Company explainer reels (8 PM). Story-style voiceover, no number screens.
Rules: general, well-known business facts only. No ratings, targets, predictions or buy/sell views.
Every script is fact-checked against the company's filings before it is added."""
_CTA = "WHICH COMPANY NEXT? COMMENT BELOW"
_FOOT = "Educational content only · Not investment advice"
TAGS_CO = ("#StockMarketIndia #Nifty50 #CompanyExplained #HowItWorks #IndianCompanies #LearnInvesting "
           "#BusinessExplained #ShareMarket")

def _co(name, sub, words, take, scenes, viz, cap):
    return {"kind": "generic", "plabel": "COMPANY EXPLAINED", "title": name, "subtitle": sub, "title_words": words,
            "takeaway": take, "cta": _CTA, "foot": _FOOT, "scenes": scenes, "viz": viz, "caption": cap, "company": True}

SCRIPTS_CO = {
 "RELIANCE EXPLAINED": _co("RELIANCE EXPLAINED", "Nifty 50 · Company 1", [("RELIANCE", 1), ("EXPLAINED", 0)],
  "Three engines: energy, digital and retail.",
  ["You use Reliance every day, even if you don't realise it.",
   "It began in textiles and polyester, built by Dhirubhai Ambani.",
   "Then it grew into oil refining, at a huge complex in Jamnagar.",
   "In twenty sixteen, Jio arrived and made mobile data cheap for millions of people.",
   "Then came retail, with stores across India selling everyday things.",
   "So Reliance has three big engines: energy, digital, and retail. When one slows down, another can carry the load.",
   "Which company should we explain next? Comment below."],
  [None, {"type": "timeline", "items": [["1966", "Started in textiles"], ["Polyester", "Grew into fibres"]]},
   {"type": "cards", "items": [["⛽", "Energy", "Refining and chemicals"]]},
   {"type": "cards", "items": [["📱", "Digital", "Jio mobile and broadband"]]},
   {"type": "cards", "items": [["🛒", "Retail", "Stores across India"]]},
   {"type": "cards", "items": [["⛽", "Energy", "Oil and chemicals"], ["📱", "Digital", "Jio"], ["🛒", "Retail", "Everyday shopping"]]},
   None],
  "You use Reliance every day, even if you don't realise it 👇\n\n⛽ Energy: oil refining and chemicals\n📱 Digital: Jio\n🛒 Retail: stores across India\n\n3 engines, 1 company. One can carry the load when another slows.\n\n📌 Save this.\n💬 Which company should we explain next?"),
 "INFOSYS EXPLAINED": _co("INFOSYS EXPLAINED", "Nifty 50 · Company 2", [("INFOSYS", 1), ("EXPLAINED", 0)],
  "It sells software services, mostly to clients abroad.",
  ["How does a company make money without making anything you can hold?",
   "Infosys sells services. Its engineers build and run software for banks, retailers and other big companies.",
   "It was started in nineteen eighty one in Pune by seven founders, including N. R. Narayana Murthy.",
   "Most of its clients are overseas, so it earns in foreign currency, mainly dollars.",
   "That is why a weaker rupee can help its earnings, and a slowdown in client spending can hurt.",
   "In short, Infosys sells talent and time. Its business depends on how much companies spend on technology.",
   "Which company should we explain next? Comment below."],
  [None, {"type": "cards", "items": [["💻", "Builds software", "For banks and retailers"]]},
   {"type": "timeline", "items": [["1981", "Founded in Pune"], ["7", "Founders"]]},
   {"type": "cards", "items": [["🌍", "Clients abroad", "Paid mainly in dollars"]]},
   {"type": "cards", "items": [["📉", "Rupee weaker", "Can help earnings"], ["🏦", "Clients cut spending", "Can hurt"]]},
   {"type": "cards", "items": [["⏱", "Sells talent and time"], ["🔗", "Tied to tech spending"]]},
   None],
  "How does a company earn without making anything you can hold? 👇\n\n💻 Infosys sells software services\n🌍 Most clients are overseas, paid in foreign currency\n📉 Weaker rupee can help, client spending cuts can hurt\n\n📌 Save this.\n💬 Which company should we explain next?"),
 "HDFC BANK EXPLAINED": _co("HDFC BANK EXPLAINED", "Nifty 50 · Company 3", [("HDFC BANK", 1), ("EXPLAINED", 0)],
  "A bank earns the gap between what it lends at and what it pays.",
  ["Here is how a bank really makes money, in one minute.",
   "You keep your savings in a bank. The bank pays you a small interest on that money.",
   "Then it lends the same money to other people, as home loans, car loans and business loans, at a higher interest.",
   "The difference between the two is the bank's earning. That gap is the heart of banking.",
   "HDFC Bank is one of India's largest private banks, and in twenty twenty three it merged with its parent HDFC Limited.",
   "So when you hear about interest rates or bad loans, that is exactly what moves a bank's business.",
   "Which company should we explain next? Comment below."],
  [None, {"type": "cards", "items": [["💰", "You deposit", "Bank pays small interest"]]},
   {"type": "cards", "items": [["🏠", "Home loans"], ["🚗", "Car loans"], ["🏭", "Business loans"]]},
   {"type": "cards", "items": [["⚖️", "Lending rate − deposit rate", "= the bank's earning"]]},
   {"type": "timeline", "items": [["Private bank", "One of India's largest"], ["2023", "Merged with HDFC Ltd"]]},
   {"type": "cards", "items": [["📊", "Interest rates"], ["⚠️", "Bad loans"]]},
   None],
  "How does a bank really make money? 👇\n\n💰 Takes deposits, pays low interest\n🏠 Lends at a higher interest\n⚖️ The gap is its earning\n\n📌 Save this.\n💬 Which company should we explain next?"),
}
ORDER = list(SCRIPTS_CO)
def pick(today):
    """Mon-Fri company explainer, Sat/Sun keep the trading lesson. Returns title or None."""
    if today.weekday() >= 5: return None
    return ORDER[(today.toordinal() // 1) % len(ORDER)]
