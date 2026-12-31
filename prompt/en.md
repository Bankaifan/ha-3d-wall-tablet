# Prompt: 3D wall tablet for Home Assistant

Copy everything below the line into a new chat and fill in the "My home" section first. Gaps are fine, the AI will ask about them. The more precise the floor plan, the fewer rounds of corrections you'll need.

**Must have**

- Floor plan per level with measurements
- Photos of your house from all sides, ideally one from above
- An AI that can run code and create files (Claude, for example), including Blender
- A connection from the AI to your Home Assistant with write access to `www/`
- Tablet model and screen size

**Nice to have**

- Photos of the rooms and rough furniture sizes
- List of lamps with entity and room
- Devices assigned to areas in Home Assistant
- An existing dashboard as a reference for features

Plan for several rounds and a few hours of rendering. PINs and passwords don't belong in the chat.

---

Build me a Home Assistant dashboard for a permanently mounted wall tablet. Its centerpiece is my real house as a 3D model: the exterior as the start screen, the interior as a rotatable dollhouse where I tap lamps and devices directly.

## My home
- Tablet: [model and, if you know it, screen size, for example Fire HD 10, 1280×800]
- Users: [who uses it, any children?]
- Language of all on-screen text: [for example English]
- House exterior: [photos or description: roof shape, colors, windows, front door, carport, solar panels, car, garden]
- Surroundings: [what can be seen around the house: street, forest, mountains, lake]
- View of the house: [which side the start screen should show, for example at an angle towards the front door and driveway]
- Floor plan per level: [plan with measurements, north, ceiling height, windows with width, doors with width and swing direction, open passages, stairs with direction, large furniture]
- Rooms with the names I use: [list]
- Lamps and rough location: [as far as known, for example "light.dining_table, above the dining table". You'll set the exact spot yourself later in the workshop]
- Pages I need: [for example rooms, blinds, energy, household, security, media, parcels, meals]
- Existing dashboard as a reference for features: [name or none]
- What must never happen by accident: [for example unlocking the front door]
- What needs a PIN: [for example unlocking screen time, don't write the PIN itself here]
- Extras: [for example Christmas lights with dates, robot vacuum]

## Rules
1. Only read existing dashboards, automations, devices and themes, never change them. Create a new dashboard with its own files in `www/<name>/` and its own card with its own name.
2. Don't switch anything while developing and testing. Test against simulated states. Use real values only at the very end, and only to look.
3. Don't make up entities, services or measurements. Look up what exists. If something is missing, ask me or mark it as an assumption.
4. No third-party libraries, no files loaded from the internet at runtime, no paid services.
5. Never write a PIN, keys or an address into code, logs or replies. The PIN lives only in the dashboard configuration: enter a random one there and tell me where to change it. Point out that it keeps children out but is not real protection, because any client can read the configuration.
6. Have every major stage checked independently, ideally by a second agent that didn't write the code. If that isn't possible, check it yourself with fresh eyes and say so.
7. If I don't answer, make the obvious decision, note it as an assumption and carry on. Wait only for things that can't be undone.
8. Source files, Blender scripts and tests stay outside `www/`, because that folder can be accessed without logging in. Include short instructions on how to change a lamp, a wall or an exterior image later.

## Process
**1. Take stock (read only).** Entities, areas, services with their fields, existing dashboard. Make a list: feature, entity, service, possible states.

**2. Check the plan and ask.** Check the floor plan for contradictions: do the doors fit next to stairs and furniture, can every room be reached, does every blind have a window? Then ask me, all at once, only the questions whose answers change the result.

**3. Show a rough model.** House exterior and all levels, rendered quickly and roughly. Get my corrections before you start long renders. Pay special attention to wall offsets, doors, windows, furniture sizes and compass direction.

**4. Build the workshop.** Give me a separate page where I set up the model myself (see "Workshop"). Wait until I have placed the lamps, and take over their positions before you finish the lighting inside the house.

**5. Build the start screen, show it, wait.** Then the interior view, then the remaining pages.

**6. Deliver** and look at it with real values, without switching anything. Many tools that write to Home Assistant can only handle text. For images and meshes, use the "File editor" app or a network share, or tell me which files to copy where. Binary files first, the card and version number last.

## Structure
- **One source for the house:** `haus.json` contains rooms (name, level, area in Home Assistant, floor as a polygon, label position, light zone), lamps (entity, room, type, positions, button position), doors and camera targets. Moving a lamp or renaming a room may only touch this file and must not trigger new rendering. So load it past the cache.
- **Code in modules:** card, styling, pages, sky and weather, 3D interior. Plain JavaScript as a web component.
- **Images and meshes bundled:** a few binary files plus `manifest.json` with the offset and length of each part.
- **Version number on every other file** (`?v=`). When binary files change, their number has to change too, otherwise the tablet mixes old and new images.

## Workshop
A page for setting things up, separate from the dashboard and not in `www/`: as a private artifact if you can do that, otherwise as a single HTML file I open on my computer.

- Floor plan per level from above, to scale, with walls, doors, windows and furniture.
- Every lamp is a dot I move with mouse or finger. I can change name, room, type (ceiling, pendant, wall, floor lamp, LED strip) and height, and add or remove lamps. A lamp with several light points gets several dots, an LED strip gets a start and an end.
- Lamps from Home Assistant whose location you don't know go into a "Not placed yet" list. Don't guess their position.
- Movable in the same way: room labels and camera targets such as TV and washing machine.
- A selection field "What should be on the map?" for all other devices: sockets, blinds, gates, heating, fans, media, locks, window and motion sensors, smoke alarms, temperatures. Sorted by room, with search and filters. Hide what nobody looks for on a map (child locks, status LEDs, camera options, diagnostic values), but keep it reachable. For each device I can set: only switch after a second tap, always visible.
- A text field for notes, for example "door opens the other way".
- Undo, and my work survives a reload. "Apply" hands it to you: read it yourself if you can, otherwise I copy the displayed text into the chat.
- Everything in the same format and coordinate system as `haus.json`. When applying, check that every lamp is inside its room, and ask me about mismatches.
- The workshop switches nothing and needs no connection to Home Assistant.

## Start screen
- Angled aerial view of the house, pre-rendered with Blender (Cycles). One scene, fixed camera, variants for season and light: spring, summer, autumn, winter and snow, each by day, overcast and at night.
- Changing things as separate layers with transparency: the car only when it's there (parked the other way round if its compass heading says so), lit windows matching the lamps behind them, festive lights only within the given dates. Render them in the same scene so shadows and edges match.
- Season from the date, light from sun position and weather, snow only with real snow or with frost plus precipitation. Rain, snowfall and fog lightly animated on a canvas.
- If there is something special in the surroundings, it may move, such as trains on a bridge. Build such things beyond the edge of the image, otherwise a gap appears there. Use times only from verified sources and mark estimated ones as estimated.
- Only the essentials on the image: clock, date, weather, notices that matter right now, and a bar at the bottom with at most four destinations. Labels sit directly on the object, such as the lock on the front door.

## Interior view
- Reached through the rooms page. WebGL2 without a library. Walls cut at about 1.4 m, another level as a miniature in the top right, one tap on it swaps them.
- Base brightness and soft shadows pre-baked into textures. Control day and night live through brightness. Lamps glow live in their real color and brightness, but only within their light zone: all rooms openly connected without a door. That way nothing shines through walls.
- One finger rotates, two fingers zoom. Movement of up to 8 px counts as a tap. A double tap returns to the initial view and undoes whatever its first tap selected.
- Camera flights to important devices, such as TV or washing machine, and back again.
- Every lamp has a button at its location: tapping switches it, dimming works where Home Assistant reports it for that lamp. The button sits at a height of 0.9 m at most, otherwise it looks misplaced, but the light still comes from the real height. Buttons that overlap in the current view push each other apart.
- Other devices I picked in the workshop get a button with an icon of their kind. A plain switch switches directly, everything else opens its controls next to the 3D view. Reporters and measured values only display. Fridge, network, gates and the like need a second tap, and a lock can only be locked here.
- Don't let it turn into a forest of buttons: with more than about 12 per level, show lamps and active devices in the overview and the rest per room or filter, and make the buttons smaller (at least 44 px).
- Draw only when something changes. Release GPU memory and listeners on close. Without WebGL2, show a normal list.
- If a robot vacuum knows rooms: tap one or more rooms, then "Vacuum here". Use the mapping in Home Assistant instead of hard-coded room numbers.

## Other pages
- Build only the pages listed in "My home". They sit as a layer above the start screen, without reloading. At the bottom is a bar with "Home" and all pages.
- Every page gets a presentation that fits its content, for example a window whose blind is at its real position, or the electricity price as a daily curve with the cheapest time. No wall of identical tiles.
- The rooms page always shows the 3D view with the controls next to it. If another page has a fixed place in the house, such as household or media, the camera flies there.
- Back to the start screen after 5 minutes without a touch, after 30 on pages for longer reading such as recipes.

## Design
- Calm: one dark base tone, one accent color, plus a warning color only for real warnings, one font (bundled), icons from a single set. No glow, no decorative gradients, no emojis.
- Readable from 2 to 3 meters: text at least 20 px, important things clearly larger. Touch targets at least 44 px, preferably 56.
- Dark image at night, no bright areas.
- All text in my language, short and the way people talk at home.

## Safety and error cases
- Unlocking needs two separate taps: the second counts no earlier than 0.6 and no later than 5 seconds after the first, checked at the tap itself, not with a timer.
- When a button appears or changes, it accepts no tap for 0.6 seconds. A double tap must never trigger something that has only just appeared under the finger.
- There is no way around the PIN, not through page changes, double taps or timeouts either. Five wrong entries lock it for one minute, even across a reload.
- `unavailable`, `unknown` and missing entities show "–" or "Not available", never "Off" or "No alarm". Never "undefined", "NaN" or "null".
- Always escape text from entities, never execute HTML in it.
- Opening, switching and closing pages never calls a service.

## Tests before you deliver anything
Build a test page with a simulated Home Assistant (states from the stocktaking, without passing names and addresses to the outside) that only logs service calls, and check automatically in a real browser:

1. Every feature calls exactly the right service with the right entity, exactly once.
2. All rules from "Safety and error cases", including fast double taps and an open PIN entry.
3. All entities one after another as missing, `unavailable` and `unknown`.
4. Layout at tablet size: nothing sticks out or overlaps, even with long text.
5. Detach and reattach the card: no leftover intervals, listeners or subscriptions.
6. Workshop: move a lamp, reload, apply. It then sits at exactly that spot in the dashboard, without any new rendering.
7. Deliberately introduce a bug, such as setting the tap lock to 0, and check that your tests find it.
8. Look at every page as an image, by day and by night. Numbers alone are not enough.

At the end, tell me honestly what you checked, what you didn't (for example the speed on the real tablet) and which assumptions are in the model.
