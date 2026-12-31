# 3D wall tablet for Home Assistant

**English** · [Deutsch](README.de.md)

Your own house as a dashboard. The start screen shows it from the outside and follows weather, season and time of day. Inside, it is a dollhouse you can rotate and zoom: tap a lamp, a blind or a socket and it switches.

![Start screen by day and night, rooms and energy page of the first example](docs/images/overview-en.webp)

You don't have to write code. You supply a floor plan and photos, an AI that can work on your computer (Claude, for example) builds the house from this kit, and you drag lamps and devices to their places yourself.

Both houses on this page are made up. The second one was built by an AI as a trial, using only an early version of this kit:

![Second example: bungalow with gable roof, solar panels and carport](docs/images/bungalow.webp)

**Contents:** [What you need](#what-you-need) · [Step by step](#step-by-step) · [Change things later](#change-things-later) · [If something goes wrong](#if-something-goes-wrong) · [Good to know](#good-to-know) · [For developers](#for-developers)

## What you need

- **Home Assistant,** already running with your devices.
- **A computer:** Windows, Linux or a Mac with an Apple chip (M1 or newer). A Raspberry Pi or an older Intel Mac won't work. The more processor cores, the faster the pictures. No graphics card needed.
- **An AI that can open a folder on your computer and run programs in it.** This guide uses Claude: [the Claude desktop app, "Code" tab](https://code.claude.com/docs/en/desktop-quickstart), needs a paid plan. Others that can do the same should work, but I haven't tried them. A normal chat window is not enough.
- **A floor plan with measurements** for every level. A neat sketch is fine.
- **Photos of your house,** all sides, ideally one from above.
- **Time:** one or two evenings with several rounds of corrections. After that, the computer works on the final pictures for one hour or more, you don't have to sit next to it.

## Step by step

### 1. Download the kit

Click the green **Code** button at the top of this page, then **Download ZIP**. Unpack it, for example into your documents folder (Windows: right-click, **Extract All**; Mac: double-click).

### 2. Collect your material

Open the folder `my-home` and put everything about your house in there:

1. Copy `MY-HOME.template.md`, name the copy `MY-HOME.md`, open it with a text editor (right-click, **Open with**, then Notepad on Windows or TextEdit on a Mac) and fill in what you know. Gaps are fine, the AI asks.
2. Add the floor plans and photos. [What helps most](my-home/README.md).

### 3. Give the AI your devices

The AI needs the names of your lamps, blinds and so on. There are two ways, one is enough.

**Way A: your AI is already connected to Home Assistant through MCP**

Then there's nothing to export. Just add this to message 1 in step 5:

```
You are connected to my Home Assistant through MCP. Read my devices and areas from there, run my-home/export.jinja as a template and save the result as my-home/home-assistant.json. Only read, don't switch or change anything.
```

This was tried with [ha-mcp](https://github.com/homeassistant-ai/ha-mcp). Other MCP servers can do less: the one built into Home Assistant only shows the devices you have exposed to voice assistants. If the AI says it can't run the template or devices are missing, use way B. If you don't know what MCP is, use way B as well.

**Way B: export by hand,** the AI gets no access to your system

1. Open the file `export.jinja` in the folder `my-home` with the text editor in the same way, select everything and copy it.
2. In Home Assistant go to **Settings → Tools → Template** ("Developer tools" in older versions). [Open it directly](https://my.home-assistant.io/redirect/developer_template/).
3. Delete what's in the left field and paste. After a few seconds the result appears on the right (below on narrow screens), a long text that starts with `{"areas"`.
4. Copy the whole result, paste it into a new text file and save it as `home-assistant.json` in the folder `my-home`. If your computer adds `.txt` to the name, that's fine.

The export contains the names, types and current states of your devices. It contains no passwords and no positions, people are always listed as "home".

**Tip:** Assign your devices to areas in Home Assistant first (Settings → Areas, labels & zones). The kit then knows which room they belong to.

### 4. Open the folder in your AI

In the Claude desktop app: click **Code**, choose **Local** next to the message box (the AI then works on your computer) and use **Open folder…** to pick the folder you unpacked, the one that contains `README.md`.

Along the way the app asks whether it may change files or start programs. That's normal. If you don't understand a question, have it explained first.

### 5. Copy these messages, one after the other

Send the next one only when you're happy with the result of the last one. If something is wrong, just say so in your own words, for example "the bathroom door opens the other way".

**Message 1: start**

```
Read AGENTS.md and everything in my-home/. Install what is missing on this computer and tell me what it is. Then check my floor plan for contradictions and ask me all open questions at once. I'm not a programmer, so please explain things in simple words.
```

**Message 2: rough model**

```
Build the rough model of my house, outside and every level, as quick drafts. Show me the pictures and wait for my corrections.
```

Look closely now: walls, doors, windows, stairs, size of the furniture, which side is north. Every correction is cheap at this point and expensive later.

**Message 3: workshop**

```
The model is right. Build my workshop, open it for me and explain briefly what I can do there.
```

The workshop is a page with your floor plan, it opens in your browser. Lamps the AI has no place for are listed under **Not placed yet**: tap one, then drag it to its place. Under **Choose devices** you pick what else should be on the map: sockets, blinds, heating, TV, sensors. Then press **Apply**, copy the text and send it like this:

**Message 4: apply the workshop**

```
Apply my changes from the workshop:
(paste the text here)
```

![Workshop: floor plan with lamps, devices and room labels to drag](docs/images/workshop-en.webp)

**Message 5: pages**

```
Suggest which pages make sense with my devices. Once we agree, build them and show me every page by day and by night.
```

**Message 6: final pictures**

```
Render the final pictures. Tell me beforehand how long that will take. Start with summer day and night, then the other seasons. Then run all tests and tell me honestly what you couldn't check.
```

**Message 7: into Home Assistant**

```
Help me put this into Home Assistant, step by step. Create a new dashboard, don't change existing ones and switch nothing while testing.
```

### 6. Put it into Home Assistant

The AI guides you through this. If it is connected through MCP, it can do parts of it itself, depending on the server. It will tell you what's left for you, usually copying the picture files. If you'd rather do it all yourself:

1. Copy the folder `house/ha/config/www/hausmodell` into the folder `www` of your Home Assistant configuration, so that you get `config/www/hausmodell/karte.js`. The easiest way is the app "Samba share" (network drive) or "Studio Code Server" (in the browser). You install them in Home Assistant under **Settings → Apps**, they used to be called add-ons. If that menu item is missing, ask the AI how to do it on your installation. If there was no `www` folder yet, create it and restart Home Assistant.
2. Go to **Settings → Dashboards → three dots at the top right → Resources**. [Open it directly](https://my.home-assistant.io/redirect/lovelace_resources/). Add a resource of type **JavaScript module**. The address is in `house/ha/config/dashboard.json` behind `url`, including the part after the question mark. Then reload the page once.
3. Create an empty dashboard under **Settings → Dashboards → Add dashboard → New dashboard from scratch**. Open it, click the pencil, then the three dots and **Raw configuration editor**. Replace the content with:

   ```yaml
   views:
     - type: panel
       path: start
       title: Home
       cards:
         - type: custom:hausmodell-karte
           pin: "1234"
   ```

   Pick your own PIN. It's needed to unlock a locked game console. If you have none on the dashboard, leave out the line. Finally click **Save**.
4. Open the dashboard on the tablet, ideally in a kiosk app that hides the menu.

## Change things later

The workshop stays useful after the first build. New lamp, different room name, another socket on the map: open your workshop, change it, press **Apply** and send message 4 again. This takes seconds, no new pictures needed. Afterwards the AI copies the files to Home Assistant or tells you which ones to copy.

- **Always at hand:** if your AI can publish private pages, such as Claude's artifacts, say "Put my workshop on a private page and keep updating the same one". Then you can use it on your phone, too. Keep the page private, it shows your floor plan.
- **Bigger changes** go into the notes field, for example "sofa now stands under the window". Furniture, walls and the outside of the house need new pictures.

## If something goes wrong

Copy the error or describe what you see, and tell the AI. These come up most often:

| What you see | What helps |
|---|---|
| "Custom element doesn't exist: hausmodell-karte" | The resource is missing or its address is wrong. Open Home Assistant in a browser and replace everything after `:8123` with `/local/hausmodell/karte.js`, for example `http://homeassistant.local:8123/local/hausmodell/karte.js`. If you don't see code, the folder is in the wrong place or Home Assistant needs a restart |
| Old pictures after an update | Update the part after the question mark in the resource, it changes with every version. Then reload the page on the tablet |
| The start screen stays black | Pictures weren't copied completely. `bilder.bin` must have the same size as on your computer |
| "This device can't show 3D" | The tablet's browser is too old. Update "Android System WebView" and Chrome. Lamps and devices still work as a list |
| A lamp shows "Not available" | Home Assistant can't reach it either, or its ID there (`light.…`) has changed. Repeat step 3 and tell the AI |
| Template result is empty or an error | Make sure you copied the complete file `export.jinja`, from the first to the last line. If the message says "exceeded maximum", you have a lot of devices: go on with step 4 and ask the AI to split the template |
| The AI wants to start from scratch | Say: "Use the example in this folder as described in AGENTS.md" |

## Good to know

- **Many devices:** Up to 12 buttons per level are always visible. With more, the overview shows lamps and whatever is active. The rest appears when you tap a room or a filter.
- **What you don't have doesn't show up:** Without a front door lock, camera or car, their cards disappear, and empty pages with them.
- **A connected car shows more:** If your car reports its compass heading, the picture shows whether it is parked forwards or backwards. An open door or trunk is named on the start screen.
- **Protection against accidents:** Unlocking the front door, garage doors and everything you mark with "only switch after a second tap" (fridge, router …) need two separate taps. Unlocking works only on the "Security" page, in the dollhouse the door can only be locked.
- **Language:** The dashboard and workshop come in English and German. In the workshop you switch at the top right, for the dashboard tell the AI which one you want.
- **The PIN keeps children out, not burglars.** Every device that can open the dashboard can also read the PIN.
- **Your plans stay with you,** with one exception: the AI provider sees what you give the AI, unless you use a local model. `my-home/` and `house/` are excluded from git, so they don't end up in a public copy of this project by accident. Other folder names are not.
- **The folder `www` in Home Assistant is readable without a login** for everyone who can reach your system. Your house model is in there, so don't put plans or photos next to it.
- **Tested** with a simulated Home Assistant in Chromium: every service call, double taps, PIN, failed devices, long names, and the way from the workshop to the finished dashboard. **Not tested:** the two examples on a real Home Assistant or a real tablet, building on Windows or macOS, and other AIs than Claude.
- **The first example** contains pictures for summer, winter and snow. In spring and autumn it shows the summer picture.

## For developers

Try the example without Home Assistant (Python 3 is enough), nothing gets switched:

```
cd example
python3 server.py 8200
```

Then open http://127.0.0.1:8200/ha/index.html?ein=1 (German) or http://127.0.0.1:8200/ha/index.html?ein=1&sprache=en (English), ideally at 1280×800. The workshop is a single file: `example/werkstatt/werkstatt.html`.

For building your own: exactly Python 3.13, `pip install -r requirements.txt` (includes Blender as a Python module), `playwright install chromium` for the tests.

| Path | Content |
|---|---|
| `AGENTS.md` | Instructions for the AI: order, rules, what to change where, commands |
| `docs/house-json.md` | Reference for the file that describes the house |
| `example/` | Complete house: source, Blender scripts, workshop, simulated Home Assistant, tests |
| `examples/bungalow/` | Second house as a template for gable roof, solar panels, carport and a single level |
| `examples/car-page/` | Optional: your own car as a rotatable 3D model with doors, trunk and lights that follow its sensors. You supply the model |
| `my-home/` | Place for your material, template and device export |
| `prompt/` | The whole idea as a single prompt, [English](prompt/en.md) and [German](prompt/de.md), for an AI without this folder. It then starts from scratch, which takes much longer |

Code and comments are in German, `AGENTS.md` has a glossary.

## License

[MIT](LICENSE). The bundled font is a renamed subset of an Adobe font under the [SIL Open Font License](example/quelle/schrift-lizenz.txt).
