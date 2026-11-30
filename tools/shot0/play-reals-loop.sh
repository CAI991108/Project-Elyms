#!/usr/bin/env bash
# Play the real/talk/boil unit montage inside one foot window.
# Cue timestamps are written for post-cutting; no shell prompt is printed.
set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENGINE="$REPO/../ElymsPrism/target/release/examples/ansi_play"
BASE="$REPO/work/shot0/keyed-reals-chunks-2026-11-13"
LOG=/tmp/shot0-reals-cues.txt
: > "$LOG"

# Let foot map the window before the first unit starts.
sleep 5

run() {
  slug="$1"
  duration="$2"
  printf '%s %s %s\n' "$(date +%s.%N)" "$slug" "$duration" >> "$LOG"
  "$ENGINE" "$BASE/$slug" 0 "$duration" || true
  sleep 0.4
}

run c02-pose-02-real 1.27
run c02-pose-04-real 2.83
run c02-pose-05-real 1.43
run pose-01 1.97
run pose-01-talk 6.50
run pose-04-talk 6.50
run pose-05-boil 3.43
run pose-06-talk 6.50

# Keep the terminal open for the recorder; stop0/reals cleanup closes it.
sleep 300
