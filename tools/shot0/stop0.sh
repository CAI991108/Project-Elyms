#!/usr/bin/env bash
# Close Shot 0 windows and disable the runtime rules.
set -euo pipefail

PIDFILE=/tmp/shot0-take.pid
if [ -f "$PIDFILE" ]; then
  pid=$(cat "$PIDFILE")
  if kill -0 "$pid" 2>/dev/null; then
    echo "take0.sh is still running (pid $pid); wait for 'take done' before stop0." >&2
    exit 1
  fi
  rm -f "$PIDFILE"
fi

close_class() {
  local class="$1" addr
  for addr in $(hyprctl clients -j | jq -r --arg c "$class" '.[] | select(.class==$c) | .address'); do
    [ -n "$addr" ] || continue
    hyprctl dispatch "hl.dsp.window.close({ window = \"address:$addr\" })" >/dev/null 2>&1 || true
  done
}

close_class elyms-character
close_class elyms-character-preview
close_class elyms-term-a
close_class elyms-term-b

for name in shot0-character shot0-term-a shot0-term-b; do
  hyprctl dispatch "hl.window_rule({ name = \"$name\", enabled = false }) and hl.dsp.no_op()" >/dev/null 2>&1 || true
done

echo "Shot 0 windows closed; runtime rules disabled."
