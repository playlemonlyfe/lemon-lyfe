# Lemon Lyfe

Kid crews, lemonade stands and turf wars. A multiplayer, phone-first strategy game.

Lemon Lyfe is a phone app (Android first, iPhone later). The website is a landing page with links to the stores,
the policy pages and `app-ads.txt`; it no longer runs the game.

## The game

- `src/sugar-corners.html` is the game source, `src/ll_backend.js` connects it to Firebase.
- Build with `python3 src/build_standalone.py src/firebase_config.json`. It writes `build/game.html` (not committed).
- The Android app (`app/`) runs that build for you: `cd app && npm run web` builds the game and copies it into the app.
  GitHub Actions does the same on every push to `main` that touches `src/` or `app/`.
- Lemon Lyfe is for players 16 and older. On first open the app asks for a birthdate (`ageGate` in `src/ll_backend.js`),
  before any guest account is made. Under-16s are blocked on that device until the month after they turn 16. The birthdate
  is never stored or sent: the device keeps only `ll-age` in local storage (`16` or `u16:YYYY-MM`). Ads wait for the answer.

- Lost connections: orders are kept on the phone (`ll-unsent-<CODE>` in local storage) until the server confirms them, and are
  sent again by themselves when the signal returns or the app is reopened. See "sending orders" in the game source.
- Android back button: `goBack` in the game source closes what is open on top, then goes back a step or a screen. A new pop-up
  needs its cancel action added to `BACK_CLOSE`.

## The website

- `index.html` (landing page), `404.html`, `privacy.html`, `terms.html`, `support.html` and `delete-account.html` are
  all written by `python3 site-pages-build.py`. Edit the text there, not in the HTML files.
- When the Google Play listing is live, put its link in `PLAY_URL` in `site-pages-build.py` and rerun it.
- `img/hero.svg` is the title-screen art taken from the game; `img/board.webp` is a picture of the board.
- The site lives at https://playlemonlyfe.com (`CNAME`). In-app invites share `playlemonlyfe.com/?g=CODE`; the landing page shows that
  code with steps to join.
- `version.txt` stays at `000000000000`: phones that still have the old web game open see a new version and reload
  onto the landing page.

## Server (Firebase Cloud Functions)

`functions/` runs each game's night on Firebase instead of on a player's phone:

- `onOrders`: when a player sends orders and everyone is in, runs the night.
- `tick`: every minute, runs any game whose turn timer has run out.
- `onAct`: players' requests (open, join and set up a lobby; alliances, conceding). Players never write a game themselves.
- `onState`: tags each game with its next deadline so `tick` can find it.

The rules are not copied by hand: `src/make_engine.py` copies them out of `src/sugar-corners.html`
into `functions/engine_src.js`. Run it whenever the game rules change, then redeploy.
Players' orders are rebuilt from known fields before a night runs (`cleanOrders` in `functions/night.js`), so add any new
order field there too. `cd functions && node test.js` plays a short game through the server code offline.

To try the game on a computer, open `build/game.html?mock=1` in a browser (`&tester=1` shows the test controls).

The game only hands nights to the server when `src/site_options.json` has `"serverNights": true`.

### Deploying (from Google Cloud Shell, nothing to install)

1. Open https://console.cloud.google.com, pick the lemon-lyfe project, and click the Cloud Shell icon (top right).
2. Paste:

```
git clone https://github.com/playlemonlyfe/lemon-lyfe.git && cd lemon-lyfe
firebase login --no-localhost
bash deploy.sh
```

To update later: `cd ~/lemon-lyfe && git pull && bash deploy.sh`

`deploy.sh` runs the tests, then deploys the functions, the database rules and the indexes.

## Database rules

`firestore.rules` is the live rule set: anyone signed in (guest or Google) can play, players only write their own
orders and requests, and each player can only read their own orders. `deploy.sh` publishes it along with the functions.
Testers (who see the test controls) have a `testers/<player id>` document, added by hand in the console.

## Nicknames

Nicknames are checked on the server (`functions/names.js`): 3 to 16 characters, a profanity list that catches
look-alike spellings, our own extra word list, an allow list for real names, and reserved names. Players can tap
**Report** next to a nickname in a lobby or the Join Game list. Reports wait in the `reports` collection, and a name
3 different players report is hidden straight away. To look after them, in Cloud Shell in the `functions` folder:

    node moderate.js reports            # reported names, most reported first
    node moderate.js reset "Name"       # take it off the player and block it for everyone
    node moderate.js dismiss "Name"     # the name is fine: clear its reports
    node moderate.js unblock "Name"     # let a blocked name be picked again

(If it can't find credentials, run `gcloud auth application-default login` once.)
