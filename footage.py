# -*- coding: utf-8 -*-
"""Real stock footage & free AI video for reels (Pixabay, Pexels, or Hugging Face HF_TOKEN).
Needs ONE of: PIXABAY_API_KEY, PEXELS_API_KEY, or HF_TOKEN (all have free tiers without a card).
Without any key, or if everything fails, the reels use the drawn illustrations instead.
Set FOOTAGE_PROVIDER=hf to prefer Hugging Face AI video over stock footage."""
import os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))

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
SECONDS = int(os.environ.get("FOOTAGE_SECONDS", "6"))
FPS = int(os.environ.get("FOOTAGE_FPS", "24"))
HF_MODELS = ("Wan-AI/Wan2.2-TI2V-5B", "Wan-AI/Wan2.1-T2V-14B", "zai-org/CogVideoX-5b")


def _pick_file(video):
    """Smallest mp4 that is at least 720px wide (prefer portrait/vertical for Reels)."""
    files = [f for f in video.get("video_files", []) if (f.get("file_type") or "").endswith("mp4") and (f.get("width") or 0) >= 720 and f.get("link")]
    if not files:
        return None
    portrait = [f for f in files if (f.get("height") or 0) >= (f.get("width") or 0)]
    pool = portrait or files
    return min(pool, key=lambda f: f["width"])


def search(query, key, tries=6):
    import requests
    for params in (
        {"query": query, "per_page": tries, "orientation": "portrait", "size": "medium"},
        {"query": query, "per_page": tries, "size": "medium"},
    ):
        r = requests.get("https://api.pexels.com/videos/search", params=params, headers={"Authorization": key}, timeout=30)
        if r.status_code != 200:
            raise RuntimeError(f"Pexels HTTP {r.status_code}")
        vids = [v for v in r.json().get("videos", []) if (v.get("duration") or 0) >= 3]
        for v in vids:
            f = _pick_file(v)
            if f:
                return f["link"]
    return None


def search_pixabay(query, key, tries=8):
    import requests
    r = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": query, "video_type": "film", "per_page": tries, "safesearch": "true"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"Pixabay HTTP {r.status_code}")
    hits = [h for h in r.json().get("hits", []) if (h.get("duration") or 0) >= 3]
    # Prefer vertical/portrait clips first, then any HD clip
    candidates = []
    for h in hits:
        vs = h.get("videos") or {}
        for size in ("large", "medium", "small"):
            v = vs.get(size) or {}
            w, ht = v.get("width") or 0, v.get("height") or 0
            if v.get("url") and w >= 720:
                candidates.append((0 if ht >= w else 1, w, v["url"]))
                break
    if candidates:
        candidates.sort(key=lambda x: (x[0], -x[1]))
        return candidates[0][2]
    return None


def find_link(query):
    pk, xk = os.environ.get("PIXABAY_API_KEY", "").strip(), os.environ.get("PEXELS_API_KEY", "").strip()
    errs = []
    for name, key, fn in (("Pixabay", pk, search_pixabay), ("Pexels", xk, search)):
        if not key:
            continue
        try:
            link = fn(query, key)
            if link:
                return link
        except Exception as e:
            errs.append(f"{name}: {e}")
    if errs:
        print("footage search:", "; ".join(errs))
    return None


def _generate_hf(query, mp4_path):
    """Generate a realistic vertical clip via Hugging Face InferenceClient (free HF_TOKEN, no card needed)."""
    hf_token = os.environ.get("HF_TOKEN", "").strip()
    if not hf_token:
        return False
    try:
        from huggingface_hub import InferenceClient
    except ImportError:
        print("footage hf: huggingface_hub not installed")
        return False
    client = InferenceClient(provider="auto", api_key=hf_token)
    prompt = f"Cinematic realistic vertical 9:16 video of {query}, photorealistic, sharp focus, natural lighting, 4k"
    model_override = os.environ.get("HF_VIDEO_MODEL", "").strip()
    models = (model_override,) if model_override else HF_MODELS
    for model in models:
        try:
            video_bytes = client.text_to_video(prompt=prompt, model=model)
            if video_bytes:
                with open(mp4_path, "wb") as f:
                    f.write(video_bytes)
                return True
        except Exception as e:
            print(f"footage hf ({model}): {type(e).__name__}: {e}")
    return False


def _render_blender(d, seconds=4, fps=24):
    """Render a 3D trading room clip via headless Blender (free, zero API keys)."""
    blender_bin = shutil.which("blender")
    if not blender_bin:
        return False
    script = os.path.join(HERE, "blender_scene.py")
    if not os.path.exists(script):
        return False
    cache_dir = os.path.join(os.path.dirname(os.path.abspath(d)), "_blender_cache")
    cached = sorted(x for x in os.listdir(cache_dir) if x.endswith(".jpg")) if os.path.isdir(cache_dir) else []
    if len(cached) < 12:
        os.makedirs(cache_dir, exist_ok=True)
        print(f"footage blender: rendering {seconds}s @ {fps}fps...")
        r = subprocess.run([blender_bin, "--background", "--python", script, "--", cache_dir, str(seconds), str(fps), "desk"], capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            print("footage blender failed:", (r.stderr or r.stdout)[-300:])
            return False
        cached = sorted(x for x in os.listdir(cache_dir) if x.endswith(".jpg"))
    if len(cached) < 12:
        return False
    for fn in cached:
        shutil.copy2(os.path.join(cache_dir, fn), os.path.join(d, fn))
    return True


def get_frames(art, outdir):
    """-> {'dir': 'clips/<art>', 'n': frames, 'fps': FPS} (paths relative to the page) or None. Never raises."""
    pk = os.environ.get("PIXABAY_API_KEY", "").strip()
    xk = os.environ.get("PEXELS_API_KEY", "").strip()
    hk = os.environ.get("HF_TOKEN", "").strip()
    has_blender = bool(shutil.which("blender"))
    if not (pk or xk or hk or has_blender) or os.environ.get("FOOTAGE", "1") == "0" or not art:
        return None
    query = QUERY.get(art) or re.sub(r"[_-]+", " ", str(art)).strip()
    if not query:
        return None
    try:
        import requests
        rel = f"clips/{art}"
        d = os.path.join(outdir, rel)
        os.makedirs(d, exist_ok=True)
        mp4 = os.path.join(d, "src.mp4")
        prefer = os.environ.get("FOOTAGE_PROVIDER", "").strip().lower()
        got_video = False

        if prefer == "blender" or (not pk and not xk and not hk and has_blender):
            if _render_blender(d, seconds=4, fps=FPS):
                n = len([x for x in os.listdir(d) if x.endswith(".jpg")])
                print(f"footage: {art} ok via blender ({n} frames @ {FPS}fps)")
                return {"dir": rel, "n": n, "fps": FPS}

        if prefer == "hf" and hk:
            got_video = _generate_hf(query, mp4)

        if not got_video and (pk or xk):
            link = find_link(query)
            if link:
                with requests.get(link, stream=True, timeout=90) as r:
                    r.raise_for_status()
                    with open(mp4, "wb") as f:
                        for ch in r.iter_content(1 << 20):
                            f.write(ch)
                got_video = True

        if not got_video and prefer != "hf" and hk:
            got_video = _generate_hf(query, mp4)

        if not got_video and has_blender:
            if _render_blender(d, seconds=4, fps=FPS):
                n = len([x for x in os.listdir(d) if x.endswith(".jpg")])
                print(f"footage: {art} ok via blender ({n} frames @ {FPS}fps)")
                return {"dir": rel, "n": n, "fps": FPS}

        if not got_video:
            print(f"footage: no clip for {art}")
            return None

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-t", str(SECONDS), "-i", mp4,
                "-vf", f"fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                "-q:v", "4", os.path.join(d, "f%03d.jpg"),
            ],
            check=True,
        )
        os.remove(mp4)
        n = len([x for x in os.listdir(d) if x.endswith(".jpg")])
        if n < 6:
            return None
        print(f"footage: {art} ok ({n} frames @ {FPS}fps)")
        return {"dir": rel, "n": n, "fps": FPS}
    except Exception as e:
        print(f"footage: {art} skipped ({type(e).__name__}: {e})")
        return None


def prepare(arts, outdir):
    return {a: c for a in dict.fromkeys(arts) if (c := get_frames(a, outdir))}
