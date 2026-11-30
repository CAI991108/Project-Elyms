#!/usr/bin/env python3
"""把 shot0 的一个 pose 单元做成「原生 vs 契约」三栏对比片，用来目视判断转契约的代价。

契约 = PPM P6 / 1 cell = 1 列 × 2 像素 / 调色板量化 / 无 alpha。视觉上只差三件事：
  1. 缩放（原生像素 → cell 档位）
  2. 量化（调色板降到 N 色）
  3. 透明（这里用 rgb/，不涉及）

本脚本只做 1 与 2。三栏：
  左  原生 W×H（不缩放、不量化）
  中  契约 L1：宽 = --cell-l1（默认 160），保持比例、高度取偶，--colors 色
  右  契约 2×L1：宽两倍、高两倍，同 --colors 色，用来看「加一档 cell 值不值」

三栏统一到同一个显示框（默认高 552），契约两栏用最近邻放大 —— 看到的就是放大后的像素块，
真实 cell 尺寸写在标签里。成片是 mp4 循环 + 一张三帧静帧对照图。

用法：
  python tools/shot0/contract_preview.py --unit assets/shot0/c02-pose-04-real \\
      --out work/shot0/syn/contract --cell-l1 160 --colors 32
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_COPY = None     # prep_aux() 里填；filter 里一律用 cwd 相对路径
FPS = 30
BAR = 48             # 顶部标签条
DISP_H = 552         # 显示框高度（三栏等高）


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(" ".join(cmd) + "\n" + p.stderr[-3000:] + "\n")
        raise SystemExit("ffmpeg failed")


def probe_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"])


def even(n):
    n = int(round(n))
    return n + 1 if n % 2 else n


def quantise(src_glob, out_dir, width, colors, tmp, tag):
    """两遍：palettegen 取一个全片调色板 → paletteuse 逐帧映射。"""
    os.makedirs(out_dir)
    pal = os.path.join(tmp, "pal-%s.png" % tag)
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", src_glob,
         "-vf", "scale=%d:-2:flags=lanczos,palettegen=max_colors=%d:stats_mode=full"
                % (width, colors), pal])
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", src_glob,
         "-i", pal, "-filter_complex",
         "[0:v]scale=%d:-2:flags=lanczos[a];[a][1:v]paletteuse=dither=none" % width,
         "-fps_mode", "passthrough", os.path.join(out_dir, "%04d.png")])


def rel(path):
    """ffmpeg 的 filter 语法里盘符的冒号要转义，干脆都传 cwd 相对路径。"""
    return os.path.relpath(path, os.getcwd()).replace("\\", "/")


def prep_aux(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    font = os.path.join(out_dir, "msyh.ttc")
    if not os.path.exists(font):
        shutil.copyfile(FONT, font)
    return font


def write_label(aux_dir, tag, text):
    path = os.path.join(aux_dir, "label-%s.txt" % tag)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def column(src_glob, out_dir, disp_w, flags, label_path):
    """把一个帧序列压成 disp_w × DISP_H 的显示栏，顶上留 BAR 放标签。"""
    os.makedirs(out_dir)
    draw = ("drawtext=fontfile=%s:textfile=%s:x=10:y=12:fontsize=20:fontcolor=white"
            ":box=1:boxcolor=black@0.55:boxborderw=8" % (rel(FONT_COPY), rel(label_path)))
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", src_glob,
         "-vf", "scale=%d:%d:flags=%s,pad=%d:%d:0:%d:color=0x1E1E2E,%s"
                % (disp_w, DISP_H, flags, disp_w, DISP_H + BAR, BAR, draw),
         "-fps_mode", "passthrough", os.path.join(out_dir, "%04d.png")])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", required=True, help="assets/shot0/<slug>")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cell-l1", type=int, default=160)
    ap.add_argument("--colors", type=int, default=32)
    ap.add_argument("--loops", type=int, default=3)
    args = ap.parse_args()

    rgb = os.path.join(args.unit, "rgb")
    files = sorted(n for n in os.listdir(rgb) if n.lower().endswith(".png"))
    if not files:
        raise SystemExit("no frames in %s/rgb" % args.unit)
    w, h = probe_size(os.path.join(rgb, files[0]))

    l1w, l1h = args.cell_l1, even(h * args.cell_l1 / float(w))
    l2w, l2h = args.cell_l1 * 2, l1h * 2
    disp_w = even(DISP_H * w / float(h))

    slug = os.path.basename(args.unit.rstrip("/\\"))
    tmp = tempfile.mkdtemp(prefix="contract-")
    try:
        src = os.path.join(rgb, "%04d.png")
        q1, q2 = os.path.join(tmp, "q1"), os.path.join(tmp, "q2")
        quantise(src, q1, l1w, args.colors, tmp, "l1")
        quantise(src, q2, l2w, args.colors, tmp, "l2")

        d0, d1, d2 = (os.path.join(tmp, n) for n in ("d0", "d1", "d2"))
        global FONT_COPY
        FONT_COPY = prep_aux(os.path.join(args.out, "_aux"))
        aux = os.path.dirname(FONT_COPY)
        lbl_native = write_label(aux, "native", "原生 %dx%d（不缩放 / 不量化）" % (w, h))
        lbl_l1 = write_label(aux, "l1", "契约 L1  %dx%d px = %dx%d cell / %d 色"
                             % (l1w, l1h, l1w, l1h // 2, args.colors))
        lbl_l2 = write_label(aux, "l2", "契约 2x  %dx%d px = %dx%d cell / %d 色"
                             % (l2w, l2h, l2w, l2h // 2, args.colors))
        column(src, d0, disp_w, "lanczos", lbl_native)
        column(os.path.join(q1, "%04d.png"), d1, disp_w, "neighbor", lbl_l1)
        column(os.path.join(q2, "%04d.png"), d2, disp_w, "neighbor", lbl_l2)

        os.makedirs(args.out, exist_ok=True)
        n = len(files)
        dst = os.path.join(args.out, "%s-3up.mp4" % slug)
        run(["ffmpeg", "-v", "error", "-y",
             "-framerate", str(FPS), "-i", os.path.join(d0, "%04d.png"),
             "-framerate", str(FPS), "-i", os.path.join(d1, "%04d.png"),
             "-framerate", str(FPS), "-i", os.path.join(d2, "%04d.png"),
             "-filter_complex",
             "[0:v][1:v][2:v]hstack=inputs=3,loop=loop=%d:size=%d:start=0,format=yuv420p[v]"
             % (args.loops - 1, n),
             "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "18",
             "-movflags", "+faststart", dst])

        still = os.path.join(args.out, "%s-3up-stills.jpg" % slug)
        picks = [0, n // 2, n - 1]
        sel = "+".join("eq(n\\,%d)" % i for i in picks)
        # 静帧：三列 × 三帧，标签只画一次（所以不用带标签的 d0/d1/d2）
        total_w = disp_w * 3
        run(["ffmpeg", "-v", "error", "-y",
             "-framerate", str(FPS), "-i", src,
             "-framerate", str(FPS), "-i", os.path.join(q1, "%04d.png"),
             "-framerate", str(FPS), "-i", os.path.join(q2, "%04d.png"),
             "-filter_complex",
             "[0:v]scale=%d:%d:flags=lanczos,select='%s',tile=1x3[a];"
             "[1:v]scale=%d:%d:flags=neighbor,select='%s',tile=1x3[b];"
             "[2:v]scale=%d:%d:flags=neighbor,select='%s',tile=1x3[c];"
             "[a][b][c]hstack=inputs=3,pad=%d:%d:0:%d:color=0x1E1E2E,"
             "drawtext=fontfile=%s:textfile=%s:x=10:y=13:fontsize=20:fontcolor=white,"
             "drawtext=fontfile=%s:textfile=%s:x=%d:y=13:fontsize=20:fontcolor=white,"
             "drawtext=fontfile=%s:textfile=%s:x=%d:y=13:fontsize=20:fontcolor=white"
             % (disp_w, DISP_H, sel, disp_w, DISP_H, sel, disp_w, DISP_H, sel,
                total_w, DISP_H * 3 + BAR, BAR,
                rel(FONT_COPY), rel(lbl_native),
                rel(FONT_COPY), rel(lbl_l1), disp_w + 10,
                rel(FONT_COPY), rel(lbl_l2), disp_w * 2 + 10),
             "-frames:v", "1", "-q:v", "3", still])

        print("%s  原生 %dx%d  L1 %dx%d px (%dx%d cell)  2x %dx%d px (%dx%d cell)  %d 帧"
              % (slug, w, h, l1w, l1h, l1w, l1h // 2, l2w, l2h, l2w, l2h // 2, n))
        print("  %s" % dst)
        print("  %s" % still)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
