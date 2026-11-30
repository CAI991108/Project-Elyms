#!/usr/bin/env bash
# Open the real/talk/boil units as separate opaque foot windows, 1s apart.
# Native cell grid per unit; 6 windows in row 1, 2 stacked on top in row 2.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
ENGINE="$HOME/项目/ElymsPrism/target/release/examples/ansi_play"
BUNDLES="$HERE/opaque-reals-chunks-2026-11-13"
FONT='JetBrainsMono Nerd Font:size=4.5'
WORKSPACE=9

for addr in $(hyprctl clients -j | jq -r '.[] | select(.class|startswith("elyms-grid-")) | .address'); do
  [ -n "$addr" ] || continue
  hyprctl dispatch "hl.dsp.window.close({ window = \"address:$addr\" })" >/dev/null 2>&1 || true
done
for i in 1 2 3 4 5 6 7 8; do
  hyprctl dispatch "hl.window_rule({ name = \"shot0-grid-$i\", enabled = false }) and hl.dsp.no_op()" >/dev/null 2>&1 || true
done

# class | bundle slug | cols | rows | x | y
while IFS='|' read -r cls slug cols rows x y; do
  [ -n "$cls" ] || continue
  hyprctl dispatch "hl.window_rule({ name = \"shot0-$cls\", match = { class = \"$cls\" }, float = true, move = \"$x $y\", no_focus = true }) and hl.dsp.no_op()" >/dev/null
done <<'RULES'
elyms-grid-1|pose-01-talk|160|90|20|26
elyms-grid-2|pose-04-talk|160|90|580|26
elyms-grid-3|pose-06-talk|160|90|1140|26
elyms-grid-4|c02-pose-02-real|160|69|1700|26
elyms-grid-5|c02-pose-04-real|160|69|2260|26
elyms-grid-6|c02-pose-05-real|160|69|2820|26
elyms-grid-7|pose-01|160|90|300|620
elyms-grid-8|pose-05-boil|160|90|2000|620
RULES

hyprctl dispatch "hl.dsp.focus({ workspace = $WORKSPACE })" >/dev/null
sleep 2

while IFS='|' read -r cls slug cols rows x y; do
  [ -n "$cls" ] || continue
  setsid -f foot -c /dev/null -a "$cls" -T "shot0 $slug" -f "$FONT" -W "$cols"x"$rows" \
    -o colors-dark.background=1E1E2E -o colors-dark.foreground=FFFFFF \
    -o colors-dark.alpha=1.0 -o colors-dark.blur=no \
    -e "$ENGINE" "$BUNDLES/$slug" 0 600 >/dev/null 2>&1
  echo "opened $cls $slug $cols x $rows at $x,$y"
  sleep 1
done <<'PLAY'
elyms-grid-1|pose-01-talk|160|90|20|26
elyms-grid-2|pose-04-talk|160|90|580|26
elyms-grid-3|pose-06-talk|160|90|1140|26
elyms-grid-4|c02-pose-02-real|160|69|1700|26
elyms-grid-5|c02-pose-04-real|160|69|2260|26
elyms-grid-6|c02-pose-05-real|160|69|2820|26
elyms-grid-7|pose-01|160|90|300|620
elyms-grid-8|pose-05-boil|160|90|2000|620
PLAY

echo "grid launched"
