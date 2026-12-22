---
name: devin-box-gui-coordinates
description: GUI testing gotchas on Devin boxes — HiDPI display makes screenshot coords != real px != wmctrl sizes, and a manually launched Chrome has no CDP so browser_console/read_dom fail.
---

# Devin box GUI coordinate + CDP gotchas

- The physical display is HiDPI (e.g. 2560x1920) while `computer` screenshots and click coordinates use a scaled space (e.g. 1024x768, ~2.5x). `wmctrl`/`xdotool` sizes are **real pixels**, not screenshot pixels.
- CSS viewport pixels track **real** pixels, not the screenshot space: a 900-real-px window is a ~900 CSS px viewport, not ~360. To test a 360 CSS px viewport, either size the window to ~360 real px or dock DevTools to shrink the viewport — check `innerWidth` in the console to confirm.
- `browser_console` and `read_dom` only work when the active Chrome was started with remote debugging (the harness-managed instance). A manually launched `google-chrome` has no CDP — those tools fail with "Could not connect to Chrome via CDP". Use in-page F12 DevTools instead, or reuse the harness Chrome if present.
- DevTools console input: click anywhere in the empty log area below the prompt line to focus it before typing; clicking the narrow `>` gutter may not focus.
- Multiple Chrome windows accumulate across sessions (stale ones may show old cached pages). Close them before driving — clicks on one window don't guarantee keystrokes land there, and ctrl+l can focus the wrong window's omnibox.
- Docked DevTools on this box needs ~560 real px; for an exact viewport width like 360 CSS px, size the window to target+~560, dock DevTools, then verify `innerWidth` in the console — don't trust window size alone.
