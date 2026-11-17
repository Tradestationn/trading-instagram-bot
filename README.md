# 📈 Automated Indian Stock Market Instagram Publisher (@tradestationn)

Posts trading content to Instagram 4× a day (Asia/Kolkata) from GitHub Actions.

| IST | Slot | Output |
|---|---|---|
| 09:00 | `morning` | 1080×1080 image: prev. close, pivot levels, Gift Nifty, FII/DII, plan |
| 12:00 | `quiz` | 30s reel: question for 20s, answer revealed for the last 10s |
| 16:00 | `closing` | 1080×1080 image: closing numbers, sectors, gainers/losers |
| 20:00 | `reel` | 30s education reel (rotating lessons) |

On weekends / NSE holidays the morning and closing slots switch to a prep-checklist / mindset card
(`market_calendar.py` holds the holiday list - update it every December).

## Data
Numbers come from yfinance (Nifty, Sensex, Bank Nifty, VIX, sector indices, large-cap movers) and a
best-effort NSE call for FII/DII. **If core numbers can't be fetched the run aborts and posts nothing.**
Gift Nifty has no reliable free source: put it in `manual_inputs.json` (see `manual_inputs.example.json`)
or it shows "—".

## Run locally
```
pip install -r requirements.txt && playwright install chromium   # also needs ffmpeg
python main.py --slot quiz --demo        # fake numbers, never posts - preview in generated/
python main.py --slot morning --dry-run  # real numbers, renders only
python main.py --slot morning            # posts if credentials are set
```

## Setup (GitHub)
1. Private repo, push these files.
2. Settings → Secrets → Actions: `IG_SESSIONID` (preferred) or `IG_USERNAME` + `IG_PASSWORD`.
3. Actions tab → *Daily Instagram Trading Poster* → Run workflow to test each slot.

> `instagrapi` is an unofficial client. Instagram can challenge or restrict logins from cloud IPs.
> The official route is the Meta Graph API (`publish_instagram.ps1`), which needs a Business account
> and a public URL for each media file.

`build_*.ps1`, `fancy_*.html`, `preview_*.html` and `template_quiz.html` are leftovers from designing the
templates; the bot only uses `template_morning/postmarket/quiz_reel/education.html`.
