# -*- coding: utf-8 -*-
"""Real stock footage for the animated reels (free Pixabay or Pexels API; both free for commercial use, no attribution needed).
Needs ONE of the secrets PIXABAY_API_KEY (pixabay.com/api/docs) or PEXELS_API_KEY (pexels.com/api, new keys are paused at the moment). Without a key, or if anything fails, the reels use the drawn illustrations instead.
Change a clip by editing its search words in QUERY below."""
import os, re, json, subprocess, hashlib

QUERY = {
    "tower": "mobile network tower", "pump": "petrol pump fuel station", "refinery": "oil refinery", "barrel": "oil barrels",
    "store": "retail shop store", "cart": "shopping cart supermarket", "rig": "gas flare flame industry", "spool": "yarn thread textile",
    "factory": "factory chimney industry", "bell": "stock exchange trading", "chart": "stock market chart", "coins": "indian rupee money",
    "gear": "gears machinery", "solar": "solar panels", "link": "business handshake", "tv": "television electronics",
    "dress": "clothing fashion store", "bag": "shopping bags", "basket": "grocery vegetables market", "bottle": "cold drink bottle",
    "vs": "business competition", "trophy": "trophy winner",
    "bank": "bank building", "home": "house keys home loan", "piggy": "piggy bank savings", "card": "credit card payment", "phone": "mobile banking app smartphone",
    "atm": "atm cash withdrawal", "shield": "insurance protection",
}
SECONDS, FPS = 3, 10

def _pick_file(video):
    """smallest mp4 that is at least 1000 px wide (sharp enough for a full-screen background)"""
    files = [f for f in video.get("video_files", []) if (f.get("file_type") or "").endswith("mp4") and (f.get("width") or 0) >= 1000 and f.get("link")]
    return min(files, key=lambda f: f["width"]) if files else None

def search(query, key, tries=6):
    import requests
    r = requests.get("https://api.pexels.com/videos/search", params={"query": query, "per_page": tries, "size": "medium"}, headers={"Authorization": key}, timeout=30)
    if r.status_code != 200: raise RuntimeError(f"Pexels HTTP {r.status_code}")
    vids = [v for v in r.json().get("videos", []) if (v.get("duration") or 0) >= 3]
    for v in vids:
        f = _pick_file(v)
        if f: return f["link"]
    return None

def search_pixabay(query, key, tries=8):
    import requests
    r = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": query, "per_page": tries, "safesearch": "true"}, timeout=30)
    if r.status_code != 200: raise RuntimeError(f"Pixabay HTTP {r.status_code}")
    for h in r.json().get("hits", []):
        if (h.get("duration") or 0) < 3: continue
        vs = h.get("videos") or {}
        for size in ("medium", "large", "small"):     # sharp enough for a full-screen background, smallest first
            v = vs.get(size) or {}
            if v.get("url") and (v.get("width") or 0) >= 900: return v["url"]
    return None

def find_link(query):
    pk, xk = os.environ.get("PIXABAY_API_KEY", "").strip(), os.environ.get("PEXELS_API_KEY", "").strip()
    errs = []
    for name, key, fn in (("Pixabay", pk, search_pixabay), ("Pexels", xk, search)):
        if not key: continue
        try:
            link = fn(query, key)
            if link: return link
        except Exception as e: errs.append(f"{name}: {e}")
    if errs: print("footage search:", "; ".join(errs))
    return None

def get_frames(art, outdir):
    """-> {'dir': 'clips/<art>', 'n': frames} (paths relative to the page) or None. Never raises."""
    if not (os.environ.get("PIXABAY_API_KEY", "").strip() or os.environ.get("PEXELS_API_KEY", "").strip()) or os.environ.get("FOOTAGE", "1") == "0" or art not in QUERY: return None
    try:
        import requests
        rel = f"clips/{art}"; d = os.path.join(outdir, rel); os.makedirs(d, exist_ok=True)
        link = find_link(QUERY[art])
        if not link: print(f"footage: no clip for {art}"); return None
        mp4 = os.path.join(d, "src.mp4")
        with requests.get(link, stream=True, timeout=90) as r:
            r.raise_for_status()
            with open(mp4, "wb") as f:
                for ch in r.iter_content(1 << 20): f.write(ch)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-t", str(SECONDS), "-i", mp4, "-vf", f"fps={FPS},scale=540:960:force_original_aspect_ratio=increase,crop=540:960", "-q:v", "5", os.path.join(d, "f%03d.jpg")], check=True)
        os.remove(mp4)
        n = len([x for x in os.listdir(d) if x.endswith(".jpg")])
        if n < 6: return None
        print(f"footage: {art} ok ({n} frames)"); return {"dir": rel, "n": n, "fps": FPS}
    except Exception as e:
        print(f"footage: {art} skipped ({type(e).__name__}: {e})"); return None

def prepare(arts, outdir):
    return {a: c for a in dict.fromkeys(arts) if (c := get_frames(a, outdir))}
