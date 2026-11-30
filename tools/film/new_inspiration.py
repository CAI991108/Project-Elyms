#!/usr/bin/env python3
"""File one per-shot film inspiration entry (screenshots + text).

Creates docs/film/inspiration/<id>.md, copies screenshots into
docs/film/assets/<id>/, appends a link to docs/film/shots/shot-NN.md and a row
to docs/film/INDEX.md. One inspiration = one entry = one commit.

Usage:
  python tools/film/new_inspiration.py --shot 7 --slug open-dive \
    --title "第七段开场：终端从顶部下降" \
    --text "人声进来前先让窗口从屏幕顶部滑下来，落点卡在第一个鼓点。" \
    --segment "0:00-0:06" --drop

  python tools/film/new_inspiration.py --shot 3 --slug warm-pink \
    --title "第三段：暖粉底" --text-file note.txt --images a.png b.png

Standard library only; ffmpeg is used only to shrink images > 2 MB.
"""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILM = os.path.join(ROOT, "docs", "film")
SHOTS = os.path.join(FILM, "shots")
INSP = os.path.join(FILM, "inspiration")
ASSETS = os.path.join(FILM, "assets")
INDEX = os.path.join(FILM, "INDEX.md")
DROP = os.path.join(ROOT, "work", "inbox-drop")

MAX_BYTES = 2 * 1024 * 1024
MAX_IMAGES = 3
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def die(msg):
    print("FAIL: %s" % msg, file=sys.stderr)
    raise SystemExit(1)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def is_image(path):
    return os.path.splitext(path)[1].lower() in IMG_EXT


def allocate_id(day):
    pattern = re.compile(r"^" + re.escape(day) + r"-(\d{3})-")
    used = set()
    if os.path.isdir(INSP):
        for name in os.listdir(INSP):
            match = pattern.match(name)
            if match:
                used.add(int(match.group(1)))
    number = 1
    while number in used:
        number += 1
    return "%s-%03d" % (day, number)


def collect_drop():
    if not os.path.isdir(DROP):
        die("drop box not found: %s" % DROP)
    names = sorted(
        os.path.join(DROP, n)
        for n in os.listdir(DROP)
        if os.path.isfile(os.path.join(DROP, n)) and is_image(n)
    )
    return names


def file_digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def shrink_to_webp(src, out):
    """Convert to webp; downscale if a quality pass still exceeds 2 MB."""
    attempts = [
        ["-quality", "90"],
        ["-quality", "80", "-vf", r"scale=min(1600\,iw):-2"],
    ]
    for opts in attempts:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src] + opts + [out], check=True)
        if os.path.getsize(out) <= MAX_BYTES:
            return True
    return False


def save_images(paths, entry_id, dry_run):
    dest = os.path.join(ASSETS, entry_id)
    saved = []
    seen = set()
    for index, src in enumerate(paths, 1):
        if not os.path.isfile(src):
            die("image not found: %s" % src)
        if not is_image(src):
            die("not an image: %s" % src)
        digest = file_digest(src)
        if digest in seen:
            print("skip duplicate image: %s" % src)
            continue
        seen.add(digest)
        size = os.path.getsize(src)
        ext = os.path.splitext(src)[1].lower()
        note = None
        if size > MAX_BYTES:
            if not shutil.which("ffmpeg"):
                die("image > 2 MB and ffmpeg is missing: %s" % src)
            out = os.path.join(dest, "%03d.webp" % index)
            note = "原图 %.1f MB，已转 webp（原图在 %s）" % (
                size / 1048576.0,
                os.path.relpath(src, ROOT).replace("\\", "/"),
            )
            if not dry_run:
                os.makedirs(dest, exist_ok=True)
                if not shrink_to_webp(src, out):
                    die("could not shrink below 2 MB, compress it by hand: %s" % src)
            saved.append((out, note))
        else:
            out = os.path.join(dest, "%03d%s" % (index, ext))
            if not dry_run:
                os.makedirs(dest, exist_ok=True)
                shutil.copyfile(src, out)
            saved.append((out, None))
    return saved


def render_entry(entry_id, shot, segment, title, text, images, now):
    lines = [
        "---",
        "id: %s" % entry_id,
        "shot: %d" % shot,
        "segment: %s" % (segment or "全段"),
        "title: %s" % title,
        "captured: %s" % now.isoformat(timespec="minutes"),
        "source: 截图+文字",
        "status: raw",
        "related: []",
        "---",
        "",
        "## 原始材料",
        "",
    ]
    if images:
        for number, (path, note) in enumerate(images, 1):
            rel = os.path.relpath(path, INSP).replace("\\", "/")
            lines.append("![截图 %d](%s)" % (number, rel))
            lines.append("")
            if note:
                lines.append("> %s" % note)
                lines.append("")
    else:
        lines.append("（纯文字，无截图）")
        lines.append("")
    lines += [
        "## 原话",
        "",
        text.strip(),
        "",
        "## 场景构想",
        "",
        "> 由 agent 蒸馏：具体到镜头 / 动作 / 节奏 / 窗口。发起人可以改。",
        "",
        "## 段轴影响（待确认）",
        "",
        "- unit：",
        "- hold / loop：",
        "- hyprland：",
        "- deliver：",
        "",
        "## 待确认",
        "",
        "- [ ] ",
        "",
        "## 分流记录",
        "",
        "- %s：`raw` 建档（%s）。" % (now.strftime("%Y-%m-%d"), "截图 %d 张" % len(images) if images else "纯文字"),
        "",
    ]
    return "\n".join(lines)


def append_to_card(shot, entry_id, title, segment, status, dry_run):
    path = os.path.join(SHOTS, "shot-%02d.md" % shot)
    if not os.path.isfile(path):
        die("shot card not found: %s" % path)
    text = read(path)
    marker = "## 灵感索引"
    if marker not in text:
        die("card has no '## 灵感索引' section: %s" % path)
    head, rest = text.split(marker, 1)
    cut = rest.find("\n## ")
    if cut == -1:
        die("card section is malformed: %s" % path)
    body, tail = rest[:cut], rest[cut:]
    body = body.strip("\n")
    if "（暂无" in body:
        body = ""
    line = "- [%s · %s](../inspiration/%s.md) — %s · %s" % (
        entry_id,
        title,
        entry_id,
        segment or "全段",
        status,
    )
    body = (body + "\n" + line).strip("\n")
    if dry_run:
        print("[dry-run] would append to %s" % os.path.relpath(path, ROOT))
    else:
        write(path, head + marker + "\n\n" + body + "\n" + tail)


def append_to_index(entry_id, shot, segment, title, now, dry_run):
    if not os.path.isfile(INDEX):
        write(INDEX, "# 灵感索引\n\n| id | 日期 | shot | segment | 标题 | 状态 |\n| --- | --- | --- | --- | --- | --- |\n")
    text = read(INDEX)
    if not text.endswith("\n"):
        text += "\n"
    row = "| [%s](inspiration/%s.md) | %s | %d | %s | %s | raw |" % (
        entry_id,
        entry_id,
        now.strftime("%Y-%m-%d"),
        shot,
        segment or "全段",
        title,
    )
    if dry_run:
        print("[dry-run] would append index row: %s" % row)
    else:
        write(INDEX, text + row + "\n")


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--shot", type=int, required=True, help="段号 1-18")
    parser.add_argument("--slug", required=True, help="ascii-slug: [a-z0-9-]")
    parser.add_argument("--title", required=True, help="一句话标题")
    parser.add_argument("--text", help="原话（不修饰）")
    parser.add_argument("--text-file", help="从文件读原话")
    parser.add_argument("--segment", default="", help="段内哪一截，例如 '0:00-0:06'")
    parser.add_argument("--images", nargs="*", default=[], help="截图路径")
    parser.add_argument("--drop", action="store_true", help="从 work/inbox-drop/ 取全部图片")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    if not 1 <= args.shot <= 18:
        die("--shot must be 1..18")
    if not SLUG_RE.match(args.slug):
        die("--slug must match ^[a-z0-9][a-z0-9-]{0,63}$")
    if bool(args.text) == bool(args.text_file):
        die("pass exactly one of --text or --text-file")
    text = args.text if args.text else read(args.text_file)
    if not text.strip():
        die("text is empty")

    images = list(args.images)
    if args.drop:
        if images:
            die("pass either --images or --drop, not both")
        images = collect_drop()
    if len(images) > MAX_IMAGES:
        die("at most %d images per entry (got %d)" % (MAX_IMAGES, len(images)))

    now = datetime.now().astimezone()
    day = now.strftime("%Y-%m-%d")
    entry_id = "%s-%s" % (allocate_id(day), "shot-%02d-%s" % (args.shot, args.slug))
    entry_path = os.path.join(INSP, entry_id + ".md")
    if os.path.exists(entry_path):
        die("entry already exists: %s" % entry_path)

    saved = save_images(images, entry_id, args.dry_run)
    body = render_entry(entry_id, args.shot, args.segment, args.title, text, saved, now)
    if args.dry_run:
        print("[dry-run] would write %s" % os.path.relpath(entry_path, ROOT))
    else:
        write(entry_path, body)

    append_to_card(args.shot, entry_id, args.title, args.segment, "raw", args.dry_run)
    append_to_index(entry_id, args.shot, args.segment, args.title, now, args.dry_run)

    rel_entry = os.path.relpath(entry_path, ROOT).replace("\\", "/")
    verb = "would write" if args.dry_run else "wrote"
    print("%s %s (%d image%s)" % (verb, rel_entry, len(saved), "" if len(saved) == 1 else "s"))
    if args.drop and not args.dry_run and images:
        filed = os.path.join(DROP, "filed", entry_id)
        os.makedirs(filed, exist_ok=True)
        for src in images:
            shutil.move(src, os.path.join(filed, os.path.basename(src)))
        print("moved %d drop image(s) to %s" % (len(images), os.path.relpath(filed, ROOT)))
    print("")
    print("next:")
    print("  git add docs/film")
    print('  git commit -m "film: inspiration %s"' % entry_id)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
