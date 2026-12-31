# `quelle/haus.json`

One file describes the house. The card, the workshop and the Blender scripts all read it.

**Coordinates:** meters, `[x, y]` or `[x, y, height]`. Origin at the outer south-west corner, x to the east, y to the north. Heights count from the floor of the level, except in `fensterlicht`, `aussenkamera` and `schilder`, where they count from the ground. If your house isn't aligned with the compass, pick the side closest to south as S and keep to it.

`example/quelle/haus.json` is a complete example.

| Key | Content |
|---|---|
| `sprache` | Language of the dashboard: `de` (default) or `en`. The card setting `sprache: en` overrides it. The workshop starts in this language, without it in the browser's, and can be switched on the page |
| `masse` | `breite` (x), `tiefe` (y) outside, `aussenwand`, `innenwand` thickness, `schnitt` height at which the walls are cut, `raumhoehe` ceiling, `geschoss` floor to floor |
| `stockwerke` | Levels from bottom to top: `id`, `name`, `sauger: true` where the vacuum drives. The first one opens by default. With one level there is no miniature, with three the miniature shows the next one |
| `raeume` | `id`, `name` on screen, `stock` level, `flaeche` polygon, `schild` label position, `lichtzone`, `bereich` area ID in Home Assistant (for the vacuum) |
| `lichtzonen` | Rectangles `[x0, y0, x1, y1]` where a zone's light may reach. Let them extend a little through open passages, the light fades out there. Every zone used in `raeume` needs an entry |
| `lampen` | `entitaet`, `raum`, `art`, `positionen` (one or more light points, an LED strip has start and end), `knopf` button position, at most 0.9 m high |
| `dinge` | Other devices on the map: `entitaet`, `raum`, `position`, optional `bestaetigen` (switches only after a second tap), `immer` (always visible), `name`. Kind, icon, text and controls follow from domain and `device_class`, see below |
| `waende` | Inner walls per level, `von` and `bis` along the center line, parallel to x or y. End them where they meet another wall. Outer walls appear on their own |
| `tueren` | `stock`, `wand`, `von`, `bis`, `art`: `tuer`, `offen` (open passage) or `haustuer`. For `tuer` also `band` (hinge side, equal to `von` or `bis`) and `auf` (`1` opens towards larger x or y, `-1` towards smaller) |
| `fenster` | `id`, `stock`, `wand`, `von`, `bis`, `unten`, `oben` |
| `rollos` | `entitaet`, `fenster`, `name`. Without any, the blinds page disappears. If only one level has blinds, the windows are drawn larger |
| `nachfragen` | Optional list of buttons that need a second tap after 0.6 to 5 seconds: `alle_zu` (close all blinds), `alle_auf` (open all). Default: none |
| `fensterlicht` | Windows that light up on the exterior image: `id`, `fenster`, `ort` of the light, `lampen` that switch it, optional `rollo` that hides it and `staerke` |
| `geraete` | Entities of the pages: lock, camera, smoke alarm, persons, console, weather, sun, power, price, car battery, car position, wallbox, vacuum |
| `fahrzeug` | Optional, for a car that reports more than its position: `kompass` and `offen`, see below |
| `kameraziele` | One per level under the level's `id`, plus places to fly to with a `name`: `stock`, `ziel`, `dreh` and `neig` in degrees, `abstand`, optional `symbol`. The side panel shows the lamps and `dinge` of the room that `ziel` lies in |
| `aussenkamera` | Camera of the exterior images: `ort`, `ziel`, `brennweite`, `sensor`, `breite`, `hoehe` |
| `schilder` | Points on the exterior image for the lock and car labels |

**`wand`** names a wall: `S`, `N`, `W`, `O` (east) for outer walls, `x4` or `y2.5` for the inner wall on that line. Use the number exactly as in `waende`.

**`art`** of a lamp: `decke` ceiling, `pendel` pendant, `wand` wall, `steh` floor lamp, `band` LED strip.

**`dinge`:** these kinds are known. Anything else shows its state only.

| Kind | Entities | Tap |
|---|---|---|
| Switch, fan | `switch`, `input_boolean`, `humidifier`, `fan` | switches, with `bestaetigen` it opens the controls |
| Blind | `cover` | opens up, stop, down, position |
| Gate | `cover` with class `garage`, `door`, `gate` | opens the controls, always needs a second tap |
| Climate | `climate`, `water_heater` (display only) | opens warmer, cooler, on, off |
| Media, vacuum | `media_player`, `vacuum` | opens the controls |
| Lock | `lock` | can only be locked here |
| Reporter | `binary_sensor`: window, door, motion, occupancy, smoke, gas, moisture … | shows the state |
| Value | `sensor`: temperature, humidity … | shows the value on the button |
| Action | `scene`, `script`, `button` | opens "Start" |

Up to 12 buttons per level are always visible. With more, the overview shows lamps, active devices and those with `immer`, the rest appears per room or filter (`VIEL` in `dinge.js`).

**`symbol`** of a camera target: a name from `S` in `quelle/gestaltung.js`, for example `tv`, `wasch`, `auto`, `lampe`, `thermo`, `stecker`, `spiel`, `tor`. Without it, `fernseher` gets the TV, `waschmaschine` the washing machine and everything else a camera. The target with the ID `fernseher` also shows the game console, if there is one.

**`fahrzeug`:** what a connected car (Tesla, for example) can add to the start screen.

- `kompass`: the heading in degrees the car reports when it is parked as in the normal exterior image. Needs a `device_tracker` in `geraete.auto` with the attribute `heading`. If the heading is more than 90° off, the picture with the car the other way round is shown (`…__auto_gedreht`, rendered along with `auto`). To find the number, let the user say which way the car is parked right now and read `heading`. Confirm with the history: if the last gear before parking was reverse, it was backed in.
- `offen`: list of `entitaet` and `name` for doors, windows, trunk and hood (`binary_sensor` or `cover`). If one is open, the label on start turns red and names it, and so does the energy page. Nothing gets opened from here.

A page with a rotatable 3D car is in [`examples/car-page`](../examples/car-page/README.md).

**`geraete`:** leave out what doesn't exist, nothing else to do. Its notices, labels, cards and buttons disappear, and so does a page that would be empty.

| Key | Entity | Shown on |
|---|---|---|
| `schloss` | `lock` of the front door | start (needs `schilder.schloss`), security |
| `kamera`, `rauch`, `personen` | `camera`, `binary_sensor`, list of `person` | security, notices on start |
| `konsole` | `input_boolean`, on means locked | security, TV camera target. Only then is there a PIN, `packen.py` writes one into `dashboard.json` |
| `wetter`, `sonne` | `weather`, `sun.sun` | start, sky and light. Without the sun the time of day decides |
| `verbrauch`, `preis` | `sensor` in W or kW, `sensor` in EUR per kWh | energy |
| `akku`, `auto`, `wallbox` | `sensor` in %, `device_tracker`, `switch` | energy, car and battery label on start (needs `schilder.auto`) |
| `sauger` | `vacuum` | rooms, on levels with `sauger: true` |

`preis` expects a sensor in EUR per kWh whose attribute `today` holds the prices of the day in equal steps.

After every change: `python3 bau/packen.py`. Walls, doors and windows also need `innen.py` and `aussen.py`.
