#!/usr/bin/env python3
"""把「大致在这附近」的切点，落到真正的**乐句/气口**上。

判据不再只看结构新颖度 —— 歌词与情绪的分界通常落在：
  1. **气口**（人声能量的局部低谷：换气、句尾）；
  2. 气口之后的**乐句起点**（人声能量重新抬起的拍点）；
  3. 次要证据：结构新颖度、onset 强度。

同时**强约束距离**：发起人给的时间是听着定的，吸附只允许在 ±WINDOW 内微调，
不会被远处一个强 onset 拽走（上一版就是这个毛病）。

人声活动曲线 = 250–4000 Hz 的能量 × 音调性（用谱平坦度的补数），再平滑。
听不到音频，所以音节对齐只能到「气口/乐句起点」；具体歌词由发起人确认。

用法：
  python tools/film/find_cuts.py --audio assets/audio/xxx.mp3 --out work/film/cuts \
      --targets 19.5,26.5,41.5,...
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import structure as st  # noqa: E402


def mmss(t):
    m = int(t // 60)
    return "%d:%05.2f" % (m, t - m * 60)


def vocal_curve(mag, sr):
    freqs = np.fft.rfftfreq(st.N_FFT, 1.0 / sr)
    band = (freqs >= 250) & (freqs <= 4000)
    m = mag[:, band] + 1e-9
    # 谱平坦度：几何均值 / 算术均值；越小越「有音高」，越像人声
    g = np.exp(np.log(m).mean(axis=1))
    a = m.mean(axis=1)
    flat = g / (a + 1e-9)
    tone = np.clip(1.0 - flat, 0, 1)
    energy = np.log1p(m.sum(axis=1))
    e = (energy - energy.min()) / (np.ptp(energy) + 1e-9)
    v = tone * (0.35 + 0.65 * e)
    k = 5
    v = np.convolve(v, np.ones(k) / k, mode="same")
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--targets", required=True)
    ap.add_argument("--bpm", type=float, default=130.0)
    ap.add_argument("--offset", type=float, default=0.07)
    ap.add_argument("--window", type=float, default=1.2)
    ap.add_argument("--w-dist", type=float, default=2.0)
    ap.add_argument("--w-vocal", type=float, default=2.0)
    ap.add_argument("--w-nov", type=float, default=0.6)
    ap.add_argument("--w-onset", type=float, default=0.6)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    x, sr = st.load_audio(args.audio)
    dur = len(x) / sr
    fps = st.HOP / float(sr)
    mag = st.stft_mag(x)
    bands = st.band_features(mag, sr)
    agg, step = st.aggregate(bands, fps)
    win_sec = step * fps
    nov = st.novelty_from_ssm(agg, fps, step)
    flux = np.maximum(0, np.diff(np.log1p(mag * 10), axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    voc = vocal_curve(mag, sr)
    vdiff = np.diff(voc, prepend=voc[0])          # 乐句起点 = 上升沿

    def at(arr, t, i=None):
        idx = int(round(t / (fps if i is None else i)))
        return float(arr[max(0, min(idx, len(arr) - 1))])

    nov_s = np.percentile(np.abs(nov), 95) + 1e-9
    on_s = np.percentile(flux, 95) + 1e-9
    vd_s = np.percentile(np.abs(vdiff), 95) + 1e-9
    voc_s = np.percentile(voc, 95) + 1e-9

    period = 60.0 / args.bpm
    targets = [float(t) for t in args.targets.split(",") if t.strip()]
    rows, picks = [], []
    for t in targets:
        lo, hi = max(0.3, t - args.window), min(dur - 0.3, t + args.window)
        k0 = int(np.ceil((lo - args.offset) / period))
        k1 = int(np.floor((hi - args.offset) / period))
        cand = []
        for k in range(k0, k1 + 1):
            bt = args.offset + k * period
            if not (lo <= bt <= hi):
                continue
            dist = abs(bt - t) / args.window
            s = (-args.w_dist * dist
                 + args.w_vocal * 0.7 * at(vdiff, bt) / vd_s
                 + args.w_vocal * 0.3 * at(voc, bt) / voc_s
                 + args.w_nov * at(nov, bt) / nov_s
                 + args.w_onset * at(flux, bt) / on_s)
            cand.append({"t": round(bt, 3), "beat": k, "score": round(s, 4),
                         "d_dist": round(dist, 3),
                         "v_rise": round(at(vdiff, bt) / vd_s, 2),
                         "v_level": round(at(voc, bt) / voc_s, 2),
                         "nov": round(at(nov, bt) / nov_s, 2),
                         "onset": round(at(flux, bt) / on_s, 2)})
        cand.sort(key=lambda c: -c["score"])
        if not cand:
            rows.append({"target": t, "pick": None, "candidates": []})
            continue
        rows.append({"target": t, "pick": cand[0], "candidates": cand[:4]})
        picks.append(cand[0]["t"])

    # 气口：人声能量的局部低谷（离每个 target 最近的）
    gaps = []
    for t in targets:
        lo, hi = max(0.3, t - args.window), min(dur - 0.3, t + args.window)
        i0, i1 = int(lo / fps), int(hi / fps)
        if i1 > i0:
            j = int(np.argmin(voc[i0:i1])) + i0
            gaps.append(round(j * fps, 2))

    L = ["# 切点吸附到「气口 / 乐句起点」（%s）\n" % os.path.basename(args.audio), ""]
    L.append("- 拍网格 %.2f BPM / 首拍 %.3f s；只在 **±%.1f s** 内挪" % (args.bpm, args.offset, args.window))
    L.append("- 判据权重：距离 %.1f · 乐句起点 %.1f · 新颖度 %.1f · onset %.1f"
             % (args.w_dist, args.w_vocal, args.w_nov, args.w_onset))
    L.append("- 人声活动 = 250–4000 Hz 能量 × 音调性（谱平坦度补数）；「乐句起点」= 它的上升沿")
    L.append("")
    L.append("| # | 你给的 | 吸附到 | 偏差 | 乐句起点 | 人声电平 | 新颖度 | onset |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, r in enumerate(rows, 1):
        if r["pick"] is None:
            L.append("| %d | %.2f | — | — | — | — | — | — |" % (i, r["target"]))
            continue
        p = r["pick"]
        L.append("| %d | %.2f | **%.3f** | %+.3f | %.2f | %.2f | %.2f | %.2f |"
                 % (i, r["target"], p["t"], p["t"] - r["target"], p["v_rise"],
                    p["v_level"], p["nov"], p["onset"]))
    L.append("")
    L.append("## 附近的气口（人声能量最低点）\n")
    L.append("| # | 气口时间 |")
    L.append("| --- | --- |")
    for i, g in enumerate(gaps, 1):
        L.append("| %d | %s |" % (i, mmss(g)))
    L.append("")
    secs = sorted(set([0.0] + [round(p, 2) for p in picks] + [round(dur, 2)]))
    L.append("## 按吸附结果切出的段\n")
    L.append("| 段 | 起 | 止 | 时长 |")
    L.append("| --- | --- | --- | --- |")
    for i in range(len(secs) - 1):
        L.append("| %d | %s | %s | %.2f |" % (i + 1, mmss(secs[i]), mmss(secs[i + 1]),
                                              secs[i + 1] - secs[i]))
    L.append("")
    with open(os.path.join(args.out, "cuts.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    with open(os.path.join(args.out, "cuts.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"audio": os.path.basename(args.audio), "bpm": args.bpm,
                   "offset": args.offset, "window": args.window,
                   "sections": secs, "gaps": gaps, "rows": rows},
                  f, ensure_ascii=False, indent=2)
        f.write("\n")

    beeps = os.path.join(args.out, "_b.wav")
    st.write_beeps(picks, sr, dur, beeps)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.audio, "-i", beeps,
                    "-filter_complex",
                    "[1:a]volume=0.6[c];[0:a][c]amix=inputs=2:duration=first:dropout_transition=0",
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(args.out, "cut-mix.mp3")], check=True)
    os.remove(beeps)

    print("%d 点 → %d 段" % (len(picks), len(secs) - 1))
    print("  " + ", ".join("%.2f" % p for p in picks))
    print("  %s" % os.path.join(args.out, "cuts.md"))


if __name__ == "__main__":
    main()
