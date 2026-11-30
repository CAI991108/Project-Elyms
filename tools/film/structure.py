#!/usr/bin/env python3
"""切歌的结构：自相似 + 新颖度 → 段落边界，再给每段算能量/密度特征。

不预设「几拍一段」。固定 BPM 网格在这首曲子上对不上（人耳已否），所以改成
**按音频自身的重复结构切**：先把每秒的频谱特征算出来，求自相似矩阵，
再用棋盘核对对角线扫一遍，峰值就是「结构变了」的地方。

同时给一份「节拍拟合度」诊断：把检测到的 onset 峰值与候选 BPM 的网格比对，
看有多少落在 ±30 ms 内 —— 这是判断 BPM 对不对的硬指标，比平均能量可靠。

用法：
  python tools/film/structure.py --audio assets/audio/xxx.mp3 --out work/film/structure

输出：
  structure.json   段落（起止秒、时长、RMS、onset 密度、低频比、频谱质心、新颖度）
  structure.md     人读的段表
  structure.png    可视化：波形包络 / onset 密度 / 新颖度 + 段落竖线
  boundary-mix.mp3 原曲 + 边界提示音（听到「哔」就是一段的开始）
  beatfit.json     候选 BPM 的拟合度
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
WIN_SEC = 0.25          # 特征聚合窗
CHECKER = 4.0           # 棋盘核半宽（秒）
MIN_SEG = 4.0           # 最短段（秒）


def load_audio(path, sr=SR):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64), sr


def stft_mag(x, n_fft=N_FFT, hop=HOP):
    n = 1 + (len(x) - n_fft) // hop
    idx = np.arange(n_fft)[None, :] + hop * np.arange(n)[:, None]
    frames = x[idx] * np.hanning(n_fft)[None, :]
    return np.abs(np.fft.rfft(frames, axis=1))


def band_features(mag, sr, n_bands=24, fmin=40.0, fmax=11000.0):
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / sr)
    edges = np.geomspace(fmin, fmax, n_bands + 1)
    feats = np.zeros((mag.shape[0], n_bands))
    for i in range(n_bands):
        m = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if m.any():
            feats[:, i] = np.log1p(mag[:, m].mean(axis=1) * 10.0)
    return feats


def aggregate(feats, fps, win=WIN_SEC):
    step = max(1, int(round(win / fps)))
    n = len(feats) // step
    if n < 4:
        return feats, step
    return feats[:n * step].reshape(n, step, -1).mean(axis=1), step


def novelty_from_ssm(feats, fps, win_frames, half=CHECKER):
    f = feats - feats.mean(axis=0, keepdims=True)
    norm = np.linalg.norm(f, axis=1, keepdims=True)
    norm[norm == 0] = 1.0
    f = f / norm
    ssm = f @ f.T
    win_sec = win_frames * fps
    L = max(2, int(round(half / win_sec)))
    # 棋盘核：对角线块 +1（自相似），反对角线块 -1（不相似）→ 值大 = 结构在此改变
    k = -np.ones((2 * L, 2 * L))
    k[:L, :L] = 1.0
    k[L:, L:] = 1.0
    nov = np.zeros(len(ssm))
    for t in range(L, len(ssm) - L):
        nov[t] = float((ssm[t - L:t + L, t - L:t + L] * k).sum())
    return nov


def pick_boundaries(nov, win_frames, fps, min_seg=MIN_SEG, thr_pct=70.0):
    win_sec = win_frames * fps
    min_dist = max(1, int(round(min_seg / win_sec)))
    idx = []
    thr = np.percentile(nov, thr_pct)
    for i in range(1, len(nov) - 1):
        if nov[i] >= nov[i - 1] and nov[i] > nov[i + 1] and nov[i] > thr:
            if not idx or (i - idx[-1]) >= min_dist:
                idx.append(i)
    return idx


def segment_changepoint(feats, min_len, n_seg):
    """最优分段（optimal partitioning）：把 n 个 1 秒窗切成 n_seg 段，
    最小化「段内特征方差之和」。比新颖度峰更适合抓**情绪/能量递进**这类慢变化。"""
    n, d = feats.shape
    s1 = np.vstack([np.zeros(d), np.cumsum(feats, axis=0)])
    s2 = np.vstack([np.zeros(d), np.cumsum(feats ** 2, axis=0)])

    def cost(a, b):
        k = b - a
        if k <= 0:
            return 1e18
        m = (s1[b] - s1[a]) / k
        var = (s2[b] - s2[a]) - k * m ** 2
        return float(var.sum())

    INF = 1e18
    dp = np.full((n_seg + 1, n + 1), INF)
    arg = np.zeros((n_seg + 1, n + 1), dtype=int)
    dp[0, 0] = 0.0
    for k in range(1, n_seg + 1):
        for b in range(k * min_len, n + 1):
            best, bi = INF, -1
            for a in range((k - 1) * min_len, b - min_len + 1):
                v = dp[k - 1, a] + cost(a, b)
                if v < best:
                    best, bi = v, a
            dp[k, b] = best
            arg[k, b] = bi
    # 回溯
    cuts = []
    b = n
    for k in range(n_seg, 0, -1):
        a = arg[k, b]
        cuts.append(b)
        b = a
    cuts.reverse()
    return cuts


def snap_to_beat(t, bpm, offset):
    """把边界吸到最近的拍点上 —— 切点落在拍子上，听感才不「卡半拍」。"""
    if not bpm:
        return t
    period = 60.0 / bpm
    k = round((t - offset) / period)
    return offset + k * period


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-seg", type=float, default=MIN_SEG)
    ap.add_argument("--thr-pct", type=float, default=70.0)
    ap.add_argument("--method", choices=["novelty", "changepoint"], default="novelty")
    ap.add_argument("--segments", type=int, default=10,
                    help="method=changepoint 时要切几段")
    ap.add_argument("--snap-bpm", type=float, default=130.0,
                    help="把边界吸到该 BPM 的拍点；0 = 不吸")
    ap.add_argument("--snap-offset", type=float, default=0.07)
    ap.add_argument("--bounds", help="手工指定边界（秒，逗号分隔），给了就跳过自动切分")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    x, sr = load_audio(args.audio)
    dur = len(x) / sr
    fps = HOP / float(sr)
    mag = stft_mag(x)
    bands = band_features(mag, sr)
    agg, step = aggregate(bands, fps)
    win_frames = step
    win_sec = win_frames * fps
    nov = novelty_from_ssm(agg, fps, win_frames)

    if args.bounds:
        bnd_sec = sorted({round(float(x), 2) for x in args.bounds.split(",") if x.strip()})
        bnd_sec = [b for b in bnd_sec if 0.5 < b < dur - 0.5]
    elif args.method == "changepoint":
        # 「每秒」粒度的四个慢特征做最优分段：电平 / 低频 / 高频 / 起伏
        per_sec = int(round(1.0 / win_sec))
        n_sec = len(agg) // per_sec
        feat_ps = agg[:n_sec * per_sec].reshape(n_sec, per_sec, -1).mean(axis=1)
        d = feat_ps.shape[1]
        low = feat_ps[:, :max(1, d // 6)].mean(axis=1, keepdims=True)
        high = feat_ps[:, -max(1, d // 3):].mean(axis=1, keepdims=True)
        allb = feat_ps.mean(axis=1, keepdims=True)
        slope = np.abs(np.diff(feat_ps, axis=0, prepend=feat_ps[[0]])).mean(axis=1, keepdims=True)
        feats_ps = np.hstack([allb, low, high, slope])
        feats_ps = (feats_ps - feats_ps.mean(axis=0)) / (feats_ps.std(axis=0) + 1e-9)
        cuts = segment_changepoint(feats_ps, max(4, int(args.min_seg)), args.segments)
        bnd_sec = [round(snap_to_beat(c * 1.0, args.snap_bpm, args.snap_offset), 2)
                   for c in cuts[:-1]]
        bnd_sec = sorted({b for b in bnd_sec if 0.5 < b < dur - 0.5})
    else:
        bnd = pick_boundaries(nov, win_frames, fps, args.min_seg, args.thr_pct)
        bnd_sec = [round(snap_to_beat(i * win_sec, args.snap_bpm, args.snap_offset), 2) for i in bnd]
        bnd_sec = sorted({b for b in bnd_sec if 0.5 < b < dur - 0.5})

    # 每帧 RMS 与 onset
    n_fr = mag.shape[0]
    rms = np.sqrt(np.array([x[i * HOP:i * HOP + N_FFT].__pow__(2).mean()
                            for i in range(n_fr)]))
    flux = np.maximum(0, np.diff(np.log1p(mag * 10), axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])

    edges = [0.0] + bnd_sec + [round(dur, 2)]
    segs = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        fa, fb = int(a / fps), min(int(b / fps), n_fr)
        if fb - fa < 2:
            continue
        seg_mag = mag[fa:fb]
        freqs = np.fft.rfftfreq(N_FFT, 1.0 / sr)
        low = (freqs < 200).sum()
        low_ratio = float(seg_mag[:, :low].sum() / (seg_mag.sum() + 1e-9))
        centroid = float((seg_mag * freqs[None, :]).sum() / (seg_mag.sum() + 1e-9))
        segs.append({
            "index": i + 1,
            "t0": round(a, 2), "t1": round(b, 2), "dur": round(b - a, 2),
            "rms": round(float(rms[fa:fb].mean()), 4),
            "onset_density": round(float((flux[fa:fb] > np.percentile(flux, 90)).mean()), 3),
            "low_ratio": round(low_ratio, 3),
            "centroid_hz": round(centroid, 0),
            "novelty_at_start": round(float(nov[int(a / win_sec)]) if int(a / win_sec) < len(nov) else 0.0, 3),
        })
    rms_max = max(s["rms"] for s in segs) if segs else 1.0
    for s in segs:
        s["level"] = round(s["rms"] / rms_max, 2)
        s["guess"] = guess(s)

    # 节拍拟合度：onset 峰与候选网格的吻合比例
    peaks = []
    thr = np.percentile(flux, 97)
    for i in range(1, len(flux) - 1):
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]:
            peaks.append(i * fps)
    peaks = np.array(peaks)
    fit = {}
    for bpm in (126.0, 127.0, 128.0, 128.4, 129.0, 130.0, 131.0, 132.0):
        period = 60.0 / bpm
        best = (0, 0.0)
        for off in np.arange(0, period, 0.01):
            k = np.round((peaks - off) / period)
            dev = np.abs((peaks - off) - k * period)
            within = float((dev < 0.03).mean())
            if within > best[0]:
                best = (within, off)
        fit[bpm] = {"within_30ms": round(best[0], 3), "offset": round(best[1], 3)}

    data = {"audio": os.path.basename(args.audio), "duration_sec": round(dur, 2),
            "window_sec": round(win_sec, 3), "min_seg_sec": args.min_seg,
            "boundaries_sec": bnd_sec, "segments": segs}
    with open(os.path.join(args.out, "structure.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.join(args.out, "beatfit.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(fit, f, ensure_ascii=False, indent=2)
        f.write("\n")

    L = ["# 结构切分（%s）\n" % data["audio"], ""]
    L.append("- 总长 %.2f s，切出 **%d 段**（最短 %.1f s，窗 %.2f s）" % (dur, len(segs), args.min_seg, win_sec))
    L.append("- 边界：%s" % ", ".join("%.2f" % b for b in bnd_sec))
    L.append("")
    L.append("| 段 | 起 | 止 | 时长 | 电平 | onset 密度 | 低频比 | 质心 Hz | 猜测 |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in segs:
        L.append("| %d | %s | %s | %.2f | %.2f | %.2f | %.2f | %d | %s |"
                 % (s["index"], mmss(s["t0"]), mmss(s["t1"]), s["dur"], s["level"],
                    s["onset_density"], s["low_ratio"], s["centroid_hz"], s["guess"]))
    L.append("")
    L.append("## 节拍拟合度（onset 峰落在网格 ±30 ms 内的比例）\n")
    L.append("| BPM | 吻合比例 | 最佳相位 |")
    L.append("| --- | --- | --- |")
    for k in sorted(fit):
        L.append("| %.1f | %.1f%% | %.2f |" % (k, fit[k]["within_30ms"] * 100, fit[k]["offset"]))
    L.append("")
    L.append("> 「猜测」只是按电平/密度/低频的启发式，**语义标签要发起人确认**。")
    with open(os.path.join(args.out, "structure.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))

    # 可视化（PGM → PNG）
    W, H = 1400, 420
    img = np.full((H, W), 255, dtype=np.uint8)
    cols = np.clip((np.arange(W) / W * (len(rms) - 1)).astype(int), 0, len(rms) - 1)
    draw_curve(img, 0, 0, 130, W, rms[cols] / (rms.max() + 1e-9), invert=True)
    draw_curve(img, 140, 140, 270, W, flux[cols] / (np.percentile(flux, 99) + 1e-9), invert=True)
    ncols = np.clip((np.arange(W) / W * (len(nov) - 1)).astype(int), 0, len(nov) - 1)
    draw_curve(img, 280, 280, 410, W, (nov[ncols] - nov.min()) / (np.ptp(nov) + 1e-9), invert=True)
    for b in bnd_sec:
        c = int(b / dur * (W - 1))
        img[:, c] = 0
    # 段号
    for s in segs:
        c = int((s["t0"] + 0.4) / dur * (W - 1))
        img[20:34, c:c + 6] = 0 if s["index"] % 2 else 128
    pgm = os.path.join(args.out, "_plot.pgm")
    with open(pgm, "wb") as f:
        f.write(b"P5\n%d %d\n255\n" % (W, H))
        f.write(img.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pgm,
                    os.path.join(args.out, "structure.png")], check=True)
    os.remove(pgm)

    # 边界提示音
    clicks = os.path.join(args.out, "_bd.wav")
    write_beeps([s["t0"] for s in segs], sr, dur, clicks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.audio, "-i", clicks,
                    "-filter_complex", "[1:a]volume=0.6[c];[0:a][c]amix=inputs=2:duration=first:dropout_transition=0",
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(args.out, "boundary-mix.mp3")], check=True)
    os.remove(clicks)

    print("%.2f s / %d 段  边界 %s" % (dur, len(segs), ", ".join("%.1f" % b for b in bnd_sec)))
    for k in sorted(fit):
        print("  %.1f BPM 吻合 %.1f%%" % (k, fit[k]["within_30ms"] * 100))


def draw_curve(img, top, y0, y1, W, vals, invert=False):
    vals = np.clip(vals, 0, 1)
    for c in range(W):
        v = vals[c]
        h = int((y1 - y0) * v)
        y_start = y1 - h if invert else y0
        img[y_start:y_start + max(1, h), c] = 40


def write_beeps(times, sr, dur, out_wav):
    n = int(dur * sr) + sr
    buf = np.zeros(n, dtype=np.float32)
    for t in times:
        s = int(t * sr)
        run = min(int(0.09 * sr), n - s)
        if run <= 0:
            continue
        tt = np.arange(run) / sr
        buf[s:s + run] += 0.85 * np.sin(2 * np.pi * 1500 * tt) * np.exp(-tt * 28)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())


def guess(s):
    lv, od, lo = s["level"], s["onset_density"], s["low_ratio"]
    if lv < 0.45 and od < 0.05:
        return "intro/outro?"
    if lv > 0.75 and od > 0.15:
        return "hook/chorus?"
    if lv > 0.6 and lo > 0.25:
        return "verse/drop?"
    if od > 0.2 and lv < 0.7:
        return "break/build?"
    return "verse?"


def mmss(t):
    m = int(t // 60)
    return "%d:%05.2f" % (m, t - m * 60)


if __name__ == "__main__":
    main()
