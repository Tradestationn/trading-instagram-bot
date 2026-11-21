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
        hist = yf.Ticker(symbol).history(period="1mo")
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
            "series": [float(x) for x in hist["Close"].tail(20)],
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
            return None, None, None
        adv = sum(1 for _, x in rows if x > 0)
        dec = sum(1 for _, x in rows if x < 0)
        # breadth only if (almost) all 50 stocks returned data, otherwise it would be misleading
        breadth = {"adv": adv, "dec": dec, "unch": len(rows) - adv - dec, "total": len(rows)} if len(rows) >= 45 else None
        rows.sort(key=lambda r: r[1], reverse=True)
        pack = lambda lst: [{"name": n, "pct": fmt_pct(p)} for n, p in lst]
        return pack(rows[:3]), pack(rows[::-1][:3]), breadth
    except Exception as e:
        print(f"  movers failed: {e}")
        return None, None, None


def _sector_moves(yf):
    rows = []
    for name, sym in SECTOR_INDICES.items():
        q = _quote(yf, sym)
        if q:
            rows.append((name, q["pct"]))
    if len(rows) < 6:
        return None, None, None
    rows.sort(key=lambda r: r[1], reverse=True)
    pack = lambda lst: [{"name": n, "pct": fmt_pct(p)} for n, p in lst]
    allrows = [{"name": n, "pct": fmt_pct(p), "val": round(p, 3)} for n, p in rows]
    return pack(rows[:3]), pack(rows[::-1][:3]), allrows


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


def _weekly_extras(yf, nifty, bank, sensex):
    """Last-5-session changes for the indices, all sector indices and the Nifty-50 stocks (closed-day reels)."""
    def wk(series):
        return (series[-1] / series[-6] - 1) * 100 if series and len(series) >= 6 else None
    idx = {"nifty": wk(nifty["series"]), "banknifty": wk(bank["series"]), "sensex": wk(sensex["series"])}
    sec = []
    for name, sym in SECTOR_INDICES.items():
        q = _quote(yf, sym)
        p = wk(q["series"]) if q else None
        if p is not None:
            sec.append({"name": name, "pct": fmt_pct(p), "val": round(p, 3)})
    sec.sort(key=lambda r: r["val"], reverse=True)
    gainers, losers = [], []
    try:
        df = yf.download([f"{s}.NS" for s in NIFTY50_SYMBOLS], period="1mo", group_by="ticker", progress=False, threads=True)
        rows = []
        for s in NIFTY50_SYMBOLS:
            try:
                c = df[f"{s}.NS"]["Close"].dropna()
                p = wk([float(x) for x in c])
                if p is not None:
                    rows.append((s, p))
            except Exception:
                continue
        if len(rows) >= 30:
            rows.sort(key=lambda r: r[1], reverse=True)
            gainers = [{"name": n, "pct": fmt_pct(p)} for n, p in rows[:3]]
            losers = [{"name": n, "pct": fmt_pct(p)} for n, p in rows[::-1][:3]]
    except Exception as e:
        print(f"  weekly movers failed: {e}")
    return {"index": idx, "sectors": sec if len(sec) >= 6 else [], "gainers": gainers, "losers": losers}


def _nifty_52w(yf, close):
    """Nifty 52-week high/low from one year of daily candles."""
    try:
        h = yf.Ticker("^NSEI").history(period="1y").dropna(subset=["High", "Low"])
        if len(h) < 150:
            return None
        hi, lo = float(h["High"].max()), float(h["Low"].min())
        return {"high": hi, "low": lo, "close": close}
    except Exception as e:
        print(f"  52-week range failed: {e}")
        return None


COMMODITIES = [("🥇", "GOLD", "GC=F", "$/oz"), ("🥈", "SILVER", "SI=F", "$/oz"),
               ("🛢️", "CRUDE OIL", "BZ=F", "$/bbl"), ("🔥", "NAT. GAS", "NG=F", "$/mmBtu")]


def _commodities(yf):
    """Gold, silver, Brent crude and natural gas (international futures, USD) - last session's close and change."""
    out = []
    for icon, name, sym, unit in COMMODITIES:
        q = _quote(yf, sym)
        if q:
            out.append({"icon": icon, "name": name, "price": f"{q['close']:,.2f}", "unit": unit, "pct": q["pct"]})
    return out if len(out) >= 2 else None


def _nse_52w_high():
    """Market-wide stocks that hit a new 52-week high today, from NSE's public JSON (best effort; NSE may block cloud IPs)."""
    try:
        h = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
             "Accept": "application/json, text/plain, */*", "Referer": "https://www.nseindia.com/"}
        s = requests.Session()
        s.get("https://www.nseindia.com", headers=h, timeout=10)
        r = s.get("https://www.nseindia.com/api/live-analysis-52Week?index=high", headers=h, timeout=12)
        rows = r.json().get("data", [])
        out = []
        for x in rows:
            if str(x.get("series", "EQ")).upper() not in ("EQ", "BE"):
                continue
            sym = x.get("symbol")
            pc = x.get("pChange")
            if not sym:
                continue
            try:
                pc = float(str(pc).replace(",", ""))
            except (TypeError, ValueError):
                pc = None
            out.append((sym, pc))
        if len(out) < 1:
            return None
        out.sort(key=lambda r: (r[1] is None, -(r[1] or 0)))
        return {"count": len(out), "rows": [{"name": n, "pct": fmt_pct(p) if p is not None else ""} for n, p in out[:4]], "scope": "All NSE stocks"}
    except Exception as e:
        print(f"  NSE 52-week-high list failed: {e}")
        return None


def _ath_stocks(yf):
    """Nifty-50 stocks that made a new all-time high today, plus those within 2% of it."""
    try:
        tickers = [f"{s}.NS" for s in NIFTY50_SYMBOLS]
        df = yf.download(tickers, period="max", group_by="ticker", progress=False, threads=True, auto_adjust=False)
        hit, near, ok, h52 = [], [], 0, []
        for s in NIFTY50_SYMBOLS:
            try:
                d = df[f"{s}.NS"].dropna(subset=["High", "Close"])
                if len(d) < 250:
                    continue
                ok += 1
                y = d.tail(252)
                if float(y["High"].iloc[-1]) >= float(y["High"].iloc[:-1].max()) * 0.9999:
                    pc = (float(d["Close"].iloc[-1]) / float(d["Close"].iloc[-2]) - 1) * 100
                    h52.append((s, pc))
                top = float(d["High"].max())
                close = float(d["Close"].iloc[-1])
                if float(d["High"].iloc[-1]) >= float(d["High"].iloc[:-1].max()) * 0.9999:
                    hit.append((s, 0.0))
                elif close >= top * 0.98:
                    near.append((s, (close / top - 1) * 100))
            except Exception:
                continue
        if ok < 40:
            return None
        near.sort(key=lambda r: r[1], reverse=True)
        h52.sort(key=lambda r: r[1], reverse=True)
        return {"h52": {"count": len(h52), "rows": [{"name": n, "pct": fmt_pct(p)} for n, p in h52[:4]], "scope": "Nifty-50 stocks only"},
                "hit": [{"name": n} for n, _ in hit], "near": [{"name": n, "pct": f"{p:.1f}%"} for n, p in near], "total": ok}
    except Exception as e:
        print(f"  all-time-high scan failed: {e}")
        return None


# --------------------------------------------------------------------------- "to watch" helpers
def _watch_sectors(sector_all):
    """2 strongest + 2 weakest sectors of the last session, with a factual reason (no guessing)."""
    if not sector_all or len(sector_all) < 4:
        return []
    short = lambda n: n.replace("Nifty ", "").upper()
    out = []
    for r in sector_all[:2]:
        out.append({"name": short(r["name"]), "tone": "up", "why": f"Strong yesterday {r['pct']}"})
    for r in sector_all[::-1][:2]:
        out.append({"name": short(r["name"]), "tone": "dn", "why": f"Weak yesterday {r['pct']}"})
    return out


def _watch_stocks(gainers, losers):
    """2 biggest Nifty-50 gainers + 2 biggest losers of the last session."""
    if not gainers or not losers:
        return []
    out = [{"name": r["name"], "why": f"Jumped {r['pct']} yesterday", "tag": "STRONG", "tone": "up"} for r in gainers[:2]]
    out += [{"name": r["name"], "why": f"Fell {r['pct']} yesterday", "tag": "WEAK", "tone": "dn"} for r in losers[:2]]
    return out


def _fetch_news(n=3):
    """Top business headlines from Google News RSS (free). Returns [] on any failure - the card then says so."""
    try:
        import re
        import xml.etree.ElementTree as ET
        url = "https://news.google.com/rss/search?q=Indian+stock+market+Sensex+Nifty+when:1d&hl=en-IN&gl=IN&ceid=IN:en"
        r = requests.get(url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(r.content)
        out, seen = [], set()
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            src = (it.findtext("source") or "").strip()
            if src and title.endswith(" - " + src):
                title = title[: -len(" - " + src)]
            title = re.sub(r"\s+", " ", title)
            key = title.lower()[:40]
            if len(title) < 20 or key in seen:
                continue
            seen.add(key)
            if len(title) > 90:
                title = title[:87].rsplit(" ", 1)[0] + "..."
            out.append({"title": title, "note": f"Source: {src}" if src else "", "tone": ""})
            if len(out) >= n:
                break
        return out
    except Exception as e:
        print(f"  news fetch failed: {e}")
        return []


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
        "sector_all": [{"name": "Nifty PSU Bank", "pct": "+2.85%", "val": 2.85}, {"name": "Nifty Pharma", "pct": "+1.65%", "val": 1.65},
                       {"name": "Nifty Realty", "pct": "+1.12%", "val": 1.12}, {"name": "Nifty Auto", "pct": "+0.62%", "val": 0.62},
                       {"name": "Nifty Energy", "pct": "+0.31%", "val": 0.31}, {"name": "Nifty Infra", "pct": "+0.12%", "val": 0.12},
                       {"name": "Nifty Media", "pct": "-0.08%", "val": -0.08}, {"name": "Nifty FMCG", "pct": "-0.22%", "val": -0.22},
                       {"name": "Nifty Metal", "pct": "-0.54%", "val": -0.54}, {"name": "Nifty IT", "pct": "-1.15%", "val": -1.15}],
        "breadth": {"adv": 32, "dec": 18, "unch": 0, "total": 50},
        "index_series": {"nifty": [24780, 24810, 24760, 24850, 24902, 24870, 24940, 24986, 25044],
                         "banknifty": [52100, 52250, 52000, 51800, 51900, 51600, 51500, 51250, 51741],
                         "sensex": [80500, 80620, 80480, 80700, 80810, 80760, 80900, 81000, 81106]},
        "day_range": {"high": 25082.0, "low": 24910.0, "close": 25044.65},
        "pivot": "25,012", "pivot_bias": "bull",
        "weekly": {"index": {"nifty": 1.42, "banknifty": -0.35, "sensex": 1.18},
                   "sectors": [{"name": "Nifty PSU Bank", "pct": "+4.10%", "val": 4.1}, {"name": "Nifty Pharma", "pct": "+2.65%", "val": 2.65},
                               {"name": "Nifty Realty", "pct": "+1.92%", "val": 1.92}, {"name": "Nifty Auto", "pct": "+1.02%", "val": 1.02},
                               {"name": "Nifty Energy", "pct": "+0.51%", "val": 0.51}, {"name": "Nifty Infra", "pct": "+0.22%", "val": 0.22},
                               {"name": "Nifty Media", "pct": "-0.38%", "val": -0.38}, {"name": "Nifty FMCG", "pct": "-0.82%", "val": -0.82},
                               {"name": "Nifty Metal", "pct": "-1.54%", "val": -1.54}, {"name": "Nifty IT", "pct": "-2.35%", "val": -2.35}],
                   "gainers": [{"name": "SBIN", "pct": "+6.40%"}, {"name": "SUNPHARMA", "pct": "+4.85%"}, {"name": "TRENT", "pct": "+3.90%"}],
                   "losers": [{"name": "INFY", "pct": "-4.20%"}, {"name": "TATASTEEL", "pct": "-3.45%"}, {"name": "TCS", "pct": "-2.95%"}]},
        "commodities": [{"icon": "🥇", "name": "GOLD", "price": "4,082.40", "unit": "$/oz", "pct": 0.62}, {"icon": "🥈", "name": "SILVER", "price": "48.15", "unit": "$/oz", "pct": 1.12},
                        {"icon": "🛢️", "name": "CRUDE OIL", "price": "91.20", "unit": "$/bbl", "pct": -0.85}, {"icon": "🔥", "name": "NAT. GAS", "price": "3.42", "unit": "$/mmBtu", "pct": 2.10}],
        "ath": {"hit": [{"name": "SBIN"}, {"name": "TRENT"}], "near": [{"name": "HDFCBANK", "pct": "-0.8%"}, {"name": "ICICIBANK", "pct": "-1.2%"}, {"name": "LT", "pct": "-1.9%"}], "total": 50},
        "watch_sectors": [{"name": "PSU BANK", "tone": "up", "why": "Strong yesterday +2.85%"}, {"name": "PHARMA", "tone": "up", "why": "Strong yesterday +1.65%"},
                          {"name": "IT", "tone": "dn", "why": "Weak yesterday -1.15%"}, {"name": "METAL", "tone": "dn", "why": "Weak yesterday -0.54%"}],
        "watch_stocks": [{"name": "SBIN", "why": "Jumped +2.94% yesterday", "tag": "STRONG", "tone": "up"},
                         {"name": "SUNPHARMA", "why": "Jumped +2.15% yesterday", "tag": "STRONG", "tone": "up"},
                         {"name": "INFY", "why": "Fell -1.82% yesterday", "tag": "WEAK", "tone": "dn"},
                         {"name": "TATASTEEL", "why": "Fell -1.45% yesterday", "tag": "WEAK", "tone": "dn"}],
        "news": [{"title": "DEMO headline: sample news line one goes here", "note": "Source: demo", "tone": ""},
                 {"title": "DEMO headline: sample news line two goes here", "note": "Source: demo", "tone": ""},
                 {"title": "DEMO headline: sample news line three goes here", "note": "Source: demo", "tone": ""}],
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
    tp, ws, sector_all = _sector_moves(yf)
    tg, tl, breadth = _stock_movers(yf)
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
        # No free source publishes Gift Nifty, so build an "Opening Mood" from US index futures (S&P 500 + Nasdaq)
        es, nq = _quote(yf, "ES=F"), _quote(yf, "NQ=F")
        if es:
            e_p = es["pct"]
            n_p = nq["pct"] if nq else e_p
            score = max(-1.0, min(1.0, (0.6 * e_p + 0.4 * n_p) / 1.5))      # +-1.5% = full needle swing
            label = ("STRONG GAP-DOWN RISK" if score <= -0.6 else "WEAK START LIKELY" if score <= -0.2 else
                     "FLAT / MIXED START" if score < 0.2 else "POSITIVE START LIKELY" if score < 0.6 else "STRONG GAP-UP LIKELY")
            data["gift_nifty"] = {"title": "Opening Mood", "price": f"{es['close']:,.2f}", "change": fmt_pct(e_p),
                                  "unit": "", "bias": label, "mood": round(score, 3),
                                  "sub": f"S&P fut {fmt_pct(e_p)}  ·  Nasdaq fut {fmt_pct(n_p)}"}
        else:
            data["gift_nifty"] = {"price": DASH, "change": DASH, "bias": "Check Gift Nifty before the bell"}
            data["missing"].append("gift_nifty")

    # ---- extra data for the new cards (each part optional: the card shows a note or hides if missing)
    data["sector_all"] = sector_all or []
    data["breadth"] = breadth
    data["index_series"] = {"nifty": nifty["series"], "banknifty": bank["series"], "sensex": sensex["series"]}
    data["day_range"] = {"high": nifty["high"], "low": nifty["low"], "close": nifty["close"]}
    data["ath"] = _ath_stocks(yf) if slot == "closing" else None
    data["commodities"] = None
    data["weekly"] = _weekly_extras(yf, nifty, bank, sensex) if slot == "weekend" else None
    if slot in ("closing", "weekend"):
        data["commodities"] = _commodities(yf)
        for k in ("commodities", "ath"):
            if not data[k]:
                data["missing"].append(k)
    data["pivot"] = f"{n_piv['pp']:,}"
    data["pivot_bias"] = "bull" if nifty["close"] >= n_piv["pp"] else "bear"
    data["watch_sectors"] = _watch_sectors(sector_all)
    data["watch_stocks"] = manual.get("stocks") or _watch_stocks(tg, tl)
    data["news"] = manual.get("news") or _fetch_news()
    if not data["news"]:
        data["missing"].append("news")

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
