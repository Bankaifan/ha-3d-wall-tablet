# A page with your own car in 3D

Optional building block: a car you can rotate and zoom, with doors, trunk, hood, windows, charging cable, lights and seat heating that follow the sensors of your car integration. It is separate from the example houses, because it needs a 3D model of **your** car.

**There is no car model in here.** You need a `.glb` file you are allowed to use: one you made yourself, one with a fitting license, or one you keep at home for private use only. Put it into `my-home/` (git ignores that folder) and don't upload it anywhere.

| File | What it does |
|---|---|
| `auto_packen.py` | Turns the `.glb` into three small files (1 to 2 MB for a detailed model) |
| `zuordnung.example.json` | Tells it which part of the model is which door, lamp or seat |
| `auto3d.js` | Draws the car. Plain WebGL2, no library, draws only when something moves |
| `index.html` | Test page with a slider for every part |
| `test.py` | Tests both with a car made of boxes: `python3 test.py` |

## For the AI: steps

1. **Look at the model:** `python3 auto_packen.py ../../my-home/car.glb` lists nodes (`*` = has geometry), materials and animated nodes. Draco or Meshopt compression has to be removed in Blender first.
2. **Write the mapping** as `my-home/zuordnung.json`:
   - `teile`: node name → `vl` `vr` `hl` `hr` (doors: front/rear, left/right), `fvl` … `fhr` (their windows), `frunk`, `heck` (trunk), `klappe` (charge flap), `kabel` (shown only while plugged in). Everything below a node moves with it.
   - How it opens: `zeit_offen`, the second of the model's own animation in which everything is open, or `oeffnen`: axis and degrees around the node's own origin.
   - `lack`: material prefix → color (linear RGB) or `null` to keep the model's. `lampen`: glowing materials, they need an emissive texture. `lampenglas`, `weglassen` (license plates!): prefixes.
   - `leuchten`: node prefix → light group: 0 headlights, 1 tail lights, 2 brake, 3/4 indicators left/right, 5 reverse, 6 fog, 7/8 front seats, `"rueckbank"` rear seats, 12 steering wheel, `"rad"` wheels, 17 screen, 18 charge port, 19/20 windshield/rear window. `[0, 1]` splits a node into front and rear.
   - The model has to be in meters with y up, the front towards −z and the wheels on y = 0. Fix it with `drehen` (degrees), `skala`, `schieben`.
3. **Pack and check:** `python3 auto_packen.py car.glb zuordnung.json ziel/`, start `python3 -m http.server` in this folder and open `http://127.0.0.1:8000/?ziel=ziel/`. Move every slider and compare left and right with the real car.
4. **Add the page** to the card in `house/`: copy `auto3d.js` to `quelle/`, deliver it and the three packed files through `packen.py`, add a page to `seiten.js` with a canvas and open it from the car label. In short:
   ```js
   const auto = new Auto3D(canvas, {lade: name => /* Blob; type 'image/webp' for auto_farbe and auto_orm */, versatz: 0});
   await auto.bereit;                               // rejects without WebGL2: show the page without 3D then
   auto.setze({offen: {vl: 1, heck: 0}, kabel: true, licht: 0, glut: {7: [1, .2, .03, 1]}}, true);   // true: no animation, for the first call
   auto.fliege({drehung: -140, neigung: 20, abstand: 9});
   auto.schliesse();                                // when leaving the page and when the card is removed
   ```
   `versatz` moves the car sideways if a panel covers part of the canvas. After `setze` without `true` the parts move by themselves.

## Rules for the buttons

- Opening **and** closing doors, trunk or windows needs a second tap after 0.6 to 5 seconds (`_zweimal` in `karte.js`), opening only while the car is at home. Closing can pinch somebody.
- No unlocking and no keyless driving on a tablet on the wall. Locking is fine.
- Show `unavailable` and `unknown` as such, never as "closed" or "locked".
- Most integrations don't report whether the lights are on. If you derive it (somebody in the car, gear not in P), say so to the user.
- A sleeping car sends old values, and some integrations wake it with every request. Only read states.
