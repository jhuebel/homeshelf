# Homeshelf

Homeshelf: an unofficial Audiobookshelf audiobook player for Roku. Version 1 features are in; the visual redesign is under way.

Press **Left** on the first cover of a row (home or a grid) for the sidebar with libraries,
browsing and account actions.
Needs Audiobookshelf 2.26.0 or newer.

## Build and run
Needs Node.js, and `.env` filled in (see below). Run `npm install` once.

- `npm run deploy` - builds `src/` and installs the app on the Roku.
- `npm run deploy:test` - installs the unit tests; results appear in the log.
- `python3 tools/abs.py log` / `screenshot` - debug console / picture of the screen.

A deployed development build is pre-filled with the server addresses and user name, never the password.

## Player controls
Move between the on-screen buttons with the arrows and press **OK**. Select the progress bar
(Up from the transport buttons) to skip with Left and Right. **Back** keeps playing and returns
to browsing. These remote keys always work: **Play** pause/resume, **Rewind / Fast forward**
previous/next chapter, **Instant replay** back 10 s.

While browsing with a book playing, a mini player is shown in the top-right corner: **Play** pauses, **Instant replay**
opens the player, and **Up** past the top selects the mini player (top right).

## Device tests (milestone 0, in `spike/`)
Results are in `docs/device-findings.md`.
1. `cp .env.example .env` and fill it in (use a non-admin test user).
2. `python3 tools/abs.py probe`   - checks the server, picks test books, saves responses to `captures/`.
3. `python3 tools/abs.py deploy`  - sideloads `spike/` to the Roku.
4. `python3 tools/abs.py log`     - shows the Roku debug console.

The deployed test app holds a one-hour access token, not your password. Redeploy when it expires.

## Test app controls
| Button | Action |
|---|---|
| Up / Down, OK | choose a test and start it |
| Right / Left | seek 10 minutes forward / back (multi-file books: Right jumps to 15 s before the end of the file) |
| Fast forward / Rewind | next / previous track |
| Play | pause / resume |
| * | toggle forced transcode (HLS), while on the book list |
| Up / Down | during a speed test: faster / slower |
| Instant replay | speed test of the current book through a Video node |
| Back | stop |
