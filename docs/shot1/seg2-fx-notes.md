# seg2 FX notes (handoff)

## Final pose sequence (base)

`pose-04-talk` (t=0, glass) → `pose-06-talk` (0.467 s, mid slide, with the
pose-switch glitch) → after the card is fully opaque at 7.87 s, `pose-06-talk`
holds **3 s** (to 10.87 s) → `pose-05-boil` plays **one full 88-frame round**
(10.87 → 13.80 s) → `pose-04-talk` for the last 0.7 s (13.80 → 14.51 s).
Every pose switch uses the recipe below (the p05 start sweeps 321–332, the
p04 return sweeps 409–420; each has a light fringe pulse).

## Pose switch recipe — reuse for future poses

The effect that hides the frame swap and sells "the terminal is glitching":

1. **Full-height bright linescan sweep.** Two thin horizontal lines
   `(196,210,255)` at ~0.55–0.95 alpha sweep top→bottom over the 11 ticks
   around the switch (mix3: ticks 11–22, switch at 14). This is the main
   mask; keep it even when the shake/tear amplitude is low.
2. **Block corrupt.** 3–6 small blocks (4–12 px) copied from the previous
   frame or displaced within the current frame on the switch frames. No
   large displacement; keep the face readable.
3. **Light RGB fringe.** 2 px red/blue silhouette offset only on the
   strongest 1–2 frames, alpha 0.10–0.12, threshold ~0.55 intensity.
4. **No white flash, no big shake, no row tearing.** The character's
   silhouette must stay intact; the sweep + blocks + fringe carry the glitch.
5. Switch the pose frame at the sweep's midpoint (tick 14); the new pose
   then loops.

Implementation: `seg2-make-fx.py` → `make_frame`, `scanline_burst` sweep
(`11 <= tick <= 22`), `block_count`, `color_split_overlay` (alpha
`rgb_alpha`), `T_POSE = 14`. Parameters live in `VARIANTS["mix3"]`.

## Persistent texture on the opaque card

After the background rewrite the card is opaque; it must keep the CRT feel:

- scanlines: every 5 rows × 0.948, plus moiré ±0.032 (card pass);
- occasional residual row: every 22 ticks, 1 px shift, 0.965 brightness;
- occasional dirty block: every 30 ticks, 6×3/8×4/4×4, 0.95 brightness;
- before the rewrite the glass keeps the normal 0.972/0.028 pass.

Implemented as the `card_fx` post-pass at the end of `make_frame` in
`seg2-make-fx.py` (mix3).

## fastfetch colouring gotcha

The session env had `NO_COLOR=1`; fastfetch silently dropped all SGR even
with `--color-keys`. Always run fastfetch as:

```sh
env -u NO_COLOR fastfetch --pipe false -l Omarchy --logo-padding 0 \
  --logo-padding-right 1 --config seg2-fastfetch80.jsonc \
  --color-keys '#89B4FA' ... 
```

The config ends with a `colors` module (Catppuccin 16-swatch row) and 16
info modules to fill the 80×20 pane; the big Omarchy logo fills the left.

## Character re-insert + voice entrance (7.88–8.60, base)

The character pane is focused/raised at **7.88 s**, then slides `1338 → 20`
over 0.40 s (7.90–8.30). The old fetch/top/aether slide left 7.95–8.25
**under** the character (the char is on top; the old windows stay alive
off-screen and are closed at the tail, not at 8.2 — an early close killed the
new VOICE window). At **8.35 / 8.45 / 8.55 s** the VOICE (`676`), AUDIO
(`1338,12`) and RENDER (`1338,552`) pop in at their final size (effect A); the
render starts at 8.60. Nothing before 8.0 s changes; p05/p04 stay at
10.87/13.80. The voice TUI's `START` is 8.35, the audio scan 8.45–9.30, the
render 8.60–12.90. Final layout: char left / VOICE middle / AUDIO+RENDER right.
