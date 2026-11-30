#!/usr/bin/env python3
"""Assemble the full 3:44 EP: approved shot 1-6 cut + 145 s placeholder coda.

Video
  the approved 79.000 s master is stream-copied (not re-encoded), then the
  coda rendered by coda_ep.py is appended with the concat demuxer.
  2370 + 4350 = 6720 frames = 224.000 s, 2560x1440 / 30 fps / High L5.1.

Sound
  one continuous BGM from source 0.010 s for the whole 224 s, gain 0.832,
  plus the approved shot2 voice and shot3/5/6 SFX at their cut offsets.
  The old cut's 250 ms tail fade at 79.000 is removed: the song continues.
  A single gain lands the whole track at -14.5 LUFS / TP <= -1.5 dBTP.
  The first 79 s is therefore ~0.14 dB quieter than the approved short cut
  (measured; documented in the delivery note), while the seam is continuous.

Outputs
  work/film/renders/elyms-ep-1440p-voice-bgm.mp4
  work/film/renders/elyms-ep-720p-preview.mp4
  work/film/renders/verify-ep-2k.json
  work/film/stills/ep-3m44/  (2K stills + contact)

  work/shot2/.venv/bin/python tools/film/assemble_ep_2k.py
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
FPS = 30
DUR = 224.0
FRAMES = int(round(DUR * FPS))
OLD_DUR = 79.0

RENDERS = ROOT / "work/film/renders"
STILLS = ROOT / "work/film/stills/ep-3m44"
MASTER = RENDERS / "elyms-shot1-6-1440p-voice-bgm.mp4"
CODA = RENDERS / "_coda-2k-silent.mp4"
VIDEO = RENDERS / "_ep-2k-video.mp4"
MIX = RENDERS / "_ep-2k-mix.wav"
OUT = RENDERS / "elyms-ep-1440p-voice-bgm.mp4"
PREVIEW = RENDERS / "elyms-ep-720p-preview.mp4"
VERIFY = RENDERS / "verify-ep-2k.json"

SRC = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
VOICE = ROOT / "work/shot2/renders/shot2-first-contact-1440p-voice.mp4"
SFX = {
    "shot3": ROOT / "work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-sfx.wav",
    "shot5": ROOT / "work/shot5/sfx/shot5-sfx.wav",
    "shot6": ROOT / "work/shot6/sfx/shot6-sfx.wav",
}
BGM_GAIN = 0.832
BASE_BGM_GAIN = {"shot3": 0.906, "shot5": 0.861, "shot6": 1.000}
BGM_HEAD = 0.010
VOICE_DB = 2.0
DUCK_DB = -6.0
TARGET_I = -14.5
TARGET_TP = -1.5
CUTS = [0.0, 19.4667, 26.4, 41.6333, 56.4, 71.6, 79.0]
CONTACT = [0.5, 19.5, 41.6, 56.4, 71.6, 78.9, 84.0, 95.0, 108.2,
           120.0, 140.0, 158.5, 180.0, 205.0, 212.0, 220.0]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def db(value):
    return 10 ** (value / 20.0)


def decode(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", "%.6f" % ss]
    cmd += ["-i", str(path)]
    if t is not None:
        cmd += ["-t", "%.6f" % t]
    cmd += ["-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32).reshape(-1, 2).copy()


def place(buf, sig, at):
    i = int(round(at * SR))
    n = min(len(sig), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sig[:n]
    return i, n


def write_wav(path, data):
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def measure_i(path):
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "loudnorm=I=%s:TP=%s:print_format=json" % (TARGET_I, TARGET_TP),
         "-f", "null", "-"], capture_output=True, text=True, check=True)
    txt = proc.stderr
    head = txt[txt.rfind("{"):]
    data = json.loads(head[:head.rfind("}") + 1])
    return float(data["input_i"]), float(data["input_tp"]), float(data["input_lra"])


def duck_gain(vox):
    block = 240
    n = len(vox) // block
    rms = np.sqrt((vox[:n * block].reshape(n, block) ** 2).mean(axis=1) + 1e-12)
    level = 20 * np.log10(rms + 1e-9)
    target = 1.0 + (db(DUCK_DB) - 1.0) * np.clip((level + 38.0) / 18.0, 0, 1)
    smooth = np.empty(n)
    prev = 1.0
    for i, v in enumerate(target):
        a = 0.35 if v < prev else 0.02
        prev = prev + (v - prev) * a
        smooth[i] = prev
    smooth = np.repeat(smooth, block)
    return np.pad(smooth, (0, len(vox) - len(smooth)), mode="edge")


def build_audio():
    on = int(round(DUR * SR))
    mix = np.zeros((on, 2), dtype=np.float64)

    src = decode(SRC)
    start = int(round(BGM_HEAD * SR))
    bgm = src[start:start + on] * BGM_GAIN
    if len(bgm) < on:
        bgm = np.pad(bgm, ((0, on - len(bgm)), (0, 0)))
    mix += bgm

    # shot2 voice at 19.4667, with the BGM ducked first (same as the short cut)
    t2 = CUTS[1]
    vox = decode(VOICE)
    vox = np.pad(vox, ((0, max(0, on - len(vox))), (0, 0)))[:on] * db(VOICE_DB)
    i2 = int(round(t2 * SR))
    n2 = min(len(vox), on - i2)
    env = duck_gain(vox[:n2, 0].astype(np.float64))
    mix[i2:i2 + n2] *= env[:, None]
    place(mix, vox, t2)

    for name, idx in (("shot3", 2), ("shot5", 4), ("shot6", 5)):
        sig = decode(SFX[name])
        g = BGM_GAIN / BASE_BGM_GAIN[name]
        place(mix, sig * g, CUTS[idx])

    # no fade at 79.0: the EP continues.  only the real end fades.
    f = int(0.5 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    h = int(0.005 * SR)
    mix[:h] *= np.linspace(0, 1, h)[:, None]

    write_wav(MIX.with_suffix(".premix.wav"), mix)
    i, tp, lra = measure_i(MIX.with_suffix(".premix.wav"))
    print("premix: I %.2f LUFS  TP %.2f dBTP  LRA %.2f" % (i, tp, lra))
    gain = db(TARGET_I - i)
    mix *= gain
    peak = float(np.abs(mix).max())
    if 20 * np.log10(peak + 1e-12) > TARGET_TP:
        cut = db(20 * np.log10(peak) - TARGET_TP)
        print("limiting by %.2f dB for TP" % (20 * np.log10(cut)))
        mix *= cut
    write_wav(MIX, mix)
    i2, tp2, lra2 = measure_i(MIX)
    print("final:  I %.2f LUFS  TP %.2f dBTP  LRA %.2f" % (i2, tp2, lra2))

    # how much the approved first 79 s moved
    old = decode(RENDERS / "_shot1-6-2k-mix.wav")
    new = mix[:len(old)]
    delta = {}
    for a, b in ((0.0, 70.0), (70.0, 78.7)):
        ia, ib = int(a * SR), int(b * SR)
        ro = np.sqrt(np.mean(old[ia:ib] ** 2))
        rn = np.sqrt(np.mean(new[ia:ib] ** 2))
        delta["%.1f-%.1f" % (a, b)] = round(
            float(20 * np.log10((rn + 1e-12) / (ro + 1e-12))), 2)
    seam = mix[int(78.7 * SR):int(79.3 * SR)]
    return dict(bgm_gain=BGM_GAIN, bgm_head=BGM_HEAD, voice_db=VOICE_DB,
                duck_db=DUCK_DB, premix_i=i, premix_tp=tp, premix_lra=lra,
                gain_db=round(20 * np.log10(gain), 3),
                final_i=i2, final_tp=tp2, final_lra=lra2,
                target_i=TARGET_I, target_tp=TARGET_TP,
                first79_delta_db=delta,
                seam_rms_db=round(float(
                    20 * np.log10(np.sqrt(np.mean(seam ** 2)) + 1e-12)), 2))


def build_video():
    lst = RENDERS / "_ep-concat.txt"
    lst.write_text("file '%s'\nfile '%s'\n" % (MASTER, CODA), encoding="utf-8")
    run(["ffmpeg", "-v", "warning", "-y", "-f", "concat", "-safe", "0",
         "-i", lst, "-c", "copy", "-an", VIDEO])


def mux():
    run(["ffmpeg", "-v", "warning", "-y", "-i", VIDEO, "-i", MIX,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", OUT])
    run(["ffmpeg", "-v", "warning", "-y", "-i", OUT, "-vf", "scale=1280:720",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", PREVIEW])


def probe(path):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries",
         "stream=width,height,nb_read_frames,r_frame_rate,profile,level,pix_fmt,"
         "color_space,color_transfer,color_primaries",
         "-show_entries", "format=duration,size,bit_rate", "-of", "json",
         str(path)], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def frame(path, t, out):
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % t, "-i", str(path),
         "-frames:v", "1", "-update", "1", str(out)])
    return np.asarray(Image.open(out).convert("RGB"), dtype=np.int16)


def stills_and_contact():
    STILLS.mkdir(parents=True, exist_ok=True)
    for t in CONTACT:
        frame(OUT, t, STILLS / ("ep-%07.2f.png" % t))
    cols, rows = 4, 4
    tw, th, gap, lab = 480, 270, 10, 26
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    from PIL import ImageFont
    f = ImageFont.truetype(
        "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf", 16)
    for i, t in enumerate(CONTACT):
        im = Image.open(STILLS / ("ep-%07.2f.png" % t)).convert("RGB")
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 5), "%.2f s" % t, font=f,
               fill=(235, 225, 250))
    sheet.save(STILLS / "ep-contact.jpg", quality=92)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(audio):
    final = probe(OUT)
    prev = probe(PREVIEW)
    seams = {}
    for a, b in ((78.9, 79.0), (79.0, 79.033), (79.033, 79.1)):
        fa = frame(OUT, a, RENDERS / "_seam-a.png")
        fb = frame(OUT, b, RENDERS / "_seam-b.png")
        d = np.abs(fa - fb)
        seams["%.3f->%.3f" % (a, b)] = {
            "mae": round(float(d.mean()), 3), "max": int(d.max())}
    # stream copy proof: the first 79 s must match the approved master
    fa = frame(OUT, 41.6, RENDERS / "_first-a.png")
    fb = frame(MASTER, 41.6, RENDERS / "_first-b.png")
    d = np.abs(fa - fb)
    first79 = {"mae": round(float(d.mean()), 3), "max": int(d.max())}
    i, tp, lra = measure_i(OUT)
    return dict(
        film="elyms-ep-1440p-voice-bgm.mp4",
        duration=DUR, frames=FRAMES, fps=FPS,
        cuts_seconds=[round(t, 4) for t in CUTS],
        video=final, preview=prev,
        audio=audio, audio_measured=dict(i=i, tp=tp, lra=lra),
        seams=seams, first79_streamcopy=first79,
        sha256=sha256(OUT), bytes=OUT.stat().st_size,
        coda_frames=4350, coda_seconds=145.0,
        sources=[str(MASTER.relative_to(ROOT)), str(CODA.relative_to(ROOT))],
    )


def main():
    for p in (MASTER, CODA):
        if not p.exists():
            raise SystemExit("missing %s" % p)
    RENDERS.mkdir(parents=True, exist_ok=True)
    print("frame axis", FRAMES, "frames", DUR, "s")
    audio = build_audio()
    build_video()
    mux()
    stills_and_contact()
    v = verify(audio)
    VERIFY.write_text(json.dumps(v, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v[k] for k in
                      ("duration", "frames", "audio",
                       "audio_measured", "seams", "first79_streamcopy")},
                     indent=2))
    print(OUT)
    print(PREVIEW)
    print(VERIFY)


if __name__ == "__main__":
    main()
