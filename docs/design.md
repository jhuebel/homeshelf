# Visual redesign (planned after milestone 6)

Decided 2026-12-05. Reference images are in `design-refs/` (not in git: they are screenshots of other products).

## Player
- Large cover on the left; chapter title, progress bar, times and controls on the right.
- Selectable buttons moved between with the arrows and pressed with OK: previous chapter, -10,
  play/pause, +30, next chapter; then speed, chapters, bookmark, sleep timer, stop.
- Remote Play, Rewind, Fast forward and Instant replay stay as shortcuts.
- Left/Right skip only while the progress bar is selected.
- Reference: `design-refs/player.png` (layout of controls), `design-refs/wash.png` (colour wash).

## Home
- Details of the highlighted item across the top (title, series, author, narrator, duration,
  description, sharp cover), then one shelf and a peek of the next. Nicer top menu.
- Home only: the book, series and author grids stay dense.
- Reference: `design-refs/browser.png`.

## Ambient colour wash
- Player and browsing: follows the playing book in the player and the highlighted book on home.
- Roku has no built-in blur. Idea to test on the device first: request a very small cover from the
  server, stretch it across the screen and darken it. Fall back to a plain gradient if it looks poor.

## Covers
Covers may be square or tall (the test books include 246x405). Always `scaleToFit`, set before the
image address; no backing box once loaded.

## Open points for then
- Where the mini player sits once home has a details area.
