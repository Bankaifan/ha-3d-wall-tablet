# Building a house from this kit

You are helping someone turn their house into a Home Assistant dashboard. `example/` is a finished, tested house. Copy it and change it. Don't start over.

The user is probably not a programmer. Answer in their language and in plain words, tell them what to do with exact clicks and file names, and never ask them to edit code.

`prompt/en.md` describes the expected result in full, including design, safety and tests. It applies here as well. Read it once before you start.

## Privacy

- The user's house lives in `house/`, their material in `my-home/`. Both are ignored by git. Never commit, push or publish them, and never move their content into tracked files.
- Never write PINs, tokens or addresses into code or replies.

## Order

1. **Read** `my-home/`, then `docs/house-json.md`. Run the example once, look at every page.
2. **Copy:** `cp -r example house`. Work only in `house/` from here on, all commands below run in that folder.
3. **Take stock of Home Assistant, read only.** If `my-home/home-assistant.json` exists (it may have ended up as `.json.txt` or `.rtf`), run `python3 bau/geraete_laden.py ../my-home/home-assistant.json`. It writes `ha/states.json` and `ha/areas.json`. If you are connected through MCP and the server can render templates, run `my-home/export.jinja` unchanged, save the result as `my-home/home-assistant.json` and load it the same way. Use nothing but reading tools for this. With other access, write the same format: `state`, `attributes`, `bereich` (area ID), and if you know them `kategorie` (`config`, `diagnostic`) and `versteckt`. Without either, walk the user through step 3 of the README. If Home Assistant refused the template because the output is too large (256 KB), give the user copies of `export.jinja` that each contain a part of the list `arten`, and pass all results to `geraete_laden.py` in one call. The export has only a few attributes: ask whether the price sensor has `today`, and add sample values to `ha/states.json` if you need them for a preview. `ha/services.json` only lists what the example uses, extend it if you need more. Never switch anything.
4. **Check the plan** for contradictions: doors next to stairs and furniture, rooms without access, blinds without a window. Ask all questions at once.
5. **Describe the house** in `quelle/haus.json`. Guess no positions: leave unknown lamps out, the workshop lists them. Leave `dinge` (other devices) empty, the user picks them in the workshop. Leave out of `geraete` what doesn't exist, its cards and empty pages disappear on their own. Set `sprache`.
6. **Furniture and exterior** in `bau/innen.py` and `bau/aussen.py` (see below). `examples/bungalow/` has tested code for a gable roof, solar panels, a carport, a street and a single level. Take what fits.
   If the car integration reports a heading or open doors, fill in `fahrzeug` (`docs/house-json.md`). A page with the user's own 3D car model is optional, see `examples/car-page/README.md`.
7. **Show drafts** and get corrections before you render for hours:
   ```
   python3 bau/innen.py 4 512 && python3 bau/packen.py netze
   python3 bau/aussen.py sommer tag 8 0.4 basis      # writes roh/entwurf_sommer_tag.png
   ```
8. **Workshop:** `python3 bau/werkstatt.py`, hand over `werkstatt/werkstatt.html`. Take the result back with `python3 bau/uebernehmen.py stand.json`. It refuses lamps that are outside their room and results that belong to an older `haus.json`, so don't edit `haus.json` while the user is working there. Check its hints about `fensterlicht`.
   The start screen still shows the example's house at this point. Before you show pages, replace it: `python3 bau/aussen.py sommer tag,nacht 8 1 && python3 bau/packen.py bilder` (a few minutes).
9. **Adapt the pages** in `quelle/seiten.js` and `quelle/karte.js`: only pages the user wants. Missing devices, empty pages and the languages German and English need no code. Another language is one more object in `quelle/texte.js`, missing texts fall back to English. Never write visible text into the other files, the tests look for it. `ha/namen.en.json` only translates the names of the example house for the simulated page and the workshop, replace its content with `{}` in `house/`.
10. **Final render,** see "Commands". Then adapt and run the tests, look at every page by day and by night.
11. **Deliver** (see below) and say honestly what was not tested.

Show the user every stage. If they don't answer, make the obvious choice, note it as an assumption and continue.

## Later changes from the workshop

The workshop is not a one-time step. When the user says "apply my changes" or pastes a workshop text:

1. Save it as `stand.json` and run `python3 bau/uebernehmen.py stand.json`. It updates `haus.json`, bundles the dashboard and rebuilds the workshop. Nothing gets rendered.
2. If it refuses, tell the user what doesn't fit. Don't force it with `--trotzdem` without asking.
3. Read the note it prints. Moved walls or furniture need changes in `haus.json` or `bau/` and a new render. Say so before you start.
4. Deliver the changed files with the new version number and hand over the rebuilt workshop.

If you can publish private pages with storage you can read (artifacts, for example), publish the workshop there, keep its state in that storage and update the same page every time. Then the user doesn't have to copy anything. Keep the page private, it shows the floor plan.

## What to change where

| Change | File | Render again? |
|---|---|---|
| Lamp, room name, label, camera target | `quelle/haus.json` | no |
| Other devices on the map (sockets, blinds, climate, sensors …) | `quelle/haus.json`, `dinge`, best through the workshop | no |
| Which services a kind of device may call | `quelle/dinge.js` | no |
| Language of the interface | `quelle/haus.json`, `sprache` (`de`, `en`) | no |
| Wording, another language | `quelle/texte.js`, for dashboard and workshop | no |
| Entities (lock, vacuum, price, car …) | `quelle/haus.json`, `geraete` | no |
| Parking direction, open doors of the car | `quelle/haus.json`, `fahrzeug` | no, if the exterior was rendered with this version |
| Walls, doors, windows, levels | `quelle/haus.json` | interior and exterior |
| Furniture, floors, stairs | `bau/innen.py`: one function per level, listed in `STOCK` | interior |
| Roof, facade, front door, car, garden, surroundings | `bau/aussen.py`: function `bau`, bounding boxes for car and light chain in the main part | exterior |
| Colors and font of the interface | `quelle/gestaltung.js` | no |
| Pages | `quelle/seiten.js` | no |
| Taps and service calls | `quelle/karte.js` | no |
| Sky, weather, season | `quelle/himmel.js` | no |

`innen.py` and `aussen.py` contain the example's furniture and house as plain coordinates. Rewrite those parts completely and keep the tools: `box`, `zyl`, `stuhl`, `tuerblatt`, `fenster`, materials, trees, lighting, baking, rendering. Walls, windows and doors come from `haus.json` on their own.

`tests/bilder.py` reads rooms, pages and devices from `haus.json`. `tests/test_karte.py` checks this one house by entity and room. Rewrite the names and expectations, keep the kind of check. A test that no longer fits gets adapted, not deleted.

## Commands

Once: `pip install -r requirements.txt` and `playwright install chromium`, best in a virtual environment outside `example/` and `house/`. Python has to be 3.13, Blender's module (`bpy`) exists for no other version, and only for Windows, Linux on x86-64 and Macs with an Apple chip. On Windows the command is usually `python` or `py -3.13` instead of `python3`.

```
python3 bau/innen.py 64 2048                      # interior, final quality
python3 bau/aussen.py sommer,winter,schnee tag,trueb,nacht 64 1      # exterior, all layers, slow
python3 bau/seepunkte.py                          # glitter on water, only if there is a lake, before packen.py bilder
python3 bau/packen.py bilder netze                # bundle, set version numbers, write ha/config/
python3 bau/packen.py                             # code and haus.json only, takes seconds
python3 bau/werkstatt.py                          # workshop page
python3 bau/uebernehmen.py stand.json             # workshop result into haus.json, dashboard and workshop
python3 server.py 8123                            # then http://127.0.0.1:8123/ha/index.html?ein=1, in English with &sprache=en
python3 tests/test_karte.py 8123                  # needs the running server
python3 tests/test_werkstatt.py                   # works in a copy, needs no server
python3 tests/bilder.py /tmp/pictures 8123 en     # screenshots of all pages, needs the server on 8123
```

`packen.py bilder` takes exterior images rendered at scale 1 and lists everything it leaves out. Seasons: `fruehling sommer herbst winter schnee`. A missing season falls back to a similar one.

Rendering time on 2 processor cores at full size: 1 to 4 minutes per exterior image, about 10 seconds per layer, so roughly 40 minutes for three seasons in all lights. Fewer samples (24 instead of 64) are fine for trials. The minimum is one season by day and at night, everything else falls back to the closest image.

## Limits

- Up to 32 light points per level lit at the same time, 31 rooms in total that can be selected, 32 materials, outer dimensions up to 32 m.
- Coordinates: meters, origin at the south-west corner, x to the east, y to the north.
- Plain JavaScript and WebGL2. No libraries, no files from the internet at runtime.

## Deliver to Home Assistant

Create a new dashboard, don't touch existing ones, and switch nothing while looking at it.

1. Copy `ha/config/www/hausmodell/` to `config/www/hausmodell/`. Binary files first, `karte.js` last. Many tools can only write text; then use the File editor app or a network share, or tell the user which files go where.
2. Add the dashboard resource from `ha/config/dashboard.json` (type module, including `?v=`). Replace the number after every `packen.py`.
3. New dashboard with one view of type `panel` and the card `custom:hausmodell-karte`. If there is a game console (`geraete.konsole`), put a PIN of the user's own there instead of the generated one, and tell them where it is. Without a console no PIN is needed.
4. Nothing from `quelle/`, `bau/`, `roh/`, `werkstatt/` or `my-home/` belongs in `www/`, because that folder is readable without a login.

## Glossary

haus house, raum room, stock(werk) level, lampe lamp, knopf button, schild label, lichtzone light zone, wand wall, tür door, ding device on the map, schnitt cut height, geschoss floor-to-floor height, tafel side panel, leiste navigation bar, scharf armed (waiting for the second tap), entwurf draft, fenster window, rollo blind, gerät device, kameraziel camera target, bau build, quelle source, packen bundle, prüfen check, werkstatt workshop, übernehmen apply.
