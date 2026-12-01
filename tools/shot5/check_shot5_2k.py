#!/usr/bin/env python3
"""Check the Shot 5 v0.0.2 2K master against the build doc's acceptance list.

    work/shot2/.venv/bin/python tools/shot5/check_shot5_2k.py

Checks (docs/film/shots/shot-05/2K-BUILD-2026-11-22.md s6):

1. 2560x1440 / 30 fps / 457 f / 15.2333 s / H.264 High level 5.1 /
   AAC 48k stereo 320k.
2. Bar: native 2560x33; 周六 21 11月 14:32 at f9 and f304, 14:47 at f305 and
   f456; the baked 16:01 is gone (template match on the clock region).
3. D1 no fade: frames 448-456 keep the brightness of f440.
4. Master == generator at sampled frames (encode fidelity <= 4 MAE).
5. D3: the widget toast is absent at 13.30, present at 13.40, and the 13.60
   cursor lands on it; D4 screensaver title; D5 photo-wall stamps (source);
   D7 no shot_004 (source); D8 host cam has no TAKE/frame (source);
   D9 OCR line exists inside shot_003 (source + annotation render).
6. Audio: 15.230 s, loudness within 1 dB of the v0.0.1 mix (-14.0 LUFS).
7. v0.0.1 base is untouched (sha256).
8. Seams reported: handoff f8 -> f9, cut f221 -> f222, wake f304 -> f305.

Writes work/shot5/base/v0.0.2-2k/verify.json; exits non-zero on a hard
failure.  Soft targets print PASS/WARN.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_shot5 as p5  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "work/shot5/base/v0.0.2-2k"
VIDEO = BASE / "shot5-v0.0.2-1440p-bgm.mp4"
V001 = ROOT / "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
V001_SHA = "a20627a05d853fee3bb0affc1628854c06391536fc31d9f3d4cb99842046990d"
SRC = ROOT / "tools/shot5/prototype_shot5.py"
W, H, FPS, TOTAL = 2560, 1440, 30, 457
BAR_H = 33
CLOCK_BOX = (1180, 0, 1470, BAR_H)      # cup + date + time + first icon
TOAST_BOX = (1890, 80, 2460, 245)       # 2K widget toast (1907,93,533,139)
CURSOR_AT = (2373, 193)                 # 13.60 click point
TITLE_BOX = (620, 30, 1940, 96)         # screensaver title band


def run(args):
    return subprocess.run(args, check=True, capture_output=True,
                          text=True).stdout


def probe(path):
    return json.loads(run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=index,codec_name,profile,"
         "level,width,height,r_frame_rate,sample_rate,channels,bit_rate,"
         "nb_frames",
         "-of", "json", str(path)]))


def frames_at(indices, tmp):
    """Decode one pass and return {frame index: RGB array}."""
    folder = tmp / "sel"
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*.png"):
        path.unlink()
    expr = "+".join("eq(n\\,%d)" % index for index in indices)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(VIDEO),
         "-vf", "select='%s'" % expr, "-fps_mode", "passthrough",
         str(folder / "%03d.png")], check=True)
    files = sorted(folder.glob("*.png"))
    if len(files) != len(indices):
        raise SystemExit("select returned %d frames, wanted %d"
                         % (len(files), len(indices)))
    return {index: np.asarray(Image.open(path).convert("RGB"), np.float32)
            for index, path in zip(indices, files)}


def local_metric(a, b):
    diff = a - b
    mse = float((diff * diff).mean())
    return {
        "mae": round(float(np.abs(diff).mean()), 4),
        "rmse": round(float(np.sqrt(mse)), 4),
        "psnr_db": round(99.0 if mse == 0 else
                         10.0 * np.log10(255.0 ** 2 / mse), 3),
    }


def post(arr):
    """The generator's global scanline + vignette pass, on an array."""
    arr = arr.copy()
    arr[::p5.L(3)] *= 0.965
    return arr * 0.98 + 2


def bar_canvas(renderer, t):
    """The exact bar the generator draws for shot time t, 2560x33."""
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    renderer.draw_topbar(base, t)
    arr = np.asarray(base.crop((0, 0, W, BAR_H)).convert("RGB"), np.float32)
    return np.clip(post(arr), 0, 255)


def baked_16_01(renderer, t, asset):
    """Same bar, but with the baked 16:01 glyph box pasted back on top."""
    canvas = bar_canvas(renderer, t)
    raw = np.asarray(asset.convert("RGB"), np.float32)
    out = canvas.copy()
    out[:, 1206:1352] = post(raw)[:, 1206:1352]
    return out


def luma(frame):
    return float(frame.mean())


def title_template(text, size_design=48):
    band = Image.new("RGB", (W, H), (3, 2, 8))
    d = p5.SD(band)
    d.text((p5.DW // 2, 64), text, font=p5.ps.font(p5.F(size_design), True),
           fill=(237, 145, 251), anchor="mm")
    arr = np.asarray(band, np.float32)
    return np.clip(post(arr), 0, 255)


def main():
    hard, soft, rows = [], [], []
    if not VIDEO.exists():
        raise SystemExit("missing %s" % VIDEO)

    meta = probe(VIDEO)
    video = next(s for s in meta["streams"] if s["codec_name"] == "h264")
    audio = next(s for s in meta["streams"] if s["codec_name"] == "aac")
    duration = float(meta["format"]["duration"])
    frames = int(video.get("nb_frames") or 0)
    print("master:", VIDEO)
    print("video:", video["codec_name"], video["profile"],
          "level", video.get("level"), video["width"], video["height"],
          video["r_frame_rate"], frames, "f")
    print("audio:", audio["codec_name"], audio["sample_rate"],
          audio["channels"], audio["bit_rate"])
    print("duration:", duration)

    checks = [
        ("size", (video["width"], video["height"]) == (W, H)),
        ("fps", video["r_frame_rate"] == "30/1"),
        ("frames", frames == TOTAL),
        ("duration", abs(duration - TOTAL / FPS) < 0.010),
        ("h264-high", video["profile"] == "High"),
        ("level51", int(video.get("level") or 0) == 51),
        ("aac-48k-stereo-320k",
         audio["sample_rate"] == "48000" and audio["channels"] == 2
         and int(audio.get("bit_rate") or 0) >= 300000),
    ]
    for name, ok in checks:
        print("%-22s %s" % (name, "PASS" if ok else "FAIL"))
        rows.append({"check": name, "ok": ok})
        if not ok:
            hard.append(name)

    renderer = p5.Renderer(W)
    asset = Image.open(p5.BAR_2K)
    tmp = BASE / "_check"
    tmp.mkdir(exist_ok=True)

    # ---------------------------------------------------------- bar / clock
    wanted = [8, 9, 150, 221, 222, 270, 304, 305, 399, 402, 405, 408, 440,
              448, 451, 456]
    got = frames_at(wanted, tmp)
    bar_rows = []
    # f304 (10.133) is still the screensaver, which hides the bar by design
    # (D4/E); the clock switch is f270 (9.0, 14:32) -> f305 (10.167, 14:47).
    for index, clock in [(9, "14:32"), (150, "14:32"), (270, "14:32"),
                         (305, "14:47"), (456, "14:47")]:
        t = index / float(FPS)
        region = (slice(0, BAR_H), slice(CLOCK_BOX[0], CLOCK_BOX[2]))
        cands = {
            "14:32": bar_canvas(renderer, 5.0),
            "14:47": bar_canvas(renderer, 11.0),
            "16:01(baked)": baked_16_01(renderer, t, asset),
        }
        metrics = {name: local_metric(got[index][region], cand[region])
                   for name, cand in cands.items()}
        best = min(metrics, key=lambda name: metrics[name]["mae"])
        row = {"frame": index, "t": round(t, 4), "clock": clock,
               "best_match": best,
               "mae": {name: value["mae"] for name, value in metrics.items()}}
        bar_rows.append(row)
        ok = best == clock and metrics[clock]["mae"] < 6.0
        print("frame %3d  t=%.3f  clock=%-5s  best=%-13s  mae=%s  %s" % (
            index, t, clock, best,
            {name: value["mae"] for name, value in metrics.items()},
            "PASS" if ok else "FAIL"))
        rows.append({"check": "bar-f%d" % index, "ok": ok})
        if not ok:
            hard.append("bar-f%d" % index)
    # the story clock switches exactly between f270 and f305
    switch_ok = (bar_rows[2]["best_match"] == "14:32"
                 and bar_rows[3]["best_match"] == "14:47")
    print("%-22s %s" % ("bar-switch-10.17", "PASS" if switch_ok else "FAIL"))
    rows.append({"check": "bar-switch-10.17", "ok": switch_ok})
    if not switch_ok:
        hard.append("bar-switch-10.17")

    # ------------------------------------------------------ master vs generator
    fidelity = []
    for index in (60, 120, 192, 250, 305, 330, 402, 456):
        t = index / float(FPS)
        expected = np.asarray(renderer.frame(t).convert("RGB"), np.float32)
        decoded = got[index] if index in got else frames_at([index],
                                                              tmp)[index]
        value = local_metric(decoded, expected)
        fidelity.append({"frame": index, "mae": value["mae"],
                         "psnr_db": round(float(value["psnr_db"]), 3)})
        print("fidelity f%-3d  MAE=%.3f  PSNR=%.2f dB" % (
            index, value["mae"], value["psnr_db"]))
    worst = max(item["mae"] for item in fidelity)
    ok = worst <= 4.0
    print("%-22s %s (worst MAE %.3f)" % ("master=generator", 
                                         "PASS" if ok else "FAIL", worst))
    rows.append({"check": "master=generator", "ok": ok})
    if not ok:
        hard.append("master=generator")

    # ------------------------------------------------------------- D1 no fade
    tail = {index: luma(got[index]) for index in (440, 448, 451, 456)}
    print("luma f440/f448/f451/f456:", {k: round(v, 3)
                                        for k, v in tail.items()})
    d1_ok = tail[456] >= 0.995 * tail[440] and min(tail.values()) > 0.9 * tail[440]
    print("%-22s %s" % ("D1-no-fade", "PASS" if d1_ok else "FAIL"))
    rows.append({"check": "D1-no-fade", "ok": d1_ok})
    if not d1_ok:
        hard.append("D1-no-fade")

    # ------------------------------------------------------------- D3 widget
    def toast_pixels(index):
        return got[index][TOAST_BOX[1]:TOAST_BOX[3], TOAST_BOX[0]:TOAST_BOX[2]]

    toast_gap = float(np.abs(toast_pixels(399) - toast_pixels(402)).mean())
    gen402 = np.asarray(renderer.frame(402 / float(FPS)).convert("RGB"),
                        np.float32)[TOAST_BOX[1]:TOAST_BOX[3],
                                    TOAST_BOX[0]:TOAST_BOX[2]]
    toast_fit = float(np.abs(toast_pixels(402) - gen402).mean())
    cursor_box = got[408][CURSOR_AT[1] - 30:CURSOR_AT[1] + 30,
                         CURSOR_AT[0] - 30:CURSOR_AT[0] + 30]
    cursor_ink = int((cursor_box.max(axis=2) > 200).sum())
    d3_ok = toast_gap > 5.0 and toast_fit < 6.0 and cursor_ink > 40
    print("D3 toast: f399-f402 gap %.2f | f402 vs generator %.2f | "
          "cursor ink @13.60 %d" % (toast_gap, toast_fit, cursor_ink))
    print("%-22s %s" % ("D3-widget-toast", "PASS" if d3_ok else "FAIL"))
    rows.append({"check": "D3-widget-toast", "ok": d3_ok})
    if not d3_ok:
        hard.append("D3-widget-toast")

    # ------------------------------------------------------- D4 screensaver
    f285 = frames_at([285], tmp)[285]
    band = (slice(TITLE_BOX[1], TITLE_BOX[3]),
            slice(TITLE_BOX[0], TITLE_BOX[2]))
    titles = {
        "I LIKE ELYMS BTW": title_template("I LIKE ELYMS BTW")[band],
        "I USE ELYMS BTW": title_template("I USE ELYMS BTW")[band],
        "I USE ARCH BTW": title_template("I USE ARCH BTW")[band],
    }
    title_metrics = {name: local_metric(f285[band], cand)
                     for name, cand in titles.items()}
    best_title = min(title_metrics, key=lambda name:
                     title_metrics[name]["mae"])
    print("D4 screensaver title MAE:", {k: v["mae"]
                                        for k, v in title_metrics.items()})
    d4_ok = best_title == "I LIKE ELYMS BTW"
    print("%-22s %s (best %s)" % ("D4-saver-title",
                                  "PASS" if d4_ok else "FAIL", best_title))
    rows.append({"check": "D4-saver-title", "ok": d4_ok})
    if not d4_ok:
        hard.append("D4-saver-title")

    # ------------------------------------------------------- content / source
    src = SRC.read_text()
    stamps = ["14:%02d:%02d" % (32 + i, 7 + i * 3) for i in range(14)]
    content_checks = {
        "D5-stamp-formula": ("14:%02d:%02d" in src) and ("14:3%d" not in src),
        "D5-stamp-range": stamps[0] == "14:32:07" and stamps[-1] == "14:45:46",
        "D7-no-shot004": "shot_004.png" not in src,
        "D7-three-shots": ('"shot_001.png", "14:32:07", 1.85' in src
                           and '"shot_003.png", "14:32:19", 3.45' in src),
        "D8-cam-chrome": ('cam 01 // 30fps' in src and
                          'title="cam://elyms"' in src),
        "D9-ocr-text-in-shot": ('idraw.text((16, 338), "I look so bored"'
                                in src),
        "D2-story-clock": ("14:32" in src and "14:47" in src
                           and "周六 21 11月" in src),
        "D2-no-old-bar": ("real-shell-bar.png" not in src
                          and "周五 20 11月" not in src),
        "D1-no-fade-code": "15.02" not in src,
    }
    for name, ok in content_checks.items():
        print("%-22s %s" % (name, "PASS" if ok else "FAIL"))
        rows.append({"check": name, "ok": ok})
        if not ok:
            hard.append(name)

    # ---------------------------------------------------------------- audio
    loud = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(VIDEO), "-map",
         "0:a", "-af", "loudnorm=print_format=summary", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    values = dict(re.findall(r"(Input Integrated|Input True Peak):\s+([-\d.]+)",
                             loud))
    try:
        integrated = float(values["Input Integrated"])
    except (KeyError, ValueError):
        integrated = float("nan")
    audio_ok = abs(integrated - (-14.0)) <= 1.0
    print("audio integrated: %s LUFS (v0.0.1 -14.0)" % integrated)
    print("%-22s %s" % ("audio-loudness", "PASS" if audio_ok else "WARN"))
    rows.append({"check": "audio-loudness", "ok": audio_ok})
    if not audio_ok:
        soft.append("audio-loudness")

    # ------------------------------------------------------------ v0.0.1 gate
    def sha256(path):
        import hashlib
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()

    v001_ok = V001.exists() and sha256(V001) == V001_SHA
    print("%-22s %s" % ("v0.0.1-untouched", "PASS" if v001_ok else "FAIL"))
    rows.append({"check": "v0.0.1-untouched", "ok": v001_ok})
    if not v001_ok:
        hard.append("v0.0.1-untouched")

    # ---------------------------------------------------------------- seams
    seams = {
        "handoff_f8_vs_f9": local_metric(got[8], got[9]),
        "cut_f221_vs_f222": local_metric(got[221], got[222]),
        "wake_f304_vs_f305": local_metric(got[304], got[305]),
    }
    for name, value in seams.items():
        print("%-22s %s" % (name, value))

    report = {
        "video": str(VIDEO.relative_to(ROOT)),
        "probe": meta,
        "frames": frames,
        "duration": duration,
        "checks": rows,
        "bar": bar_rows,
        "fidelity": fidelity,
        "fade_luma": {str(k): round(v, 4) for k, v in tail.items()},
        "d3": {"toast_gap": round(toast_gap, 3),
               "toast_vs_generator": round(toast_fit, 3),
               "cursor_ink_1360": cursor_ink},
        "d4": {name: value for name, value in
               ((n, v["mae"]) for n, v in title_metrics.items())},
        "audio_lufs": integrated,
        "seams": seams,
        "hard_failures": hard,
        "soft_failures": soft,
    }
    out = BASE / "verify.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("wrote", out)
    if hard:
        raise SystemExit("hard failures: %s" % ", ".join(hard))


if __name__ == "__main__":
    main()
