# Pinpoint — the daily world geography game

A worldwide, English version of [polderprikker.nl](https://polderprikker.nl): five places a day,
click the world map where you think each one is, score up to 1,000 points a round.

**Play it: https://hjak035.github.io/pinpoint/**

(Also published as a Claude artifact, visible to its owner only:
https://claude.ai/artifact/5dRAGcbGexYMMn1sqwSnuy)

## Files served to the player

| File | What it is |
|---|---|
| `index.html` | The whole game: projection, map interaction, scoring, daily selection, screens. No build step, no framework. |
| `countries.js` | 241 country outlines as SVG paths, Web Mercator, in a 1000×1000 unit space (`window.COUNTRIES`). ~650 KB. |
| `places.json` | 306 places: 191 capitals + 115 landmarks, each with coordinates, difficulty tier and a clue. |

## Playing it on this machine

Double-click **`open-pinpoint.command`**. It starts a local server in this folder, opens the
game in your browser, and keeps running until you close the Terminal window. **`play-pinpoint.html`**
is a bookmarkable shortcut: open it and it jumps to the running game, or tells you how to start it.

By hand it is just `python3 -m http.server 8777` in this folder, then <http://localhost:8777>.
(There is also a `.claude/launch.json` for the Claude Code browser pane.)

The game cannot run straight from a `file://` page: it loads `places.json` and `countries.js`
with `fetch()`, which browsers refuse to do for local files. Hence the small server.

## How the game works

* **Daily set** — five places chosen from the date alone, so everyone gets the same ones:
  one tier 1, two tier 2, two tier 3, easy first. Each tier is one fixed shuffled order walked
  a little further each day, so a place only returns after its whole tier has been used
  (82 days for tier 1, ~52 for tier 2, ~61 for tier 3). Two places within 200 km never land on
  the same day.
* **Scoring** — `1000 × e^(−km/1200)`, full marks inside 25 km. 300 km ≈ 779, 800 km ≈ 513,
  2,000 km ≈ 189. Five rounds, so 5,000 is a perfect day.
* **Clues** — tier 3 (obscure) places always show their clue for free; on tier 1 and 2 a clue
  costs 150 points. Capital clues are generated from country data (region, landlocked,
  neighbours); landmark clues are written by hand.
* **Storage** — `localStorage` key `pinpoint.v1` holds today's game, history, streak and best.
  The day's five places are always recomputed from the date, never trusted from storage.

## How the data was built (`build/`)

Everything is reproducible; the scripts expect the source dumps in the working directory.

1. **Map** — `conv50.py` turns [world-atlas](https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json)
   TopoJSON into `countries.js`: decodes arcs, projects to Web Mercator, simplifies with
   Ramer–Douglas–Peucker (ε = 0.1 units ≈ 4 km, eased off on small islands so atolls survive),
   unwraps longitudes so Russia/Fiji don't smear across the map, and closes Antarctica along
   the bottom edge. Run: `python3 conv50.py 0.1`.
2. **Capitals** — `caps.py` pulls every `PPLC` city out of the
   [GeoNames](https://download.geonames.org/export/dump/cities15000.zip) `cities15000` dump;
   `build_caps.py` keeps UN members, writes the clue from
   [world-countries](https://cdn.jsdelivr.net/npm/world-countries@5.1.0/countries.json)
   (subregion, landlocked, neighbours) and sets a difficulty tier.
3. **Landmarks** — `landmarks.tsv` (name, geocoder query, country, tier, clue) is run through
   Nominatim by `geocode.py` at 1 request/s; `fix.py` and `fix2.py` repair the handful that
   matched the wrong place (a street in Santiago called Ahu Tongariki, a Göreme in Bulgaria,
   a Hermitage in Pennsylvania).
4. **Checks** — `validate.py` asserts every landmark falls inside its country's bounding box;
   `islands2.py` asserts every place has land drawn under it on the generated map. The 110m
   map left 29 island places floating in empty ocean, which is why the 50m one is used.
   Tuvalu is still missing from the outlines, so Funafuti was dropped from the pool.

## Changing the content

* **Add a place** — append to `places.json`: `n` name, `c` country, `la`/`lo` coordinates,
  `t` tier 1–3, `k` `capital` or `landmark`, `h` clue. Keep the tiers roughly 1 : 1.3 : 1.5 so
  the daily mix stays balanced, and check it has land under it.
* **Re-tier a place** — change `t`. Tier 3 gets its clue for free.
* **Tune difficulty** — `FALLOFF`, `PERFECT_KM`, `CLUE_COST` and `TIER_PLAN` at the top of the
  script in `index.html`.

Map data © OpenStreetMap contributors (geocoding) and Natural Earth (outlines, public domain).
