#!/usr/bin/env bash
# Shot 0 scene launcher. Runtime Hyprland rules only; no ~/.config/hypr edits.
set -euo pipefail

PIDFILE=/tmp/shot0-take.pid
echo $$ > "$PIDFILE"
trap 'rm -f "$PIDFILE"' EXIT

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT="$HOME/项目/Project-Elyms"
ENGINE="$HOME/项目/ElymsPrism/target/release/examples/ansi_play"
BUNDLE="${SHOT0_BUNDLE:-$HERE/bundles/clip-01-cutout-termbg}"
FONT='JetBrainsMono Nerd Font:size=7'
TERM_FONT='JetBrainsMono Nerd Font:size=12'
WORKSPACE=9

CHAR_CLASS=elyms-character
TERM_A_CLASS=elyms-term-a
TERM_B_CLASS=elyms-term-b
CHAR_POS='80 26'
TERM_A_POS='950 26'
TERM_B_POS='950 700'

need() {
  command -v "$1" >/dev/null 2>&1 || { echo "missing command: $1" >&2; exit 1; }
}
need hyprctl
need foot
need jq
[ -x "$ENGINE" ] || { echo "missing engine example: $ENGINE (cargo build --release --example ansi_play)" >&2; exit 1; }
[ -d "$BUNDLE" ] || { echo "missing cutout bundle: $BUNDLE" >&2; exit 1; }

SCALE=$(hyprctl monitors -j | jq -r '.[] | select(.name=="DP-1") | .scale')
if [ "$SCALE" != "1" ]; then
  echo "DP-1 scale is $SCALE; Shot 0 assumes scale 1. Fix the monitor scale first." >&2
  exit 1
fi

close_class() {
  local class="$1" addr
  for addr in $(hyprctl clients -j | jq -r --arg c "$class" '.[] | select(.class==$c) | .address'); do
    [ -n "$addr" ] || continue
    hyprctl dispatch "hl.dsp.window.close({ window = \"address:$addr\" })" >/dev/null 2>&1 || true
  done
}

# Character: float only, keep the normal terminal frame/shadow, never take focus.
apply_character_rule() {
  hyprctl dispatch "hl.window_rule({ name = \"shot0-character\", match = { class = \"$CHAR_CLASS\" }, float = true, move = \"$CHAR_POS\", no_focus = true }) and hl.dsp.no_op()" >/dev/null
}

# Terminals: float and place; keep normal terminal look.
apply_term_rule() {
  local name="$1" class="$2" pos="$3"
  hyprctl dispatch "hl.window_rule({ name = \"$name\", match = { class = \"$class\" }, float = true, move = \"$pos\" }) and hl.dsp.no_op()" >/dev/null
}

close_class "$CHAR_CLASS"
close_class "$TERM_A_CLASS"
close_class "$TERM_B_CLASS"

apply_character_rule
apply_term_rule shot0-term-a "$TERM_A_CLASS" "$TERM_A_POS"
apply_term_rule shot0-term-b "$TERM_B_CLASS" "$TERM_B_POS"

echo "Shot 0: 3 秒后切到 workspace $WORKSPACE；现在开始录屏。"
sleep 3
hyprctl dispatch "hl.dsp.focus({ workspace = $WORKSPACE })" >/dev/null

# 0s: character. Native 160x90; foot decides the pixel size (800x1260 at size 7/pad 0).
setsid -f foot -a "$CHAR_CLASS" -T "shot0 character" -f "$FONT" \
  -o colors-dark.alpha-mode=matching -o colors-light.alpha-mode=matching -W 160x90 \
  -e "$ENGINE" "$BUNDLE" 0 600 >/dev/null 2>&1
echo "CUE 0  character  $(date +%H:%M:%S.%3N)"
sleep 1

# 1s: terminal A.
setsid -f foot -a "$TERM_A_CLASS" -T "shot0 terminal A" -f "$TERM_FONT" -W 160x26 \
  -e "$HERE/term-a.sh" >/dev/null 2>&1
echo "CUE 1  terminal A $(date +%H:%M:%S.%3N)"
sleep 3

# 4s: terminal B.
setsid -f foot -a "$TERM_B_CLASS" -T "shot0 terminal B" -f "$TERM_FONT" -W 160x26 \
  -e "$HERE/term-b.sh" >/dev/null 2>&1
echo "CUE 4  terminal B $(date +%H:%M:%S.%3N)"
sleep 3

# 7s: hold.
echo "CUE 7  hold       $(date +%H:%M:%S.%3N)"
sleep 10
echo "Shot 0 take done. Stop recording, then run ./stop0.sh"
