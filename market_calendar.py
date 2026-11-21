"""
Indian Stock Market Calendar & Holiday Detection Engine
Checks if today is a regular trading session, weekend, or NSE/BSE official holiday.

Uses the stdlib `zoneinfo` (no pytz needed).  On Windows also `pip install tzdata`.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

# NSE equity-segment trading holidays that fall on WEEKDAYS (weekends are handled separately).
# Source: NSE circular for calendar year 2026 (cross-checked against two broker listings).
# Re-check this list every December when NSE publishes next year's calendar.
NSE_HOLIDAYS = {
    # 2026
    "2026-01-15": "Municipal Corporation Election (Maharashtra)",
    "2026-01-26": "Republic Day",
    "2026-03-03": "Holi",
    "2026-03-26": "Shri Ram Navami",
    "2026-03-31": "Shri Mahavir Jayanti",
    "2026-04-03": "Good Friday",
    "2026-04-14": "Dr. Baba Saheb Ambedkar Jayanti",
    "2026-05-01": "Maharashtra Day",
    "2026-05-28": "Bakri Id",
    "2026-06-26": "Muharram",
    "2026-09-14": "Ganesh Chaturthi",
    "2026-10-02": "Mahatma Gandhi Jayanti",
    "2026-10-20": "Dussehra",
    "2026-11-10": "Diwali Balipratipada",
    "2026-11-24": "Guru Nanak Jayanti",
    "2026-12-25": "Christmas",
}


def get_ist_now():
    return datetime.now(IST)


def closed_kind(now=None):
    """'sat' | 'sun' | 'hol' on a closed day, None on a trading day.  Env FORCE_CLOSED=sat|sun|hol is for testing only."""
    import os
    forced = os.environ.get("FORCE_CLOSED", "").strip().lower()
    if forced in ("sat", "sun", "hol"):
        return forced
    now = now or get_ist_now()
    if now.weekday() == 5:
        return "sat"
    if now.weekday() == 6:
        return "sun"
    return "hol" if now.strftime("%Y-%m-%d") in NSE_HOLIDAYS else None


def is_market_open_today(now=None):
    """
    Returns (is_open: bool, reason: str).
    Closed on Saturday/Sunday and on NSE trading holidays.
    (Muhurat trading on Diwali falls on a Sunday in 2026 and is treated as closed.)
    """
    now = now or get_ist_now()
    import os
    forced = os.environ.get("FORCE_CLOSED", "").strip().lower()
    if forced in ("sat", "sun", "hol"):
        return False, {"sat": "Weekend", "sun": "Weekend", "hol": "Holiday: Test Holiday"}[forced]

    # 0 = Monday ... 5 = Saturday, 6 = Sunday
    if now.weekday() >= 5:
        return False, "Weekend"

    date_str = now.strftime("%Y-%m-%d")
    if date_str in NSE_HOLIDAYS:
        return False, f"Holiday: {NSE_HOLIDAYS[date_str]}"

    return True, "Trading Day"


if __name__ == "__main__":
    is_open, reason = is_market_open_today()
    print(f"Current Date: {get_ist_now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Market Status: {'OPEN' if is_open else 'CLOSED'} ({reason})")
