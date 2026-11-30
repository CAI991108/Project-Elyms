-- Optional permanent Shot 0 window rules.
--
-- Install only if you want them across sessions:
--   cp hyprland-shot0.lua ~/.config/hypr/shot0.lua
--   add require("hypr.shot0") to ~/.config/hypr/hyprland.lua
--   hyprctl reload && hyprctl configerrors
--
-- The take0.sh script applies the same rules at runtime, so this file is not
-- needed for the first Shot 0 test. Switch to workspace 9 before launching.

o.window("^elyms-character$", {
  float = true,
  move = "80 26",
  no_focus = true,
  -- Keep the normal terminal frame/shadow/transparency.
})

o.window("^elyms-term-a$", {
  float = true,
  move = "950 26",
})

o.window("^elyms-term-b$", {
  float = true,
  move = "950 700",
})
