# Homeshelf privacy policy

_Last updated: December 2026_

Homeshelf is an unofficial Roku app for playing audiobooks from an
[Audiobookshelf](https://www.audiobookshelf.org) server that you or someone you know runs.
It is an independent project and is not made by Audiobookshelf or Roku.

**The short version:** Homeshelf talks only to your Audiobookshelf server. It has no accounts of
its own, no analytics, no advertising and no tracking, and the person who made it receives
nothing from your Roku.

## What the app keeps on your Roku
Homeshelf saves this in the Roku's own storage for the app, so you do not have to sign in each time:

- the address (or addresses) of your Audiobookshelf server and your user name on it;
- a sign-in token that your server gave the app. **Your password is never saved.** It is used once
  to sign in and then discarded;
- for each person using the app: the picture they chose, an optional PIN (kept only as a salted
  hash, not as the digits), and their display choices such as list or grid view;
- settings for the whole Roku, such as how long to wait before the screensaver starts.

Removing a user in the app, or signing out, deletes that person's saved details from the Roku.
Uninstalling the app removes everything.

## What the app sends, and to whom
Everything the app sends goes to **your Audiobookshelf server** at the address you entered, and
nowhere else:

- your user name and password, once, to sign in;
- requests for your libraries, books, covers and listening statistics;
- your listening position and the time you have listened, so your progress is kept in sync with
  the server and its other apps;
- a name for the app ("Homeshelf"), its version, and the identifier Roku gives each channel for
  the device, so the server can tell this player apart in its session list.

Your server's owner can see this, as they can for any Audiobookshelf app. Whether the connection
is encrypted depends on the address you use; Homeshelf warns you when you enter a plain `http`
address, because your password and token could then be read on the network.

## Your Roku email, only if you ask for it
On the sign-in screen, the User name box has an optional button, "Use my Roku email". If you press
it, Roku shows its own permission screen asking whether to share the email address of your Roku
account with Homeshelf. If you agree, the address is filled into the User name box so you do not
have to type it, and you can change it before signing in. Homeshelf does not save it, and it is
sent only if you then sign in with it, and then only to your Audiobookshelf server as your user
name. If you do not press the button, or decline, the app never asks Roku for it.

## What the app does not do
Homeshelf does not collect or send analytics, crash reports, advertising identifiers or location,
does not use third-party services, and does not share anything with the developer or any other
party.

## Children
Homeshelf is not directed at children and does not knowingly collect information from anyone.
The PIN feature is for keeping household members out of each other's books, not for security.

## Changes
If this policy changes, the new version will be published in the project's repository with a new
date at the top.

## Contact
Questions or concerns: please open an issue at
<https://github.com/jhuebel/homeshelf/issues>.
