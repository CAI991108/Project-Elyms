#!/usr/bin/env python3
"""Build a motion sheet for the shot0 keyed preview bundle.

One animated GIF per unit (native 160-cell width, checkerboard behind the key
pixels), plus a static contact sheet and an HTML index with metadata. Work
product only; nothing here is committed.
"""

import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "work/shot0/keyed-preview-2026-11-13"
OUT = ROOT / "work/shot0/motion-sheet-2026-11-16"
GIFS = OUT / "gifs"
CONTACT = ROOT / "work/shot0/keyed-preview-2026-11-13-renders/all-19-checkerboard-contact-sheet.png"
DIGITS = "0123456789abcdef"


def kind(slug):
    for suffix in ("idle", "talk", "boil", "real"):
        if slug.endswith(suffix):
            return suffix
    return "pose"


def make_checker(path, width, height):
    subprocess.run(
        [
            "convert",
            "-size",
            "%dx%d" % (width, height),
            "pattern:checkerboard",
            "-fill",
            "#202033",
            "-opaque",
            "black",
            "-fill",
            "#2c2c42",
            "-opaque",
            "white",
            str(path),
        ],
        check=True,
        capture_output=True,
    )


def make_gif(slug, frames, gif, checker, height):
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            "30",
            "-start_number",
            "1",
            "-i",
            str(frames / "%04d.ppm"),
            "-loop",
            "1",
            "-i",
            str(checker),
            "-filter_complex",
            "[0:v]colorkey=0xFF00FF:0.01:0.0[fg];"
            "[1:v][fg]overlay=shortest=1,split[a][b];"
            "[a]palettegen=max_colors=64:stats_mode=full[p];"
            "[b][p]paletteuse=dither=none",
            "-loop",
            "0",
            str(gif),
        ],
        check=True,
        capture_output=True,
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    GIFS.mkdir(parents=True, exist_ok=True)
    bundle = json.loads((BUNDLE / "bundle.json").read_text())
    units = bundle["units"]

    if CONTACT.exists():
        (OUT / "contact-sheet.png").write_bytes(CONTACT.read_bytes())

    checkers = {}
    rows = []
    for unit in units:
        slug = unit["slug"]
        grid = unit["grid"]
        frames = unit["frames"]
        fps = unit["fps"]
        height = grid["rows"] * 2
        if height not in checkers:
            checker = GIFS / ("checker-%d.png" % height)
            make_checker(checker, 160, height)
            checkers[height] = checker
        gif = GIFS / ("%s.gif" % slug)
        make_gif(slug, BUNDLE / "units" / slug / "frames", gif, checkers[height], height)
        rows.append(
            {
                "slug": slug,
                "kind": kind(slug),
                "cols": grid["cols"],
                "rows": grid["rows"],
                "frames": frames,
                "fps": fps,
                "seconds": frames / fps,
                "gif": gif,
            }
        )
        print("%-24s %3d frames %6.2fs  %s" % (slug, frames, frames / fps, gif.name))

    cards = []
    for row in rows:
        cards.append(
            """
    <figure>
      <img src="gifs/{gif}" width="160" height="{height}" alt="{slug}">
      <figcaption><b>{slug}</b><br>{kind} · {cols}×{rows} cell · {frames}f / {seconds:.2f}s</figcaption>
    </figure>""".format(
                gif=html.escape(row["gif"].name),
                height=row["rows"] * 2,
                slug=html.escape(row["slug"]),
                kind=row["kind"],
                cols=row["cols"],
                rows=row["rows"],
                frames=row["frames"],
                seconds=row["seconds"],
            )
        )

    table = "\n".join(
        "| `%s` | %s | %d×%d | %d | %.2f s |"
        % (row["slug"], row["kind"], row["cols"], row["rows"], row["frames"], row["seconds"])
        for row in rows
    )
    html_table = "\n".join(
        "<tr><td><code>%s</code></td><td>%s</td><td>%d×%d</td><td>%d</td><td>%.2f s</td></tr>"
        % (html.escape(row["slug"]), row["kind"], row["cols"], row["rows"], row["frames"], row["seconds"])
        for row in rows
    )
    page = """<!doctype html>
<html lang="zh">
<meta charset="utf-8">
<title>shot0 motion sheet</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; background: #11111a; color: #e8ecf5;
         font: 14px/1.45 ui-monospace, SFMono-Regular, Menlo, monospace; }}
  header {{ padding: 24px 28px 8px; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  p {{ margin: 4px 0; color: #9aa0b5; }}
  .contact {{ display: block; max-width: 100%; margin: 12px 0; border: 1px solid #2c2c42; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
           gap: 18px; padding: 18px 28px 40px; }}
  figure {{ margin: 0; background: #171724; border: 1px solid #2c2c42;
            padding: 10px; border-radius: 6px; }}
  figure img {{ display: block; width: 160px; max-width: 100%; height: auto;
                image-rendering: pixelated; margin: 0 auto 8px; }}
  figcaption {{ color: #9aa0b5; font-size: 12px; }}
  figcaption b {{ color: #7ad7ff; font-weight: 600; }}
  table {{ border-collapse: collapse; margin: 8px 28px 24px; }}
  td, th {{ border: 1px solid #2c2c42; padding: 4px 8px; text-align: left; }}
</style>
<header>
  <h1>shot0 · 19 motions</h1>
  <p>keyed preview bundle · contract 3.0 · 30 fps · checkerboard shows the keyed transparency.</p>
  <p>source: <code>work/shot0/keyed-preview-2026-11-13</code> · official bundle:
     <code>assets/bundles/shot0-2026-11-13</code> (<code>transparency: none</code>)</p>
  <img class="contact" src="contact-sheet.png" alt="contact sheet">
</header>
<div class="grid">{cards}
</div>
<table>
  <tr><th>unit</th><th>kind</th><th>grid</th><th>frames</th><th>duration</th></tr>
{html_table}
</table>
</html>
""".format(cards="".join(cards), html_table=html_table)
    (OUT / "motion-sheet.html").write_text(page, encoding="utf-8")

    readme = "# shot0 motion sheet\n\n" + table + "\n"
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    print("wrote", OUT / "motion-sheet.html")


if __name__ == "__main__":
    main()
