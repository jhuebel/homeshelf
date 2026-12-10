<p align="center">
  <img src="docs/homeshelf-icon.png" alt="Homeshelf app icon: six coloured books on a shelf, with the name Homeshelf below" width="320">
</p>

An **unofficial** [Audiobookshelf](https://www.audiobookshelf.org) audiobook player for Roku.
Browse your library and listen from the couch, with your progress kept in sync with the server.

> Homeshelf is an independent project. It is not made by, affiliated with, or endorsed by
> Audiobookshelf or Roku. "Roku" is a trademark of Roku, Inc.

If you enjoy Homeshelf, you can support its development:

<a href="https://buymeacoffee.com/jhuebel"><img src="https://img.shields.io/badge/Buy_Me_A_Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me A Coffee"></a>

## Features
- Sign in with a server address (a home-network address and a remote one, if you have both)
  and your Audiobookshelf user name and password. Several users can share one Roku, each with
  an optional four-digit PIN and a picture of their choice.
- **Who is listening?** lists the users on the right of the screen with **Add user** at the bottom,
  which swaps the list for the sign-in form. Press * on a user to remove them from the Roku.
  Removing a user only forgets their sign-in here: it does not touch the server or their progress.
- Home shelves (Continue Listening, Recently Added and more), all books, series, authors,
  collections and search, with covers, descriptions and your progress. Books and series show how
  far through you are, and series are listed in natural order (Book 2 before Book 10).
- **Grid or list.** Choose in **Settings** whether books, series, authors and collections are shown as
  a grid of 4, 5 or 6 columns or as a list with the author, series, narrator and length.
- Press * on any list, or open a book, for its options: play or resume, go to its series or author, and mark it finished, not finished, or not started.
- **Your stats** (in the sidebar, under your name) shows the listening stats Audiobookshelf keeps for you:
  your streak, days listened and total time, the last seven days drawn as books on a shelf, the
  week's figures and your recent sessions. It was inspired by the Your Stats page in
  [ABSTV](https://github.com/thedavidhoffman/abs-tv-roku), another Roku app for Audiobookshelf.
- Smart rewind when you resume after a pause, and an "Up next" prompt for the next book in a series.
- Playback with chapters, bookmarks, a sleep timer, speed from 0.75x to 2x, and your position
  saved to the server as you listen, and again whenever you pause. The player shows the codec,
  bit rate and channels of the file, and a clock. Keep browsing while a book plays: the mini
  player shows what is playing, with the remote's own symbols for its buttons, and a long title scrolls.
- **Afterglow**, a screensaver for dark rooms and OLED screens. After the time you choose without a
  button press it fades to black and a very blurry glow in the colours of the cover drifts across the screen,
  leaving most of the pixels off. It runs when a book is playing, paused or not loaded, and any button
  brings the app back. Set the delay (or Off) in Settings.
- **Switch user** and **Sign out** ask first when a book is playing, then stop it and save your place.
- A sidebar (press **Left**) with your library, browsing, your stats, settings and account.
  With more than one library, the top row shows the current one and opens a list to switch.
- Plays a book when Roku asks for it, from a voice request or a link.

## Screenshots
| | |
|---|---|
| ![Home](docs/screenshots/home.jpg) | ![Sidebar](docs/screenshots/sidebar.jpg) |
| **Home**: details of the highlighted book above your shelves | **Sidebar**: browsing, your stats, settings and account (press Left) |
| ![Book details](docs/screenshots/details.jpg) | ![Player](docs/screenshots/player.jpg) |
| **Book details** with resume or start over | **Player**: chapters, speed, sleep timer, bookmarks, and the file's codec, bit rate and channels |
| ![Series](docs/screenshots/series.jpg) | ![List view](docs/screenshots/list-view.jpg) |
| **Series** as a grid, with the mini player and the clock | **List view**: author, series, narrator, length and progress |
| ![Search](docs/screenshots/search.jpg) | ![Settings](docs/screenshots/settings.jpg) |
| **Search** with the on-screen keyboard (or your voice remote) | **Settings**: the library view, picture and PIN for you, and the screensaver delay for the Roku |
| ![Your stats](docs/screenshots/stats.jpg) | ![Screensaver](docs/screenshots/screensaver.jpg) |
| **Your stats**: streak, the week as books on a shelf, and recent sessions | **Afterglow**: a slow glow in the cover's colours on true black |
| ![Users](docs/screenshots/users.jpg) | ![Sign in](docs/screenshots/sign-in.jpg) |
| **Who is listening?** with a picture and optional PIN for each user | **Sign in** (Add user) with the server, user name and password |
| ![Remove user](docs/screenshots/remove-user.jpg) | ![Switch user](docs/screenshots/switch-user.jpg) |
| **Remove a user** by pressing * on them | **Switch user** while a book plays: it stops and your place is saved |

User names and servers in the screenshots are examples, and the book covers belong to their respective owners.

Needs Audiobookshelf **2.26.0 or newer**. Homeshelf was developed against 2.38 on a Roku Ultra,
so other servers and models are less tested.

## Controls while listening
Move between the on-screen buttons with the arrows and press **OK**. Select the progress bar
(Up from the transport buttons) to skip with Left and Right. **Back** keeps playing and returns
to browsing. These remote keys always work: **Play** pause/resume, **Rewind / Fast forward**
previous/next chapter, **Instant replay** back 10 s.

While browsing with a book playing, a mini player is shown in the top-right corner: **Play** pauses,
**Instant replay** goes back 10 s, and **Up** past the top selects the mini player (then **OK**
opens the player).

## Install on your Roku
Homeshelf is available in the
[Roku Channel Store](https://channelstore.roku.com/details/e13d0ca6d024b11ebef6b67e730a0b49:a5e1b27a6d111bb6ba01847a64f9260b/homeshelf).
Add it from that page, or search for **Homeshelf** in the store on your Roku.

### Sideloading
You can also install a release by hand, which needs a Roku in developer mode (free, and it doesn't
affect your other channels).

1. **Turn on developer mode.** On the Roku remote press Home three times, Up twice, then
   Right, Left, Right, Left, Right. Enable the installer, set a password, and note the Roku's
   IP address (also under Settings > Network > About).
2. **Download** the `homeshelf-<version>.zip` file from the [latest release](https://github.com/jhuebel/homeshelf/releases/latest).
3. On a computer on the same network, open `http://<your-roku-ip>` in a web browser and sign in
   with user name `rokudev` and your password.
4. Choose **Upload**, pick the zip, and press **Install**. Homeshelf starts straight away and
   appears at the end of your Roku's channel list.

A Roku keeps only one sideloaded app at a time, so installing another one replaces Homeshelf.
Your users and PINs stay on the Roku when you update by installing a newer zip.

## Building and running
Homeshelf is a Roku SceneGraph app written in [BrighterScript](https://github.com/rokucommunity/brighterscript).
You need a Roku in [developer mode](https://developer.roku.com/docs/developer-program/getting-started/developer-setup.md),
Node.js and Python 3 (the helper script uses only the standard library).

1. `npm install`
2. `cp .env.example .env` and fill it in. Use a **non-admin** test user. `.env` is never committed.
3. `npm run deploy` builds `src/` and installs it on the Roku. A development build is
   pre-filled with the server addresses and user name from `.env`, never the password.
4. `npm run deploy:test` installs the unit tests ([Rooibos](https://github.com/rokucommunity/rooibos));
   results appear in the debug console.
5. `python3 tools/abs.py log` shows the debug console, and `screenshot` saves a picture of the screen.
6. `npm run package` builds the release zip (`out/homeshelf-<version>.zip`) for sideloading.

`python3 tools/abs.py probe` checks your server and saves redacted sample responses to `captures/`.
The art (icons, avatars, splash) is drawn by `python3 tools/make_avatars.py` (needs Pillow) and
`tools/make_art.py`.

## Branching
Homeshelf follows git flow.
- `main` holds released code only. Every commit on it is a release and is tagged `vX.Y.Z`.
- `develop` is where finished work comes together for the next release.
- `feature/<name>` branches start from `develop` and merge back into it with `git merge --no-ff`.
- `release/X.Y.Z` branches start from `develop` to bump the version and fix last problems.
  They merge into `main` (tagged `vX.Y.Z`, with the release zip attached on GitHub) and back into `develop`.
- `hotfix/X.Y.Z` branches start from `main` for urgent fixes and merge into both `main` and `develop`.

## Project notes
- `docs/device-findings.md`: what was measured on a real Roku (playback, seeking, speed, screensaver)
  and the pitfalls found along the way.
- `docs/design.md`: the visual design decisions.
- The version number is set in `src/manifest` (and `package.json`); the app reads it from the manifest to show it in the sidebar and to tell the server.
- `spike/`: the throwaway test app used to check what the Roku can do before the real app was built.

## Privacy and terms
Homeshelf talks only to your own Audiobookshelf server and sends nothing to anyone else. Read the
[privacy policy](docs/PRIVACY-POLICY.md) and the [terms of use](docs/TERMS-OF-USE.md).

## License
[MIT](LICENSE).
