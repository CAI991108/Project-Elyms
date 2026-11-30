#!/usr/bin/env python3
"""测速 + 定相位 → 八拍网格 + 点击轨（用来耳朵验收）。

方法很朴素，但对这首曲子是**准**的：先用谱通量做 onset 包络，再用梳状相关扫 BPM，
最后在 [0, 一拍) 里 2 ms 一步扫首拍相位，取「拍点上的 onset 能量」最大的那一组。

为什么不做 DP 追拍：`Here we are again` 的速度是**编程的 130.00 BPM** ——
扫 129.8 与 130.2 时得分掉到 1/8，说明是离散固定速度，不存在变速，常数周期就是正确模型。
（DP 版本在小节切分与安静段上反而会跳拍，已弃用。）

用法：
  python tools/film/beatgrid.py --audio assets/audio/xxx.mp3 --out work/film/beat
  python tools/film/beatgrid.py --audio ... --out ... --bpm 130 --offset 0.058
  python tools/film/beatgrid.py --audio ... --out ... --phase 4      # 换 downbeat 相位

输出（--out 目录，属 work/，不进 git）：
  beat.json      BPM / 首拍 / 拍点 / 八拍网格 / 健康度
  beatgrid.md    人读的段轴表（每段 2 / 4 / 8 个八拍三种切法）
  click.wav      纯点击（每拍一下，每八拍第一拍重音）
  click-mix.mp3  点击 + 原曲 —— 放它来判断对不对
"""
import argparse
import json
import os
import subprocess
import wave

import numpy as np

SR = 22050
HOP = 512
N_FFT = 2048


def load_audio(path, sr=SR):
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
         "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, dtype=np.float32)
    if len(x) == 0:
        raise SystemExit("decode failed: %s" % path)
    return x.astype(np.float64), sr


def onset_envelope(x, sr):
    n = 1 + (len(x) - N_FFT) // HOP
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    frames = x[idx] * np.hanning(N_FFT)[None, :]
    mag = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(0.0, np.diff(np.log1p(mag * 10.0), axis=0)).sum(axis=1)
    k = 32
    if len(flux) > k:
        flux = np.maximum(0.0, flux - np.convolve(flux, np.ones(k) / k, mode="same"))
    if flux.std() > 0:
        flux = flux / flux.std()
    return flux


def scan_tempo(env, fps, lo=60.0, hi=190.0):
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    ac = ac / (ac[0] + 1e-12)
    cands = []
    for bpm in np.arange(lo, hi + 0.001, 0.1):
        period = 60.0 / bpm * fps
        if period * 4 >= len(ac):
            continue
        s = sum(w * ac[int(round(period * k))]
                for k, w in ((1, 1.0), (2, 0.6), (3, 0.35), (4, 0.25))
                if int(round(period * k)) < len(ac))
        cands.append((round(float(bpm), 1), float(s)))
    cands.sort(key=lambda t: -t[1])
    return cands[0][0], cands[:5]


def scan_tempo_and_phase(env, fps, dur, lo=90.0, hi=160.0, step_bpm=0.05, step_off=0.002):
    """联合细扫 (BPM, 首拍相位)，判据 = 拍点上的 onset 能量均值。

    只看自相关的速度候选会落在平台区（这首曲子上 128.4 与 130.0 的自相关分数几乎一样），
    所以速度必须和相位一起评 —— 130.00 在这一判据下比 128.40 强 1.8 倍。
    """
    best = (-1e18, 0.0, 0.0)
    for bpm in np.arange(lo, hi + 1e-9, step_bpm):
        period = 60.0 / bpm
        n = int((dur - period) / period)
        if n < 8:
            continue
        offs = np.arange(0.0, period, step_off)
        k = np.arange(n)
        idx = np.round((offs[:, None] + k[None, :] * period) * fps).astype(int)
        np.clip(idx, 0, len(env) - 1, out=idx)
        scores = env[idx].mean(axis=1)
        j = int(np.argmax(scores))
        if scores[j] > best[0]:
            best = (float(scores[j]), float(bpm), float(offs[j]))
    return best[1], best[2], best[0]


def scan_offset(env, fps, bpm, dur, step=0.002):
    """在 [0, 一拍) 里扫首拍相位，取拍点上 onset 能量最大的一组。"""
    period = 60.0 / bpm
    best = (-1e18, 0.0)
    for off in np.arange(0.0, period, step):
        n = int((dur - off) / period)
        if n < 8:
            continue
        idx = np.round((off + np.arange(n) * period) * fps).astype(int)
        s = float(env[idx].mean())
        if s > best[0]:
            best = (s, float(off))
    return best[1], best[0]


def write_click(times, sr, dur, out_wav, unit):
    n = int(dur * sr) + sr
    buf = np.zeros(n, dtype=np.float32)
    for i, t in enumerate(times):
        s = int(t * sr)
        if s >= n:
            break
        accent = (i % unit == 0)
        run = min(int((0.06 if accent else 0.03) * sr), n - s)
        tt = np.arange(run) / sr
        envl = np.exp(-tt * (60.0 if accent else 90.0))
        buf[s:s + run] += (0.9 if accent else 0.45) * np.sin(
            2 * np.pi * (1800.0 if accent else 1100.0) * tt) * envl
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())


def mmss(t):
    m = int(t // 60)
    return "%d:%06.3f" % (m, t - m * 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--offset", type=float)
    ap.add_argument("--phase", type=int, help="downbeat 相位（0..unit-1），默认 0")
    ap.add_argument("--unit", type=int, default=8, help="一个「八拍」= 几拍")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    x, sr = load_audio(args.audio)
    dur = len(x) / sr
    env = onset_envelope(x, sr)
    fps = sr / float(HOP)

    cands = []
    if args.bpm and args.offset is not None:
        bpm, off, phase_score = args.bpm, args.offset, None
    elif args.bpm:
        bpm = args.bpm
        off, phase_score = scan_offset(env, fps, bpm, dur)
    else:
        ac_bpm, cands = scan_tempo(env, fps)
        bpm, off, phase_score = scan_tempo_and_phase(env, fps, dur)
    period = 60.0 / bpm

    n = int((dur - off) / period)
    beats = off + np.arange(n) * period
    beat_idx = np.round(beats * fps).astype(int).clip(0, len(env) - 1)
    ratio = float(env[beat_idx].mean() / env.mean())

    thirds = []
    for name, a, b in (("0-25%", 0, dur * .25), ("25-50%", dur * .25, dur * .5),
                       ("50-75%", dur * .5, dur * .75), ("75-100%", dur * .75, dur)):
        m = (beats >= a) & (beats < b)
        thirds.append({"range": name, "beats": int(m.sum()),
                       "mean_env": round(float(env[beat_idx[m]].mean()), 3) if m.sum() else 0.0})

    phase = args.phase or 0
    unit_sec = beats[phase::args.unit]
    diffs = np.diff(unit_sec)

    data = {
        "audio": os.path.basename(args.audio),
        "duration_sec": round(dur, 3),
        "bpm": round(bpm, 2),
        "beat_sec": round(period, 4),
        "first_beat_sec": round(off, 4),
        "beats": int(n),
        "beat_strength_ratio": round(ratio, 2),
        "quarter_strength": thirds,
        "tempo_candidates": [{"bpm": b, "score": round(s, 4)} for b, s in cands],
        "unit_beats": args.unit,
        "unit_sec_mean": round(float(diffs.mean()), 4) if len(diffs) else None,
        "unit_sec_p95_dev": round(float(np.percentile(np.abs(diffs - diffs.mean()), 95)), 4) if len(diffs) else None,
        "downbeat_phase": phase,
        "units": [round(float(t), 3) for t in unit_sec],
        "manual_override": bool(args.bpm or args.offset is not None),
    }
    with open(os.path.join(args.out, "beat.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    L = ["# 八拍网格（%s）\n" % data["audio"], ""]
    L.append("- **%.2f BPM** · 一拍 %.4f s · 首拍 **%.4f s** · 全曲 %.3f s / %d 拍" %
             (bpm, period, off, dur, n))
    L.append("- 拍点/基线 onset 能量比 = **%.2f×**（越大越贴）" % ratio)
    if phase_score is not None:
        L.append("- 首拍相位得分 %.4f" % phase_score)
    if cands:
        L.append("- 自相关粗筛（仅参考，判据用的是拍点能量）：%s" %
                 " · ".join("%.1f(%.3f)" % (b, s) for b, s in cands))
    L.append("- 能量分布：%s" % " · ".join("%s %d拍 %.2f" % (t["range"], t["beats"], t["mean_env"]) for t in thirds))
    L.append("- **一个「八拍」= %d 拍 = %.4f s**；downbeat 相位 %d" % (args.unit, data["unit_sec_mean"], phase))
    L.append("")
    for k in (2, 4, 8):
        cnt = int(len(unit_sec) // k)
        L.append("## 每段 %d 个八拍（%.3f s，全曲 %d 段）\n" % (k, k * data["unit_sec_mean"], cnt))
        L.append("| 段 | 起 (s) | 止 (s) | 起 | 止 |")
        L.append("| --- | --- | --- | --- | --- |")
        for i in range(cnt):
            a = unit_sec[i * k]
            b = unit_sec[(i + 1) * k] if (i + 1) * k < len(unit_sec) else dur
            L.append("| %d | %.3f | %.3f | %s | %s |" % (i + 1, a, b, mmss(a), mmss(b)))
        L.append("")
    with open(os.path.join(args.out, "beatgrid.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))

    click = os.path.join(args.out, "click.wav")
    write_click(beats, sr, dur, click, args.unit)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.audio, "-i", click,
                    "-filter_complex",
                    "[1:a]volume=0.5[c];[0:a][c]amix=inputs=2:duration=first:dropout_transition=0",
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(args.out, "click-mix.mp3")], check=True)

    print("%.2f BPM | 首拍 %.4f s | 八拍 %.4fs | %d 拍 / %d 段 | 强度比 %.2fx"
          % (bpm, off, data["unit_sec_mean"], n, len(unit_sec), ratio))
    print("  %s" % os.path.join(args.out, "beatgrid.md"))
    print("  %s" % os.path.join(args.out, "click-mix.mp3"))


if __name__ == "__main__":
    main()
