# Milestone 0 device findings

Observed 2026-12-05 on a Roku 4660X, Roku OS 16.0, Audiobookshelf 2.38.0 over HTTPS.
One device and two books; treat as observations, not guarantees.

## Playback
- 12.5 h single m4b, direct play: start about 0.8 s; 10-minute seeks about 0.5 s (tested to 1 h in).
- 126-file MP3 book: files hand over on `finished`, with about 0.9 s before the next one plays.
  To try: a playlist (`contentIsPlaylist`) to shorten the gap.
- HLS transcode of the m4b plays and seeks (about 0.4 s). No transcode-only format was available.
- Very large audiobook files can fail to play directly with error -5: the player cannot open a file
  whose index (the `moov` section of an m4b) is many megabytes. One that worked had a 3.8 MB index, ones
  that failed had 5.8 MB and 12.5 MB. A mono 22 kHz or optimized copy plays directly.
- The server answers a transcode request with the playlist at once, but the first segment returns 404
  until ffmpeg has made it: 1 to 2 s for a small book, about 12 s for a very large one. The player gives
  up on a 404, so the app waits for that segment before it starts the player.
- `/public/session/:id/track/:index` and `/hls/...` answered without a token.

## Playback speed
- `Audio` has no `playbackSpeed` field. `Video` does (undocumented as far as we found).
- Measured about 1.5x at 1.5 and 1.99x at 2.0. Other steps from 0.75 to 1.75 were audibly different
  but not cleanly measured.
- Changing the value during playback is ignored. Recreating the player with `playStart` and setting
  the speed once playing works, with a pause of about 1 s.
- Right after such a restart `position` can still read 0. Do not sync progress until it catches up.
- During `Video` playback Roku keeps the `*` button for its own menu.

## Screensaver
- Appears during both `Audio` and `Video` playback, and audio keeps playing (confirmed on the TV).
- Decision: use `Video` for all playback.

## Server and request notes
- `playMethod`: 0 = direct play, 2 = transcode.
- BrightScript lowercases unquoted object keys. Quote every JSON key sent to the server.

## SceneGraph note
- The same applies to `onChange` on any `node` field: it fires again when fields inside the referenced
  node change. This caused an endless reload of the user list (and duplicate observers on the player).
  Such handlers must act once.
- Writing a field on a node that is held in another node's `node` field re-notifies observers of the
  holder. `ApiTask` therefore skips requests that already have a reply (it looped without this).

## Focus and key handling (confirmed in the app log)
- `setFocus(true)` on a parent does not take focus back from its focused child. Keep a separate
  focusable node and focus that.
- The OK press that selects a list item can also reach the screen's `onKeyEvent`. If the handler has
  already hidden the list, ignore that OK or it acts twice (here it paused right after a seek).
- Pausing just after a seek could leave `Video` stuck buffering (observed once, cause inferred).

## Grid slots (All books)
Time to create empty slots on the render thread with `createChildren`, and memory used (4660X):

| Books | Time | Approx. memory |
|---|---|---|
| 1,000 | 29 ms | 2 MB |
| 10,000 | 0.30 s | 10 MB |
| 20,000 | 0.61 s | 20 MB |
| 50,000 | 1.5 s | 60 MB |

Not measured: slower Roku models, and the extra memory of filled slots (kept once loaded).

## Lists and the console
- `LabelList` accepted `SECTION` groups but drew no section titles, so the sidebar is drawn by hand.
- After a network dropout the Roku can keep the old console connection and refuse new ones
  ("Console connection is already in use") until it expires, which hides crash messages for a while.

## Still to test
- Token refresh after more than an hour of playback, and recovery after a server restart mid-book.
- Speed across a file change.
- Plain HTTP (`ABS_HTTP_URL` was blank; deferred to milestone 1).
- Cause of intermittent "No route to host" between the dev computer and the Roku.
