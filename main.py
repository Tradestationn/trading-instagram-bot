"""
Main entry point for the automated Instagram trading-content bot.

    python main.py --slot morning            # generate + post (if credentials are set)
    python main.py --slot quiz --dry-run     # generate only, never post
    python main.py --slot closing --demo     # sample (fake) numbers, never posts - for previews

Posting needs IG_SESSIONID  (preferred)  or  IG_USERNAME + IG_PASSWORD.
Live runs refuse to post if market data can't be fetched, so fake numbers never go out.
"""

import argparse
import os
import sys

from content_engine import get_slot_content
from data_fetcher import DataUnavailable, fetch_live_market_data
from market_calendar import get_ist_now, is_market_open_today
from render_engine import render_slot


def instagram_login():
    from instagrapi import Client

    cl = Client()
    cl.set_country("IN")
    cl.set_locale("en_IN")
    cl.set_timezone_offset(5 * 3600 + 1800)

    sessionid = os.environ.get("IG_SESSIONID", "").strip()
    username, password = os.environ.get("IG_USERNAME"), os.environ.get("IG_PASSWORD")

    if sessionid:
        print("Authenticating with sessionid...")
        cl.login_by_sessionid(sessionid)
    else:
        session_file = "session.json"
        if os.path.exists(session_file):
            cl.load_settings(session_file)
        cl.login(username, password)
        cl.dump_settings(session_file)
    print("Authenticated.")
    return cl


def post(result, caption):
    cl = instagram_login()
    if result["type"] == "video":
        print(f"Uploading reel {result['path']} ...")
        media = cl.clip_upload(result["path"], caption=caption, thumbnail=_thumb_path(result))
    else:
        print(f"Uploading photo {result['path']} ...")
        media = cl.photo_upload(result["path"], caption=caption)
    print(f"\nSUCCESS - published. Media ID: {media.pk}")


def _thumb_path(result):
    from pathlib import Path

    t = result.get("thumb")
    if not t:
        return None
    # Instagram wants a JPEG thumbnail; convert the PNG frame
    from PIL import Image

    jpg = Path(t).with_suffix(".jpg")
    Image.open(t).convert("RGB").save(jpg, "JPEG", quality=92)
    return jpg


def run(slot, dry_run=False, demo=False):
    if slot == "voicetest":      # builds the narrated Hindi reel only (never posts) - for checking the voice
        from narrated_reel import build
        os.makedirs("generated", exist_ok=True)
        build(os.path.join("generated", "voicetest_reel.mp4"), engine="edge")
        return
    now = get_ist_now()
    print(f"[{now.strftime('%Y-%m-%d %H:%M:%S IST')}] slot={slot} demo={demo} dry_run={dry_run}")

    is_open, reason = is_market_open_today(now)
    print(f"Market: {'OPEN' if is_open else 'CLOSED'} ({reason})")

    # Only the two market-data slots need live numbers, and only on trading days
    needs_data = slot in ("morning", "closing") and is_open
    try:
        data = fetch_live_market_data(demo=demo, slot=slot if needs_data else None) if (needs_data or demo) \
            else fetch_live_market_data(demo=True)
    except DataUnavailable as e:
        print(f"\nABORTED - market data unavailable: {e}\nNothing was posted.")
        sys.exit(2)

    content = get_slot_content(slot, data)
    print(f"Content: [{content.get('tag')}] {content.get('title')}")

    result = render_slot(slot, data, content)
    print(f"Rendered {result['type']}: {result['path']}")

    with open(os.path.join("generated", f"{slot}_caption.txt"), "w", encoding="utf-8") as f:
        f.write(content["caption"])

    has_creds = os.environ.get("IG_SESSIONID") or (os.environ.get("IG_USERNAME") and os.environ.get("IG_PASSWORD"))
    if demo or dry_run or not has_creds:
        why = "demo data" if demo else "--dry-run" if dry_run else "no Instagram credentials"
        print(f"\nDRY RUN ({why}) - not posting.\n--- Caption ---\n{content['caption']}")
        return

    try:
        post(result, content["caption"])
    except Exception as e:
        print(f"\nERROR during Instagram upload: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slot", choices=["morning", "quiz", "closing", "reel", "voicetest"], default="morning")
    parser.add_argument("--dry-run", action="store_true", help="render only, never post")
    parser.add_argument("--demo", action="store_true", help="use sample numbers (never posts)")
    args = parser.parse_args()
    run(args.slot, dry_run=args.dry_run, demo=args.demo)
