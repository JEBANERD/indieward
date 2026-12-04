# Lantern Moth: an open test game for IndieWard

A tiny browser game (HTML5 canvas, no engine, no build step) made to dogfood IndieWard from start to finish (card P1-04). You fly a moth between six lamps and light them all before your glow runs out.

Everything is open: the code is MIT like the rest of this repo, and the art, music and trailer come from `make_assets.py`, so there are no third-party assets and no licence questions.

| What | File | IndieWard category |
| --- | --- | --- |
| Background, sprites | `game/assets/art/night.png`, `moth.png`, `lamp.png` | art |
| Store cover (630 × 500) | `media/cover.png` | art |
| Music (32 s, WAV) | `game/assets/audio/theme.wav` | audio |
| Trailer (15 s, 720p MP4) | `media/trailer.mp4` | video |
| Game code | `game/game.js` | code |
| Dialogue and UI text | `game/locale/en.json` (also where the traps go) | text |
| Store description | `store-page.md` | text |

Needs Python 3.10+ with IndieWard installed (`numpy` and `pillow` come with it) and FFmpeg for the trailer.

## Make it

Copy this folder somewhere outside the repo first (the commands below run from the repo folder and copy it next to the repo). IndieWard keeps its vault in the game folder, and trap injection edits `game/locale/en.json`.

```powershell
Copy-Item -Recurse examples\lantern-moth ..\lantern-moth
Set-Location ..\lantern-moth
python make_assets.py
python export.py
```

`export.py` writes `export/lantern-moth-web/` and `export/lantern-moth-web.zip` (index.html at the root, ready for itch.io). To play locally: `python -m http.server -d game 8000`, then open http://localhost:8000. (Opened straight from disk, the game shows text keys instead of text, because browsers block reading the locale file.)

## Dogfood run (P1-04, about 30-45 min)

1. `indieward doctor`: fix anything it marks as required.
2. `indieward init --name "Lantern Moth" --creator "<your legal name or studio>"`. Note the `IW-....` code it prints.
3. itch.io page: log in to https://itch.io, then **Upload new project** (https://itch.io/game/new).
   - Title `Lantern Moth`, project URL `lantern-moth`, Kind of project **HTML**.
   - Uploads: **Upload files** → `export/lantern-moth-web.zip`, then tick **This file will be played in the browser**. Viewport 1280 × 720.
   - Description: paste the text from `store-page.md`, plus the `IW-....` code on its own line.
   - Cover image: `media/cover.png`. Visibility **Public**, then **Save**.
   - (To keep the page private, leave it as **Draft** and use step 4b instead.)
4. Verify you own the page:
   - a. Public page: `indieward verify page --store itch --url https://<you>.itch.io/lantern-moth`
   - b. Draft page: itch.io → Settings → API keys → Generate new API key, then `indieward verify itch-key --url https://<you>.itch.io/lantern-moth --key <key>`. The key is used once and not stored; revoke it afterward if you like.
5. `indieward published <today, YYYY-MM-DD>` if you made the page public.
6. Register the work:

   ```powershell
   indieward register game/assets/art media/cover.png --category art
   indieward register game/assets/audio/theme.wav --category audio
   indieward register media/trailer.mp4 --category video
   indieward register game/game.js --category code
   indieward register store-page.md game/locale/en.json --category text
   ```

7. `indieward cert`: the signed, timestamped certificate.
8. Traps for the next build:

   ```powershell
   indieward traps new --label "web 1" --engine web
   indieward traps inject --build <build id> --into game/locale/en.json
   indieward traps inject --build <build id> --into game/locale/en.json --apply
   ```

   The first `inject` only shows the diff: a few extra keys the game never reads.
9. `python export.py`, then `indieward build register --build <build id> export/lantern-moth-web`. It should report the traps found.
10. Listen and look: play `indieward_out/` → the watermarked `theme.wav` all the way through, and open the watermarked `night.png` and `cover.png` at 100% zoom next to the originals. Note anything you can hear or see.
11. Optional: upload the new zip to the itch.io page so the live build carries the traps.

Write down every place you got stuck, every unclear message and anything that took longer than it should, then open an issue with those notes. `@claude` turns each one into a card.

## Remove it afterward

Delete the itch.io page (Edit game → Delete) if you don't want it up. The vault stays in the copied folder's `.indieward/`; delete the folder when you're done.
