# -*- coding: utf-8 -*-
"""AI video & real stock footage for reels (Hugging Face HF_TOKEN, public Gradio Spaces, Pixabay, Pexels).
All 4 options are free without a credit card. Without any key, public Gradio Spaces are tried automatically."""
import os, re, shutil, subprocess

QUERY = {
    "tower": "mobile network tower", "pump": "petrol pump fuel station", "refinery": "oil refinery", "barrel": "oil barrels",
    "store": "retail shop store", "cart": "shopping cart supermarket", "rig": "gas flare flame industry", "spool": "yarn thread textile",
    "factory": "factory chimney industry", "bell": "stock exchange trading", "chart": "stock market chart", "coins": "indian rupee money",
    "gear": "gears machinery", "solar": "solar panels", "link": "business handshake", "tv": "television electronics",
    "dress": "clothing fashion store", "bag": "shopping bags", "basket": "grocery vegetables market", "bottle": "cold drink bottle",
    "vs": "business competition", "trophy": "trophy winner",
    "bank": "bank building", "home": "house keys home loan", "piggy": "piggy bank savings", "card": "credit card payment", "phone": "mobile banking app smartphone",
    "atm": "atm cash withdrawal", "shield": "insurance protection",
    "highway_night": "car driving dark highway night headlights",
    "crowd_trap": "stock market traders busy trading floor",
    "desk": "stock trader working at dark moody office desk with glowing candlestick charts and warm overhead lamp",
}
SECONDS = int(os.environ.get("FOOTAGE_SECONDS", "6"))
FPS = int(os.environ.get("FOOTAGE_FPS", "24"))
HF_MODELS = ("Wan-AI/Wan2.2-TI2V-5B", "Wan-AI/Wan2.1-T2V-14B", "zai-org/CogVideoX-5b")
GRADIO_SPACES = ("Wan-AI/Wan2.1", "Lightricks/ltx-video-distilled", "zai-org/CogVideoX-5B-Space")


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
    prompt = f"Cinematic realistic vertical 9:16 video of {query}, photorealistic, dramatic warm lighting, sharp focus, 4k"
    model_override = os.environ.get("HF_VIDEO_MODEL", "").strip()
    models = (model_override,) if model_override else HF_MODELS
    for model in models:
        try:
            print(f"footage hf: generating '{query}' with {model}...")
            video_bytes = client.text_to_video(prompt=prompt, model=model)
            if video_bytes:
                with open(mp4_path, "wb") as f:
                    f.write(video_bytes)
                return True
        except Exception as e:
            print(f"footage hf ({model}): {type(e).__name__}: {e}")
    return False


def _generate_gradio(query, mp4_path):
    """Fallback: generate a clip via public Hugging Face Gradio Spaces (zero API key needed)."""
    try:
        from gradio_client import Client
    except ImportError:
        print("footage gradio: gradio_client not installed")
        return False
    hf_token = os.environ.get("HF_TOKEN", "").strip() or None
    prompt = f"Cinematic realistic vertical video of {query}, dramatic warm lighting, sharp focus, 4k"
    for space in GRADIO_SPACES:
        try:
            print(f"footage gradio: trying {space} for '{query}'...")
            client = Client(space, hf_token=hf_token)
            res = client.predict(prompt, api_name="/predict")
            vid_path = res.get("video") if isinstance(res, dict) else (res[0] if isinstance(res, (list, tuple)) else res)
            if isinstance(vid_path, dict):
                vid_path = vid_path.get("video") or vid_path.get("path")
            if isinstance(vid_path, str) and os.path.exists(vid_path):
                shutil.copy2(vid_path, mp4_path)
                return True
        except Exception as e:
            print(f"footage gradio ({space}): {type(e).__name__}: {e}")
    return False


def get_frames(art, outdir):
    """-> {'dir': 'clips/<art>', 'n': frames, 'fps': FPS} (paths relative to the page) or None. Never raises."""
    if os.environ.get("FOOTAGE", "1") == "0" or not art:
        return None
    query = QUERY.get(art) or re.sub(r"[_-]+", " ", str(art)).strip()
    if not query:
        return None
    pk = os.environ.get("PIXABAY_API_KEY", "").strip()
    xk = os.environ.get("PEXELS_API_KEY", "").strip()
    hk = os.environ.get("HF_TOKEN", "").strip()
    prefer = os.environ.get("FOOTAGE_PROVIDER", "ai").strip().lower()
    try:
        import requests
        rel = f"clips/{art}"
        d = os.path.join(outdir, rel)
        os.makedirs(d, exist_ok=True)
        mp4 = os.path.join(d, "src.mp4")
        got_video = False

        if prefer in ("ai", "hf"):
            if hk:
                got_video = _generate_hf(query, mp4)
            if not got_video:
                got_video = _generate_gradio(query, mp4)

        if not got_video and (pk or xk):
            link = find_link(query)
            if link:
                with requests.get(link, stream=True, timeout=90) as r:
                    r.raise_for_status()
                    with open(mp4, "wb") as f:
                        for ch in r.iter_content(1 << 20):
                            f.write(ch)
                got_video = True

        if not got_video and prefer not in ("ai", "hf"):
            if hk:
                got_video = _generate_hf(query, mp4)
            if not got_video:
                got_video = _generate_gradio(query, mp4)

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
