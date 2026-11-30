#!/usr/bin/env python3
"""Assemble the full v0.0.2 2K film (shot 1-6) with one continuous BGM (#40).

Picture
  six native 2560x1440 masters -> one H.264 High L5.1 encode (CRF 16).
  shot5 is trimmed to 456 frames: shot6 f0 is shot5 f456 (the 2K handoff),
  so the film plays that frame once, exactly like the approved 1080 cut.
  frame axis: 584 + 208 + 457 + 443 + 456 + 222 = 2370 f = 79.000 s
  cuts: 19.4667 / 26.4000 / 41.6333 / 56.4000 / 71.6000

Sound (#40: base = silent + SFX/voice; BGM laid once here)
  * BGM is the full source track, laid once from 0.010 s (the 1080 cut's
    shot6 alignment: film 71.600 <-> source 71.610), gain 0.832 (-1.6 dB),
    i.e. the level the shot bases were cut at (-16 LUFS).
  * shot2 voice, shot3 SFX, shot5 SFX, shot6 SFX are placed at their shot
    offsets, each compensated for the base's BGM gain so the designed
    balance is preserved.  shot1 / shot4 have no SFX/voice stems (recorded
    in the delivery note; #40 todo).
  * the shot2 voice ducks the BGM by up to 6 dB (20 ms attack / 300 ms
    release), the same idea as the old shot2 mix.
  * final gain to -14.5 LUFS integrated, true peak <= -1.5 dBTP, 250 ms tail
    fade.  No per-shot loudnorm anywhere.

Outputs (work/film, local):
  renders/elyms-shot1-6-1440p-voice-bgm.mp4
  renders/elyms-shot1-6-720p-preview.mp4
  stills/elyms-shot1-6-2k-contact.jpg + f-*.png
  renders/_shot1-6-2k-mix.wav, _shot1-6-2k-video.mp4, verify.json
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
FPS = 30

SHOTS = [
    ("shot1", ROOT / "work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4", 584),
    ("shot2", ROOT / "work/shot2/renders/shot2-first-contact-1440p-silent.mp4", 208),
    ("shot3", ROOT / "work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4", 457),
    ("shot4", ROOT / "work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4", 443),
    ("shot5", ROOT / "work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4", 456),
    ("shot6", ROOT / "work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4", 222),
]
FRAMES = sum(n for _, _, n in SHOTS)          # 2370
DUR = FRAMES / FPS                            # 79.000
CUTS = [0]
for _, _, n in SHOTS:
    CUTS.append(CUTS[-1] + n)
CUT_T = [c / FPS for c in CUTS]

SRC = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
VOICE = ROOT / "work/shot2/renders/shot2-first-contact-1440p-voice.mp4"
SFX = {
    "shot3": ROOT / "work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-sfx.wav",
    "shot5": ROOT / "work/shot5/sfx/shot5-sfx.wav",
    "shot6": ROOT / "work/shot6/sfx/shot6-sfx.wav",
}
# BGM gain used by the bases and the gain measured in each base's BGM slice.
BGM_GAIN = 0.832
BASE_BGM_GAIN = {"shot3": 0.906, "shot5": 0.861, "shot6": 1.000}
BGM_HEAD = 0.010                              # source seconds at film t=0
VOICE_DB = 2.0
DUCK_DB = -6.0
TARGET_I = -14.5
TARGET_TP = -1.5

RENDERS = ROOT / "work/film/renders"
STILLS = ROOT / "work/film/stills"
VIDEO = RENDERS / "_shot1-6-2k-video.mp4"
PREMIX = RENDERS / "_shot1-6-2k-premix.wav"
MIX = RENDERS / "_shot1-6-2k-mix.wav"
OUT = RENDERS / "elyms-shot1-6-1440p-voice-bgm.mp4"
PREVIEW = RENDERS / "elyms-shot1-6-720p-preview.mp4"
VERIFY = RENDERS / "verify-2k.json"

CONTACT = [0.5, 10.0, 19.4, 19.5, 26.35, 26.4, 41.6, 41.7,
           56.35, 56.4, 71.55, 71.62, 73.5, 75.7, 77.5, 78.9]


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
    """-6 dB under the voice: 5 ms blocks, fast attack, 300 ms release."""
    block = 240
    n = len(vox) // block
    rms = np.sqrt((vox[:n * block].reshape(n, block) ** 2).mean(axis=1) + 1e-12)
    level = 20 * np.log10(rms + 1e-9)
    target = 1.0 + (db(DUCK_DB) - 1.0) * np.clip((level + 38.0) / 18.0, 0, 1)
    smooth = np.empty(n)
    prev = 1.0
    a_att, a_rel = 0.35, 0.02
    for i, v in enumerate(target):
        a = a_att if v < prev else a_rel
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

    # shot2 voice (+2 dB), and the BGM duck around it.  Duck the BGM first:
    # applying the envelope after placing the voice would compress the voice
    # with its own envelope (bug found in the first v0.0.2 mix).
    t2 = CUT_T[1]
    vox = decode(VOICE)
    vox = np.pad(vox, ((0, max(0, on - len(vox))), (0, 0)))[:on] * db(VOICE_DB)
    i2 = int(round(t2 * SR))
    n2 = min(len(vox), on - i2)
    env = duck_gain(vox[:n2, 0].astype(np.float64))
    mix[i2:i2 + n2] *= env[:, None]
    place(mix, vox, t2)

    # SFX stems, gain-compensated against the BGM level they were cut with
    for name in ("shot3", "shot5", "shot6"):
        idx = [s[0] for s in SHOTS].index(name)
        at = CUT_T[idx]
        sig = decode(SFX[name])
        g = BGM_GAIN / BASE_BGM_GAIN[name]
        place(mix, sig * g, at)

    # 250 ms tail fade, 5 ms head fade
    f = int(0.25 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    h = int(0.005 * SR)
    mix[:h] *= np.linspace(0, 1, h)[:, None]

    write_wav(PREMIX, mix)
    i, tp, lra = measure_i(PREMIX)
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
    return dict(bgm_gain=BGM_GAIN, bgm_head=BGM_HEAD, voice_db=VOICE_DB,
                duck_db=DUCK_DB, premix_i=i, premix_tp=tp, premix_lra=lra,
                gain_db=round(20 * np.log10(gain), 3),
                final_i=i2, final_tp=tp2, final_lra=lra2,
                target_i=TARGET_I, target_tp=TARGET_TP)


def build_video():
    args = []
    for _, p, _ in SHOTS:
        args += ["-i", str(p)]
    graph = []
    for i, (name, _, n) in enumerate(SHOTS):
        trim = "trim=end_frame=%d," % n if name == "shot5" else ""
        graph.append("[%d:v]%ssetpts=PTS-STARTPTS,setsar=1,fps=30,"
                     "format=yuv420p[v%d]" % (i, trim, i))
    graph.append("[v0][v1][v2][v3][v4][v5]concat=n=6:v=1:a=0[v]")
    run(["ffmpeg", "-v", "warning", "-y", *args, "-filter_complex",
         ";".join(graph), "-map", "[v]", "-an", "-c:v", "libx264",
         "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
         "-profile:v", "high", "-level", "5.1", "-movflags", "+faststart",
         VIDEO])


def probe(path):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries",
         "stream=width,height,nb_read_frames,r_frame_rate,profile,level,pix_fmt",
         "-show_entries", "format=duration,size,bit_rate", "-of", "json",
         str(path)], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def seam_report():
    from PIL import Image
    tmp = RENDERS / "_seam.png"
    out = {}
    for a, b in zip(SHOTS, SHOTS[1:]):
        def frame(path, n):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path),
                            "-vf", "select=eq(n\\,%d)" % n, "-frames:v", "1",
                            str(tmp)], check=True)
            return np.asarray(Image.open(tmp).convert("RGB"), dtype=np.int16)
        fa = frame(a[1], a[2] - 1)
        fb = frame(b[1], 0)
        d = np.abs(fa - fb)
        out["%s->%s" % (a[0], b[0])] = {
            "mae": round(float(d.mean()), 3), "max": int(d.max()),
            "pct_gt8": round(float((d.max(axis=2) > 8).mean() * 100), 2)}
    tmp.unlink(missing_ok=True)
    return out


def stills_and_contact():
    STILLS.mkdir(parents=True, exist_ok=True)
    for t in CONTACT:
        run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", OUT,
             "-frames:v", "1", STILLS / ("2k-f-%.2f.png" % t)])
    from PIL import Image, ImageDraw
    import sys
    sys.path.insert(0, str(ROOT / "tools/shot4"))
    import prototype_stack as ps
    tw, th, gap, label = 384, 216, 10, 22
    cols = 4
    rows = (len(CONTACT) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(CONTACT):
        im = Image.open(STILLS / ("2k-f-%.2f.png" % t)).convert("RGB")
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), "%.2f s" % t,
               font=ps.font(14, True), fill=(235, 225, 250))
    out = STILLS / "elyms-shot1-6-2k-contact.jpg"
    sheet.save(out, quality=92)
    print(out)


def main():
    for name, p, n in SHOTS:
        if not p.exists():
            raise SystemExit("missing %s: %s" % (name, p))
    RENDERS.mkdir(parents=True, exist_ok=True)
    print("frame axis", FRAMES, "frames", DUR, "s", "cuts", CUT_T)
    build_video()
    audio = build_audio()
    run(["ffmpeg", "-v", "warning", "-y", "-i", VIDEO, "-i", MIX,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", OUT])
    run(["ffmpeg", "-v", "warning", "-y", "-i", OUT, "-vf", "scale=1280:720",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", PREVIEW])
    stills_and_contact()
    verify = dict(
        film="elyms-shot1-6-1440p-voice-bgm.mp4",
        duration=DUR, frames=FRAMES, fps=FPS,
        cuts_seconds=[round(t, 4) for t in CUT_T],
        video=probe(OUT), preview=probe(PREVIEW), audio=audio,
        seams=seam_report(),
        sources=[{"name": n, "file": str(p.relative_to(ROOT)), "frames": f}
                 for n, p, f in SHOTS],
    )
    VERIFY.write_text(json.dumps(verify, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: verify[k] for k in
                      ("duration", "frames", "cuts_seconds", "audio")},
                     indent=2))
    print(OUT)
    print(PREVIEW)
    print(VERIFY)


if __name__ == "__main__":
    main()
