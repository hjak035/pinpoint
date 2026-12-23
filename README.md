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
| `sat/` | NASA Blue Marble satellite imagery as a three-level tile pyramid, Web Mercator. `world.jpg` (2048², 400 KB) always loads; `m/` (4×4) and `f/` (8×8) tiles load only for the part of the world you zoom into. 23 MB in total, a fraction of it per visit. |
| `coastline.js` | Coastlines only — one merged landmass, no country borders — as SVG paths in a 1000×1000 unit space (`window.COASTLINE`). Drawn faintly over the imagery so edges stay crisp when the photography goes soft. |
| `serve.py` | The local server used for playing: static files plus a no-cache header. |
| `places.json` | 306 places: 191 capitals + 115 landmarks, each with coordinates, difficulty tier and a clue. |

## Playing it on this machine

Double-click **`open-pinpoint.command`**. It starts a local server in this folder, opens the
game in your browser, and keeps running until you close the Terminal window. **`play-pinpoint.html`**
is a bookmarkable shortcut: open it and it jumps to the running game, or tells you how to start it.

By hand it is `python3 serve.py` in this folder, then <http://localhost:8777>.
(There is also a `.claude/launch.json` for the Claude Code browser pane.)

**Use `serve.py`, not `python3 -m http.server`.** The stock server sends no cache headers, so
browsers apply heuristic caching and will happily keep showing you an old `index.html` — with its
old data files — long after you have rebuilt. `serve.py` adds `Cache-Control: no-cache`, which
costs nothing: unchanged files still answer `304 Not Modified` and are not re-downloaded.
For the same reason the launcher will not reuse a server that lacks that header; it leaves the
old one alone and takes the next free port.

The game cannot run straight from a `file://` page: it loads `places.json`, `coastline.js` and
the imagery tiles with `fetch()`, which browsers refuse to do for local files. Hence the small server.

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

1. **Satellite imagery** — `fetch_z6.py` pulls NASA's Blue Marble Next Generation from the
   [GIBS](https://gibs.earthdata.nasa.gov) WMTS service, which already serves Web Mercator tiles,
   at zoom 6 (4,096 tiles → a 16,384² world). `gibs_fetch.py` does the same for any zoom and
   stitches the result; zoom 5 gives the 8,192² master. `build_sat.py` then cuts the shipping
   pyramid in `sat/`. Blue Marble is public domain; it is cloud-free and has a near-black ocean,
   which is why it beats a live true-colour layer here.
   The deepest zoom (`MIN_VIEW_W` in `index.html`, ~12° across) is set by this imagery: zoom
   further and it would just be upscaled.
2. **Coastlines** — `conv_coast.py` turns [world-atlas](https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json)
   TopoJSON into `coastline.js`, from its merged `land` object so there are no internal
   borders: decodes arcs, projects to Web Mercator, simplifies with
   Ramer–Douglas–Peucker (ε = 0.1 units ≈ 4 km, eased off on small islands so atolls survive),
   unwraps longitudes so Russia/Fiji don't smear across the map, and closes Antarctica along
   the bottom edge.
3. **Capitals** — `caps.py` pulls every `PPLC` city out of the
   [GeoNames](https://download.geonames.org/export/dump/cities15000.zip) `cities15000` dump;
   `build_caps.py` keeps UN members, writes the clue from
   [world-countries](https://cdn.jsdelivr.net/npm/world-countries@5.1.0/countries.json)
   (subregion, landlocked, neighbours) and sets a difficulty tier.
4. **Landmarks** — `landmarks.tsv` (name, geocoder query, country, tier, clue) is run through
   Nominatim by `geocode.py` at 1 request/s; `fix.py` and `fix2.py` repair the handful that
   matched the wrong place (a street in Santiago called Ahu Tongariki, a Göreme in Bulgaria,
   a Hermitage in Pennsylvania).
5. **Checks** — `validate.py` asserts every landmark falls inside its country's bounding box;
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

Satellite imagery: NASA Blue Marble Next Generation, via NASA GIBS (public domain).
Coastlines: Natural Earth (public domain). Geocoding: OpenStreetMap contributors (ODbL).
