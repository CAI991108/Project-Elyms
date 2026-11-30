#!/usr/bin/env bash
# Close the opaque grid windows and disable their runtime rules.
set -u
for addr in $(hyprctl clients -j | jq -r '.[] | select(.class|startswith("elyms-grid-")) | .address'); do
  [ -n "$addr" ] || continue
  hyprctl dispatch "hl.dsp.window.close({ window = \"address:$addr\" })" >/dev/null 2>&1 || true
done
for i in 1 2 3 4 5 6 7 8; do
  hyprctl dispatch "hl.window_rule({ name = \"shot0-elyms-grid-$i\", enabled = false }) and hl.dsp.no_op()" >/dev/null 2>&1 || true
done
echo "opaque grid closed"
