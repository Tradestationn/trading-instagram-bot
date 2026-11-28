"""Final tidy-up for every Instagram caption (all 4 slots): short body, one question to answer, max 8 hashtags, disclaimer kept.
Never invents numbers. Any problem -> caption is left unchanged."""
import re
MAX_TAGS = 8
BRAND_TAG = "#tradestationn"
CTA = {
    "morning": "Save this 📌 and check it again at 4 PM. Which level are you watching today? 👇",
    "quiz": "Comment your answer (A, B, C or D) before the reveal 👇",
    "closing": "Did this morning's levels hold for you? Tell us below 👇",
    "reel": "Save this lesson 📌 What should we explain next? 👇",
}
CORE = ["#Nifty50", "#BankNifty", "#StockMarketIndia", "#PriceAction", "#TradingTips", "#LearnTrading"]


def polish(slot, caption):
    try:
        lines = caption.strip().splitlines()
        tags, disc, body = [], [], []
        for ln in lines:
            s = ln.strip()
            if re.fullmatch(r"(#\w+\s*)+", s):
                tags += s.split()
            elif s.startswith("*") and s.endswith("*") and len(s) > 20:
                disc.append(s)
            else:
                body.append(ln.rstrip())
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(body)).strip()
        if "?" not in text.split("\n")[-1] and "👇" not in text:
            text += "\n\n" + CTA.get(slot, "Follow @tradestationn for daily market levels 👇")
        seen, out = set(), []
        for t in [BRAND_TAG] + tags + CORE:
            if t.lower() not in seen:
                seen.add(t.lower()); out.append(t)
        # keep brand tag + the first tags already chosen for this post
        out = out[:MAX_TAGS]
        res = text + "\n\n" + " ".join(out) + ("\n\n" + "\n".join(disc) if disc else "")
        return res[:2150]
    except Exception as e:
        print(f"Caption polish skipped ({type(e).__name__}: {e})")
        return caption
