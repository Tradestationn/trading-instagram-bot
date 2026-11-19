"""
Market data for the Instagram cards.

fetch_live_market_data()          -> real data (yfinance + NSE), raises DataUnavailable if the
                                     core numbers can't be fetched or are stale.  The bot never
                                     posts made-up numbers.
fetch_live_market_data(demo=True) -> clearly-fake sample numbers, ONLY for local previews/tests.

Things no free source provides reliably (Gift Nifty, sometimes FII/DII) can be supplied by hand in
`manual_inputs.json` (see manual_inputs.example.json).  Anything still missing is shown as "—".
"""

import json
import os

import requests

from market_calendar import get_ist_now

DASH = "—"


class DataUnavailable(RuntimeError):
    """Raised when core market data can't be fetched (or is stale) in live mode."""


# --------------------------------------------------------------------------- formatting helpers
def get_ist_date():
    now = get_ist_now()
    return {
        "date_str": now.strftime("%d %B %Y").upper(),
        "day_str": now.strftime("%A").upper(),
        "short_date": now.strftime("%d %b %Y"),
        "day": now.strftime("%d"),
        "month_year": now.strftime("%b %Y").upper(),
        "weekday": now.strftime("%A").upper(),
    }


def fmt_signed(x, nd=2):
    return f"{'+' if x >= 0 else '-'}{abs(x):,.{nd}f}"


def fmt_pct(x):
    return f"{'+' if x >= 0 else '-'}{abs(x):.2f}%"


def calculate_pivot_points(high, low, close):
    """Standard classical pivot points from the previous session's H/L/C."""
    pp = (high + low + close) / 3
    return {
        "pp": round(pp),
        "r1": round(2 * pp - low),
        "r2": round(pp + (high - low)),
        "r3": round(high + 2 * (pp - low)),
        "s1": round(2 * pp - high),
        "s2": round(pp - (high - low)),
        "s3": round(low - 2 * (high - pp)),
    }


def _levels(p, keys):
    return {k: f"{p[k]:,}" for k in keys}


# --------------------------------------------------------------------------- yfinance helpers
NIFTY50_SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "BHARTIARTL", "SBIN", "ITC", "LT",
    "HINDUNILVR", "KOTAKBANK", "AXISBANK", "BAJFINANCE", "M&M", "MARUTI", "SUNPHARMA", "HCLTECH",
    "NTPC", "ULTRACEMCO", "TITAN", "ONGC", "POWERGRID", "ADANIPORTS", "ADANIENT", "WIPRO",
    "COALINDIA", "BAJAJFINSV", "JSWSTEEL", "TATASTEEL", "NESTLEIND", "ASIANPAINT", "TECHM",
    "GRASIM", "HINDALCO", "CIPLA", "DRREDDY", "EICHERMOT", "TRENT", "SHRIRAMFIN", "APOLLOHOSP",
    "HDFCLIFE", "SBILIFE", "TATACONSUMER", "INDUSINDBK", "BAJAJ-AUTO", "JIOFIN", "ETERNAL",
    "INDIGO", "MAXHEALTH", "TATAMOTORS",
]  # Delisted/renamed tickers are simply skipped.  Review this list now and then.

SECTOR_INDICES = {
    "Nifty IT": "^CNXIT",
    "Nifty Auto": "^CNXAUTO",
    "Nifty Pharma": "^CNXPHARMA",
    "Nifty Metal": "^CNXMETAL",
    "Nifty FMCG": "^CNXFMCG",
    "Nifty PSU Bank": "^CNXPSUBANK",
    "Nifty Realty": "^CNXREALTY",
    "Nifty Energy": "^CNXENERGY",
    "Nifty Media": "^CNXMEDIA",
    "Nifty Infra": "^CNXINFRA",
}


# (flag, label, yahoo symbol, is_price)  - shown on the morning card
GLOBAL_CUES = [
    ("🇺🇸", "US Markets:", "^GSPC", False),
    ("🇯🇵", "Japan Nikkei:", "^N225", False),
    ("🇰🇷", "S. Korea Kospi:", "^KS11", False),
    ("🛢️", "Crude (Brent):", "BZ=F", True),
]


def _global_cues(yf):
    """[{'flag','name','val','cls'}] - skips anything that can't be fetched."""
    out = []
    for flag, name, sym, is_price in GLOBAL_CUES:
        q = _quote(yf, sym)
        if not q:
            continue
        val = f"${q['close']:.1f} ({fmt_pct(q['pct'])})" if is_price else fmt_pct(q["pct"])
        out.append({"flag": flag, "name": name, "val": val, "cls": "up" if q["pct"] >= 0 else "dn"})
    return out


def _quote(yf, symbol):
    """Last session's numbers for one symbol, or None."""
    try:
        hist = yf.Ticker(symbol).history(period="7d")
        hist = hist.dropna(subset=["Close"])
        if len(hist) < 2:
            return None
        last, prev = hist.iloc[-1], hist.iloc[-2]
        close, pclose = float(last["Close"]), float(prev["Close"])
        chg = close - pclose
        return {
            "close": close, "change": chg, "pct": chg / pclose * 100,
            "high": float(last["High"]), "low": float(last["Low"]),
            "date": hist.index[-1].date(),
        }
    except Exception as e:  # network error, unknown symbol, ...
        print(f"  quote failed for {symbol}: {e}")
        return None


def _fmt_quote(q, nd=2):
    return {
        "price": f"{q['close']:,.{nd}f}",
        "change": fmt_signed(q["change"], nd),
        "pct": fmt_pct(q["pct"]),
        "is_green": q["change"] >= 0,
    }


def _stock_movers(yf):
    """Top 3 gainers / losers among large caps, as [{'name','pct'}]."""
    try:
        tickers = [f"{s}.NS" for s in NIFTY50_SYMBOLS]
        df = yf.download(tickers, period="7d", group_by="ticker", progress=False,
                         threads=True, auto_adjust=False)
        rows = []
        for s in NIFTY50_SYMBOLS:
            try:
                close = df[f"{s}.NS"]["Close"].dropna()
                if len(close) >= 2:
                    rows.append((s, float((close.iloc[-1] / close.iloc[-2] - 1) * 100)))
            except Exception:
                continue
        if len(rows) < 10:
            return None, None
        rows.sort(key=lambda r: r[1], reverse=True)
        pack = lambda lst: [{"name": n, "pct": fmt_pct(p)} for n, p in lst]
        return pack(rows[:3]), pack(rows[::-1][:3])
    except Exception as e:
        print(f"  movers failed: {e}")
        return None, None


def _sector_moves(yf):
    rows = []
    for name, sym in SECTOR_INDICES.items():
        q = _quote(yf, sym)
        if q:
            rows.append((name, q["pct"]))
    if len(rows) < 6:
        return None, None
    rows.sort(key=lambda r: r[1], reverse=True)
    pack = lambda lst: [{"name": n, "pct": fmt_pct(p)} for n, p in lst]
    return pack(rows[:3]), pack(rows[::-1][:3])


# --------------------------------------------------------------------------- NSE FII/DII
def _fetch_fii_dii():
    """Best-effort from NSE's public JSON. NSE often blocks cloud IPs; returns None on failure."""
    try:
        h = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                           "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
             "Accept": "application/json, text/plain, */*", "Referer": "https://www.nseindia.com/"}
        s = requests.Session()
        s.get("https://www.nseindia.com", headers=h, timeout=10)
        r = s.get("https://www.nseindia.com/api/fiidiiTradeReact", headers=h, timeout=10)
        rows = r.json()
        out = {}
        for row in rows:
            cat = str(row.get("category", "")).upper()
            net = float(str(row.get("netValue", "0")).replace(",", ""))
            if cat.startswith("FII"):
                out["fii"] = net
            elif cat.startswith("DII"):
                out["dii"] = net
        return out if "fii" in out and "dii" in out else None
    except Exception as e:
        print(f"  NSE FII/DII fetch failed: {e}")
        return None


def _cr(x):
    return f"{'+' if x >= 0 else '-'}{abs(x):,.0f} Cr"


def _load_manual():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manual_inputs.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"  manual_inputs.json unreadable: {e}")
    return {}


# --------------------------------------------------------------------------- demo data
def _demo_data():
    return {
        "is_live": False, "missing": [], "date": get_ist_date(),
        "nifty": {"price": "25,044.65", "change": "+58.25", "pct": "+0.23%", "is_green": True},
        "sensex": {"price": "81,106.65", "change": "+107.25", "pct": "+0.13%", "is_green": True},
        "banknifty": {"price": "51,741.25", "change": "+490.60", "pct": "+0.96%", "is_green": True},
        "vix": {"price": "14.42", "change": "-0.45", "pct": "-3.02%", "is_green": True},
        "gift_nifty": {"price": "25,120.50", "change": "+75", "bias": "Gap-up opening likely"},
        "fii_dii": {"fii": "+2,412 Cr", "dii": "+1,873 Cr", "net": "+4,285 Cr"},
        "nifty_levels": {"s1": "24,950", "s2": "24,850", "s3": "24,800",
                         "r1": "25,150", "r2": "25,250", "r3": "25,350"},
        "banknifty_levels": {"s1": "51,400", "s2": "51,000", "r1": "52,200", "r2": "52,600"},
        "top_performers": [{"name": "Nifty PSU Bank", "pct": "+2.85%"}, {"name": "Nifty Pharma", "pct": "+1.65%"},
                           {"name": "Nifty Realty", "pct": "+1.12%"}],
        "weak_sectors": [{"name": "Nifty IT", "pct": "-1.15%"}, {"name": "Nifty Metal", "pct": "-0.54%"},
                         {"name": "Nifty FMCG", "pct": "-0.22%"}],
        "top_gainers": [{"name": "SBIN", "pct": "+2.94%"}, {"name": "SUNPHARMA", "pct": "+2.15%"},
                        {"name": "TRENT", "pct": "+1.85%"}],
        "top_losers": [{"name": "INFY", "pct": "-1.82%"}, {"name": "TATASTEEL", "pct": "-1.45%"},
                       {"name": "TCS", "pct": "-0.95%"}],
        "trading_plan": {"bullish": "Above 25,150 → targets 25,250 / 25,350",
                         "bearish": "Below 24,950 → targets 24,850 / 24,800"},
        "market_takeaway": "DEMO DATA — not real market numbers.",
        "global_cues": [
            {"flag": "🇺🇸", "name": "US Markets:", "val": "+0.42%", "cls": "up"},
            {"flag": "🇯🇵", "name": "Japan Nikkei:", "val": "-0.65%", "cls": "dn"},
            {"flag": "🇰🇷", "name": "S. Korea Kospi:", "val": "+0.18%", "cls": "up"},
            {"flag": "🛢️", "name": "Crude (Brent):", "val": "$91.2 (+1.1%)", "cls": "up"},
        ],
    }


# --------------------------------------------------------------------------- main entry point
def fetch_live_market_data(demo=False, slot=None):
    """
    slot: "morning" | "closing" | None.  For "closing" the latest candle must be today's
    (otherwise the data is stale, e.g. an undetected holiday) and we refuse to continue.
    """
    if demo:
        return _demo_data()

    try:
        import yfinance as yf
    except ImportError as e:
        raise DataUnavailable("yfinance is not installed (pip install -r requirements.txt)") from e

    print("Fetching live market data...")
    nifty = _quote(yf, "^NSEI")
    bank = _quote(yf, "^NSEBANK")
    sensex = _quote(yf, "^BSESN")
    vix = _quote(yf, "^INDIAVIX")
    missing = [n for n, q in (("Nifty", nifty), ("Bank Nifty", bank), ("Sensex", sensex), ("India VIX", vix))
               if q is None]
    if missing:
        raise DataUnavailable(f"Could not fetch: {', '.join(missing)}")

    today = get_ist_now().date()
    if slot == "closing" and nifty["date"] != today:
        raise DataUnavailable(f"Latest Nifty candle is {nifty['date']}, not today ({today}) — stale data")
    if (today - nifty["date"]).days > 5:
        raise DataUnavailable(f"Latest Nifty candle is {nifty['date']} — data feed looks stale")

    n_piv = calculate_pivot_points(nifty["high"], nifty["low"], nifty["close"])
    b_piv = calculate_pivot_points(bank["high"], bank["low"], bank["close"])

    data = {
        "is_live": True, "missing": [], "date": get_ist_date(),
        "as_of": nifty["date"].strftime("%d %b %Y"),
        "nifty": _fmt_quote(nifty), "sensex": _fmt_quote(sensex),
        "banknifty": _fmt_quote(bank), "vix": _fmt_quote(vix),
        "nifty_levels": _levels(n_piv, ["s1", "s2", "s3", "r1", "r2", "r3"]),
        "banknifty_levels": _levels(b_piv, ["s1", "s2", "r1", "r2"]),
        "trading_plan": {
            "bullish": f"Above {n_piv['r1']:,} → targets {n_piv['r2']:,} / {n_piv['r3']:,}",
            "bearish": f"Below {n_piv['s1']:,} → targets {n_piv['s2']:,} / {n_piv['s3']:,}",
        },
    }
    data["vix"]["is_green"] = vix["change"] < 0  # falling VIX = calmer market

    # Sectors and stock movers (optional: show dashes if unavailable)
    tp, ws = _sector_moves(yf)
    tg, tl = _stock_movers(yf)
    dash_rows = [{"name": DASH, "pct": DASH}] * 3
    for key, val, label in (("top_performers", tp, "sectors"), ("weak_sectors", ws, "sectors"),
                            ("top_gainers", tg, "movers"), ("top_losers", tl, "movers")):
        data[key] = val or dash_rows
        if not val and label not in data["missing"]:
            data["missing"].append(label)

    # Global cues (morning card). Optional: an empty list shows "unavailable" on the card.
    data["global_cues"] = _global_cues(yf)
    if not data["global_cues"]:
        data["missing"].append("global_cues")

    # Manual overrides + FII/DII + Gift Nifty
    manual = _load_manual()
    fd = _fetch_fii_dii()
    if "fii" in manual and "dii" in manual:
        fd = {"fii": float(manual["fii"]), "dii": float(manual["dii"])}
    if fd:
        data["fii_dii"] = {"fii": _cr(fd["fii"]), "dii": _cr(fd["dii"]),
                           "net": _cr(fd["fii"] + fd["dii"])}
    else:
        data["fii_dii"] = {"fii": DASH, "dii": DASH, "net": "not available"}
        data["missing"].append("fii_dii")

    gp = manual.get("gift_nifty_price")
    if gp is not None:
        gp = float(gp)
        gc = float(manual["gift_nifty_change"]) if "gift_nifty_change" in manual else gp - nifty["close"]
        bias = ("Gap-up opening likely" if gc >= 30 else
                "Gap-down opening likely" if gc <= -30 else "Flat opening expected")
        data["gift_nifty"] = {"price": f"{gp:,.2f}", "change": fmt_signed(gc, 0), "bias": bias}
    else:
        # No free source publishes Gift Nifty, so show the US S&P 500 futures instead - a real, automatic pre-market signal
        fut = _quote(yf, "ES=F")
        if fut:
            p = fut["pct"]
            bias = ("Positive global start likely" if p >= 0.3 else
                    "Weak global start likely" if p <= -0.3 else "Flat global cues")
            data["gift_nifty"] = {"title": "US Futures (S&P 500) – Early Indication", "price": f"{fut['close']:,.2f}",
                                  "change": fmt_pct(p), "unit": "", "bias": bias}
        else:
            data["gift_nifty"] = {"price": DASH, "change": DASH, "bias": "Check Gift Nifty before the bell"}
            data["missing"].append("gift_nifty")

    # Plain-English takeaway built from the numbers
    direction = "higher" if nifty["change"] >= 0 else "lower"
    takeaway = f"Nifty ended {direction} at {data['nifty']['price']} ({data['nifty']['pct']})."
    if tp and ws:
        takeaway += f" {tp[0]['name']} led; {ws[0]['name']} lagged."
    data["market_takeaway"] = takeaway

    if data["missing"]:
        print(f"Note: unavailable (shown as dashes): {', '.join(data['missing'])}")
    return data


if __name__ == "__main__":
    d = fetch_live_market_data(demo=os.environ.get("DEMO") == "1")
    print(json.dumps(d, indent=2, ensure_ascii=False, default=str))
