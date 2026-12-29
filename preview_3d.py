# -*- coding: utf-8 -*-
"""3D Conversation + Lip-Sync Preview Reel (Zero posters, pure 3D characters + 2-3 word captions).
Triggered by: python main.py --slot preview_3d
"""
import array
import asyncio
import json
import math
import os
import shutil
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

DIALOGUE = [
    ("A", "भाई, मेरा स्टॉप लॉस हिट होते ही मार्केट ऊपर क्यों भाग जाता है?",
     "Bhai, mera stop loss hit hote hi market upar kyun bhaag jaata hai?", ["stop", "loss", "hit", "upar"]),
    ("B", "क्योंकि तुम अपना स्टॉप लॉस बिल्कुल वहीं लगाते हो जहाँ सब लगाते हैं!",
     "Kyunki tum apna stop loss bilkul wahin lagate ho jahan sab lagate hain!", ["stop", "loss", "wahin"]),
    ("A", "तो बड़े प्लेयर्स क्या करते हैं?",
     "Toh bade players kya karte hain?", ["bade", "players"]),
    ("B", "वो पहले स्टॉप लॉस स्वीप करते हैं, और फिर असली रैली शुरू होती है!",
     "Woh pehle stop loss sweep karte hain, aur phir asli rally shuru hoti hai!", ["sweep", "asli", "rally"]),
]


async def _gen_edge(text, voice, out_mp3, use_rate=True):
    import edge_tts
    if use_rate:
        comm = edge_tts.Communicate(text, voice=voice, rate="+6%")
    else:
        comm = edge_tts.Communicate(text, voice=voice)
    await comm.save(out_mp3)


def _synth_line(idx, spk, hi_txt, cap_txt, out_dir):
    mp3 = os.path.join(out_dir, f"line_{idx}.mp3")
    voice = "hi-IN-MadhurNeural" if spk == "A" else "hi-IN-SwaraNeural"
    for attempt in range(2):
        try:
            asyncio.run(_gen_edge(hi_txt, voice, mp3, use_rate=(attempt == 0)))
            if os.path.exists(mp3) and os.path.getsize(mp3) > 500:
                return mp3
        except Exception as e:
            print(f"edge_tts attempt {attempt + 1} failed for line {idx}: {type(e).__name__}: {e}")
            time.sleep(1.0)

    import narrated_reel as nr
    try:
        path, _, _, eng = nr.synth(hi_txt, idx, out_dir, "auto")
        print(f"line {idx}: synthesized via narrated_reel ({eng})")
        return path
    except Exception as e:
        print(f"narrated_reel auto failed for line {idx}: {type(e).__name__}: {e}")

    try:
        path, _, _, eng = nr.synth(cap_txt, idx, out_dir, "flite")
        print(f"line {idx}: synthesized via flite fallback")
        return path
    except Exception as e:
        print(f"flite fallback failed for line {idx}: {type(e).__name__}: {e}")

    path, _, _, _ = nr.synth(hi_txt, idx, out_dir, "silent")
    print(f"line {idx}: using silent fallback")
    return path


def _envelope_24fps(audio_path, n_frames):
    raw = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", audio_path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    pcm = np.frombuffer(raw[: len(raw) // 2 * 2], dtype=np.int16).astype(np.float32)
    if len(pcm) == 0:
        return [0.0] * n_frames
    hop = max(1, int(16000 / FPS))
    vals = []
    for i in range(n_frames):
        seg = pcm[i * hop : (i + 1) * hop]
        vals.append(float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0)
    mx = max(vals) or 1.0
    return [round(min(1.0, (v / mx) * 1.35), 3) for v in vals]


def _dur(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def _font(size):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _overlay_captions(frames_dir, n_frames, line_spans):
    fnt = _font(64)
    for idx in range(1, n_frames + 1):
        fp = os.path.join(frames_dir, f"f{idx:03d}.jpg")
        if not os.path.exists(fp):
            continue
        im = Image.open(fp).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
        dr = ImageDraw.Draw(im)
        t = (idx - 1) / FPS
        active = next((sp for sp in line_spans if sp["s"] <= t < sp["e"]), None)
        if active:
            words = active["cap"].split()
            prog = min(1.0, max(0.05, (t - active["s"]) / max(0.4, (active["e"] - active["s"]) * 0.85)))
            shown = max(1, int(math.ceil(prog * len(words))))
            vis = words[max(0, shown - 3) : shown]
            widths = [dr.textlength(w + " ", font=fnt) for w in vis]
            px = 540 - sum(widths) / 2
            py = 1520
            for w, wd in zip(vis, widths):
                clean = w.lower().strip(".,!?")
                col = (45, 212, 191) if clean in active["hi"] else (255, 255, 255)
                dr.text((px + 3, py + 4), w, font=fnt, fill=(0, 0, 0))
                dr.text((px, py), w, font=fnt, fill=col)
                px += wd
        im.save(fp, quality=92)


def render_3d_preview(out_dir=None):
    out_dir = out_dir or os.path.join(HERE, "out_preview_3d")
    shutil.rmtree(out_dir, ignore_errors=True)
    frames_dir = os.path.join(out_dir, "f")
    os.makedirs(frames_dir, exist_ok=True)

    audio_files, line_spans, env_a, env_b, cuts = [], [], [], [], []
    t_cur = 0.0

    # Camera presets per speaker
    cams = [
        ([-0.82, -0.75, 1.65], [-0.82, 0.55, 1.56]),  # A close-up
        ([0.82, -0.75, 1.65], [0.82, 0.55, 1.56]),    # B close-up
        ([-1.15, -0.85, 1.72], [-0.65, 0.55, 1.54]),  # A reaction
        ([0.0, -1.65, 1.52], [0.0, 0.2, 1.25]),       # Desk + chart + two-shot
    ]

    for i, (spk, hi_txt, cap_txt, hi_words) in enumerate(DIALOGUE):
        audio_path = _synth_line(i, spk, hi_txt, cap_txt, out_dir)
        d = _dur(audio_path) + 0.25
        nf = max(12, int(round(d * FPS)))
        env = _envelope_24fps(audio_path, nf)
        if max(env) == 0.0:
            env = [round(0.35 + 0.45 * abs(math.sin(k * 0.45)), 3) for k in range(nf)]

        if spk == "A":
            env_a.extend(env)
            env_b.extend([0.0] * nf)
        else:
            env_a.extend([0.0] * nf)
            env_b.extend(env)

        cam_pos, tgt_pos = cams[i % len(cams)]
        cuts.append({"start_frame": len(env_a) - nf + 1, "cam": cam_pos, "tgt": tgt_pos})
        line_spans.append({"s": t_cur, "e": t_cur + nf / FPS, "cap": cap_txt, "hi": hi_words})
        audio_files.append((audio_path, t_cur))
        t_cur += nf / FPS

    total_frames = len(env_a)
    tl_path = os.path.join(out_dir, "timeline.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump({"fps": FPS, "total_frames": total_frames, "env_a": env_a, "env_b": env_b, "cuts": cuts}, f)

    blender_bin = shutil.which("blender")
    if not blender_bin:
        raise RuntimeError("Blender is not installed on this runner.")
    subprocess.run([blender_bin, "--background", "--python-exit-code", "1", "--python", os.path.join(HERE, "blender_convo.py"), "--", tl_path, frames_dir], check=True)

    import math as _m  # ensure math is available in _overlay_captions
    globals()["math"] = _m
    _overlay_captions(frames_dir, total_frames, line_spans)

    # Mix all spoken lines into one WAV
    mix_wav = os.path.join(out_dir, "mix.wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for mp3, _ in audio_files:
        cmd += ["-i", mp3]
    filt = "".join(f"[{i}:a]adelay={int(st*1000)}|{int(st*1000)}[a{i}];" for i, (_, st) in enumerate(audio_files))
    filt += "".join(f"[a{i}]" for i in range(len(audio_files))) + f"amix=inputs={len(audio_files)}:normalize=0[out]"
    subprocess.run(cmd + ["-filter_complex", filt, "-map", "[out]", "-t", f"{t_cur:.3f}", mix_wav], check=True)

    os.makedirs("generated", exist_ok=True)
    out_mp4 = os.path.join("generated", "preview_3d.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f%03d.jpg"),
         "-i", mix_wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out_mp4],
        check=True,
    )
    print("DONE 3D PREVIEW:", out_mp4)
    return {"type": "video", "path": out_mp4}
