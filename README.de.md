# 3D-Wandtablet für Home Assistant

[English](README.md) · **Deutsch**

Dein eigenes Haus als Dashboard. Der Startbildschirm zeigt es von außen und richtet sich nach Wetter, Jahreszeit und Uhrzeit. Innen ist es ein Puppenhaus, das du drehen und zoomen kannst: Lampe, Rollo oder Steckdose antippen, und es schaltet.

![Startbildschirm bei Tag und Nacht, Räume und Energieseite des ersten Beispiels](docs/images/overview-de.webp)

Programmieren musst du nicht. Du lieferst Grundriss und Fotos, eine KI, die auf deinem Computer arbeiten kann (zum Beispiel Claude), baut daraus mit diesem Baukasten dein Haus, und Lampen und Geräte schiebst du selbst an ihren Platz.

Beide Häuser auf dieser Seite sind erfunden. Das zweite hat eine KI zur Probe gebaut, allein mit einer frühen Fassung dieses Baukastens:

![Zweites Beispiel: Bungalow mit Satteldach, Solarmodulen und Carport](docs/images/bungalow.webp)

**Inhalt:** [Was du brauchst](#was-du-brauchst) · [Schritt für Schritt](#schritt-für-schritt) · [Später etwas ändern](#später-etwas-ändern) · [Wenn etwas klemmt](#wenn-etwas-klemmt) · [Gut zu wissen](#gut-zu-wissen) · [Für Entwickler](#für-entwickler)

## Was du brauchst

- **Home Assistant,** fertig eingerichtet mit deinen Geräten.
- **Einen Computer:** Windows, Linux oder ein Mac mit Apple-Chip (M1 oder neuer). Ein Raspberry Pi oder ein älterer Mac mit Intel-Prozessor geht nicht. Je mehr Prozessorkerne, desto schneller die Bilder. Eine Grafikkarte ist nicht nötig.
- **Eine KI, die einen Ordner auf deinem Computer öffnen und darin Programme ausführen kann.** Diese Anleitung nutzt Claude: [die Claude-Desktop-App, Bereich „Code“](https://code.claude.com/docs/de/desktop-quickstart), dafür brauchst du ein Bezahlabo. Andere, die dasselbe können, sollten auch gehen, ausprobiert habe ich sie nicht. Ein normales Chatfenster reicht nicht.
- **Einen Grundriss mit Maßen** für jedes Stockwerk. Eine saubere Skizze genügt.
- **Fotos vom Haus,** alle Seiten, am besten auch eins von oben.
- **Zeit:** ein bis zwei Abende mit mehreren Korrekturrunden. Für die endgültigen Bilder rechnet der Computer danach eine Stunde oder länger, dabeibleiben musst du nicht.

## Schritt für Schritt

### 1. Baukasten herunterladen

Klick oben auf dieser Seite auf den grünen Knopf **Code**, dann auf **Download ZIP**. Entpack die Datei, zum Beispiel in deinen Dokumente-Ordner (Windows: Rechtsklick, **Alle extrahieren**; Mac: Doppelklick).

### 2. Material sammeln

Öffne den Ordner `my-home` und leg alles zu deinem Haus hinein:

1. Kopier `MY-HOME.template.de.md`, nenn die Kopie `MY-HOME.md`, öffne sie mit einem Texteditor (Rechtsklick, **Öffnen mit**, dann Editor unter Windows oder TextEdit auf dem Mac) und füll aus, was du weißt. Lücken sind in Ordnung, die KI fragt nach.
2. Leg Grundrisse und Fotos dazu. [Was am meisten hilft](my-home/README.de.md).

### 3. Der KI deine Geräte geben

Die KI braucht die Namen deiner Lampen, Rollos und so weiter. Es gibt zwei Wege, einer genügt.

**Weg A: Deine KI ist schon über MCP mit Home Assistant verbunden**

Dann musst du nichts exportieren. Häng einfach das hier an Nachricht 1 in Schritt 5 an:

```
Du bist über MCP mit meinem Home Assistant verbunden. Lies meine Geräte und Bereiche dort aus: Führ my-home/export.jinja als Template aus und speicher das Ergebnis als my-home/home-assistant.json. Nur lesen, nichts schalten und nichts ändern.
```

Ausprobiert ist das mit [ha-mcp](https://github.com/homeassistant-ai/ha-mcp). Andere MCP-Server können weniger: Der in Home Assistant eingebaute zeigt nur Geräte, die du für Sprachassistenten freigegeben hast. Sagt die KI, dass sie das Template nicht ausführen kann, oder fehlen Geräte, nimm Weg B. Auch wenn dir MCP nichts sagt, nimm Weg B.

**Weg B: von Hand exportieren,** die KI bekommt keinen Zugriff auf dein System

1. Öffne die Datei `export.jinja` aus dem Ordner `my-home` genauso mit dem Texteditor, markier alles und kopier es.
2. Geh in Home Assistant auf **Einstellungen → Werkzeuge → Template** (in älteren Versionen „Entwicklerwerkzeuge“). [Direkt öffnen](https://my.home-assistant.io/redirect/developer_template/).
3. Lösch den Inhalt des linken Felds und füg das Kopierte ein. Nach ein paar Sekunden steht rechts (auf schmalen Bildschirmen darunter) das Ergebnis, ein langer Text, der mit `{"areas"` beginnt.
4. Kopier das ganze Ergebnis in eine neue Textdatei und speicher sie als `home-assistant.json` im Ordner `my-home`. Hängt dein Computer noch `.txt` an den Namen, macht das nichts.

Im Export stehen Namen, Art und aktueller Zustand deiner Geräte. Passwörter und Standorte sind nicht enthalten, Personen stehen immer auf „zu Hause“.

**Tipp:** Ordne deine Geräte vorher in Home Assistant den Bereichen zu (Einstellungen → Bereiche, Labels & Zonen). Dann weiß der Baukasten gleich, in welchen Raum sie gehören.

### 4. Ordner in der KI öffnen

In der Claude-Desktop-App: Klick auf **Code**, wähl beim Eingabefeld **Local** (die KI arbeitet dann auf deinem Computer) und über **Open folder…** den entpackten Ordner, in dem `README.de.md` liegt.

Unterwegs fragt die App, ob sie Dateien ändern oder Programme starten darf. Das ist normal. Verstehst du eine Frage nicht, lass sie dir erst erklären.

### 5. Diese Nachrichten nacheinander kopieren

Schick die nächste erst, wenn dir das Ergebnis der vorigen gefällt. Stimmt etwas nicht, sag es einfach mit deinen Worten, zum Beispiel „die Badtür geht andersherum auf“.

**Nachricht 1: Anfang**

```
Lies AGENTS.md und alles in my-home/. Installiere, was auf diesem Computer fehlt, und sag mir, was das ist. Prüf dann meinen Grundriss auf Widersprüche und stell mir alle offenen Fragen auf einmal. Antworte auf Deutsch. Ich bin kein Programmierer, erklär bitte alles in einfachen Worten.
```

**Nachricht 2: Rohmodell**

```
Bau das Rohmodell meines Hauses, außen und jedes Stockwerk, erst einmal als schnelle Entwürfe. Zeig mir die Bilder und warte auf meine Korrekturen.
```

Schau jetzt genau hin: Wände, Türen, Fenster, Treppe, Größe der Möbel, wo Norden ist. Jede Korrektur ist hier billig und später teuer.

**Nachricht 3: Werkstatt**

```
Das Modell passt. Bau meine Werkstatt, öffne sie für mich und erklär kurz, was ich dort machen kann.
```

Die Werkstatt ist eine Seite mit deinem Grundriss, sie öffnet sich im Browser. Lampen, deren Platz die KI nicht kennt, stehen unter **Noch nicht platziert**: antippen, dann an ihren Platz schieben. Unter **Geräte auswählen** bestimmst du, was sonst noch auf die Karte soll: Steckdosen, Rollos, Heizung, Fernseher, Sensoren. Danach auf **Übernehmen** drücken, den Text kopieren und so abschicken:

**Nachricht 4: Werkstatt übernehmen**

```
Übernimm meine Änderungen aus der Werkstatt:
(hier den Text einfügen)
```

![Werkstatt: Grundriss mit Lampen, Geräten und Raumschildern zum Verschieben](docs/images/workshop-de.webp)

**Nachricht 5: Seiten**

```
Schlag mir vor, welche Seiten mit meinen Geräten sinnvoll sind. Wenn wir uns einig sind, bau sie und zeig mir jede Seite bei Tag und bei Nacht.
```

**Nachricht 6: endgültige Bilder**

```
Rechne die endgültigen Bilder. Sag mir vorher, wie lange das dauert. Fang mit Sommer bei Tag und Nacht an, dann die anderen Jahreszeiten. Lass danach alle Tests laufen und sag mir ehrlich, was du nicht prüfen konntest.
```

**Nachricht 7: ab in Home Assistant**

```
Hilf mir Schritt für Schritt, das in Home Assistant einzubauen. Leg ein neues Dashboard an, ändere keine vorhandenen und schalte beim Testen nichts.
```

### 6. In Home Assistant einbauen

Die KI führt dich durch. Ist sie über MCP verbunden, kann sie je nach Server einen Teil selbst erledigen. Sie sagt dir, was für dich übrig bleibt, meistens das Kopieren der Bilddateien. Wenn du lieber alles selbst machst:

1. Kopier den Ordner `house/ha/config/www/hausmodell` in den Ordner `www` deiner Home-Assistant-Konfiguration, sodass es dort `config/www/hausmodell/karte.js` gibt. Am einfachsten geht das mit der App „Samba share“ (Netzlaufwerk) oder „Studio Code Server“ (im Browser). Du installierst sie in Home Assistant unter **Einstellungen → Apps**, früher hießen sie Add-ons. Fehlt dieser Menüpunkt, frag die KI nach dem Weg für deine Installation. Gab es noch keinen Ordner `www`, leg ihn an und starte Home Assistant neu.
2. Geh auf **Einstellungen → Dashboards → drei Punkte oben rechts → Ressourcen**. [Direkt öffnen](https://my.home-assistant.io/redirect/lovelace_resources/). Füg eine Ressource vom Typ **JavaScript-Modul** hinzu. Die Adresse steht in `house/ha/config/dashboard.json` hinter `url`, samt dem Teil nach dem Fragezeichen. Lade die Seite danach einmal neu.
3. Leg unter **Einstellungen → Dashboards → Dashboard hinzufügen → Neues Dashboard von Grund auf** ein leeres Dashboard an. Öffne es, klick auf den Stift, dann auf die drei Punkte und **Raw-Konfigurationseditor**. Ersetz den Inhalt durch:

   ```yaml
   views:
     - type: panel
       path: start
       title: Zuhause
       cards:
         - type: custom:hausmodell-karte
           pin: "1234"
   ```

   Denk dir eine eigene PIN aus. Gebraucht wird sie, um eine gesperrte Spielkonsole freizugeben. Hast du keine auf dem Dashboard, lass die Zeile weg. Klick zum Schluss auf **Speichern**.
4. Öffne das Dashboard auf dem Tablet, am besten in einer Kiosk-App, die das Menü ausblendet.

## Später etwas ändern

Die Werkstatt brauchst du auch nach dem ersten Bau. Neue Lampe, anderer Raumname, noch eine Steckdose auf die Karte: Werkstatt öffnen, ändern, **Übernehmen** drücken und wieder Nachricht 4 schicken. Das dauert Sekunden, neue Bilder sind nicht nötig. Danach kopiert die KI die Dateien nach Home Assistant oder sagt dir, welche du kopieren sollst.

- **Immer griffbereit:** Kann deine KI private Seiten veröffentlichen, wie Claude mit Artefakten, dann sag: „Leg meine Werkstatt auf eine private Seite und aktualisiere immer dieselbe.“ So geht es auch am Handy. Lass die Seite privat, sie zeigt deinen Grundriss.
- **Größere Änderungen** kommen ins Feld für Anmerkungen, zum Beispiel „Sofa steht jetzt unterm Fenster“. Möbel, Wände und das Haus von außen brauchen neue Bilder.

## Wenn etwas klemmt

Kopier die Fehlermeldung oder beschreib, was du siehst, und gib es der KI. Das kommt am häufigsten vor:

| Was du siehst | Was hilft |
|---|---|
| „Custom element doesn't exist: hausmodell-karte“ | Die Ressource fehlt oder ihre Adresse stimmt nicht. Öffne Home Assistant im Browser und ersetz in der Adresszeile alles nach `:8123` durch `/local/hausmodell/karte.js`, zum Beispiel `http://homeassistant.local:8123/local/hausmodell/karte.js`. Siehst du keinen Code, liegt der Ordner falsch oder Home Assistant braucht einen Neustart |
| Nach einem Update noch die alten Bilder | Aktualisier bei der Ressource den Teil nach dem Fragezeichen, er ändert sich mit jeder Version. Danach die Seite auf dem Tablet neu laden |
| Der Startbildschirm bleibt schwarz | Die Bilder wurden nicht vollständig kopiert. `bilder.bin` muss genauso groß sein wie auf deinem Computer |
| „3D geht auf diesem Gerät nicht“ | Der Browser des Tablets ist zu alt. Aktualisier „Android System WebView“ und Chrome. Lampen und Geräte gehen trotzdem, als Liste |
| Eine Lampe zeigt „Nicht erreichbar“ | Home Assistant erreicht sie auch nicht, oder ihre Kennung dort (`light.…`) hat sich geändert. Wiederhol Schritt 3 und sag der KI Bescheid |
| Das Template liefert nichts oder einen Fehler | Prüf, ob du die Datei `export.jinja` vollständig kopiert hast, von der ersten bis zur letzten Zeile. Steht in der Meldung „exceeded maximum“, hast du sehr viele Geräte: Mach mit Schritt 4 weiter und lass dir von der KI ein aufgeteiltes Template geben |
| Die KI will bei null anfangen | Sag: „Nimm das Beispiel in diesem Ordner, wie es in AGENTS.md steht.“ |

## Gut zu wissen

- **Viele Geräte:** Bis zu 12 Knöpfe je Stockwerk sind immer zu sehen. Sind es mehr, zeigt die Übersicht Lampen und was gerade aktiv ist. Der Rest erscheint, wenn du einen Raum oder einen Filter antippst.
- **Was du nicht hast, taucht nicht auf:** Ohne Türschloss, Kamera oder Auto verschwinden deren Felder, und leere Seiten gleich mit.
- **Ein vernetztes Auto zeigt mehr:** Meldet dein Auto seine Himmelsrichtung, siehst du im Bild, ob es vorwärts oder rückwärts eingeparkt ist. Eine offene Tür oder ein offener Kofferraum steht auf der Startseite.
- **Schutz vor Versehen:** Das Aufschließen der Haustür, Garagentore und alles, was du mit „Erst nach zweitem Tipp schalten“ markierst (Kühlschrank, Router …), brauchen zwei getrennte Tipps. Aufschließen geht nur auf der Seite „Sicherheit“, im Puppenhaus lässt sich die Tür nur abschließen.
- **Sprache:** Dashboard und Werkstatt gibt es auf Deutsch und Englisch. In der Werkstatt schaltest du oben rechts um, fürs Dashboard sag der KI, welche du willst.
- **Die PIN hält Kinder ab, keine Einbrecher.** Jedes Gerät, das das Dashboard öffnen kann, kann sie auch auslesen.
- **Deine Pläne bleiben bei dir,** mit einer Ausnahme: Was du der KI gibst, sieht auch ihr Anbieter, außer du nutzt ein lokales Modell. `my-home/` und `house/` sind von Git ausgenommen, damit sie nicht versehentlich in einer öffentlichen Kopie dieses Projekts landen. Für andere Ordnernamen gilt das nicht.
- **Der Ordner `www` in Home Assistant ist ohne Anmeldung lesbar** für jeden, der dein System erreicht. Dein Hausmodell liegt dort, also leg keine Pläne oder Fotos daneben.
- **Getestet** mit einem nachgestellten Home Assistant in Chromium: jeder Schaltbefehl, Doppeltipps, PIN, ausgefallene Geräte, lange Namen und der Weg von der Werkstatt ins fertige Dashboard. **Nicht getestet:** die beiden Beispiele auf einem echten Home Assistant oder einem echten Tablet das Bauen unter Windows und macOS sowie andere KIs als Claude.
- **Das erste Beispiel** enthält Bilder für Sommer, Winter und Schnee. Im Frühling und Herbst zeigt es das Sommerbild.

## Für Entwickler

Beispiel ohne Home Assistant ausprobieren (Python 3 genügt), geschaltet wird nichts:

```
cd example
python3 server.py 8200
```

Dann http://127.0.0.1:8200/ha/index.html?ein=1 öffnen, am besten mit 1280×800, auf Englisch mit `&sprache=en` dahinter. Die Werkstatt ist eine einzelne Datei: `example/werkstatt/werkstatt.html`.

Für ein eigenes Haus: genau Python 3.13, `pip install -r requirements.txt` (enthält Blender als Python-Modul), `playwright install chromium` für die Tests.

| Pfad | Inhalt |
|---|---|
| `AGENTS.md` | Anweisungen für die KI (Englisch): Reihenfolge, Regeln, was wo geändert wird, Befehle |
| `docs/house-json.md` | Beschreibung der Datei, in der das Haus steht (Englisch) |
| `example/` | Vollständiges Haus: Quellcode, Blender-Skripte, Werkstatt, nachgestelltes Home Assistant, Tests |
| `examples/bungalow/` | Zweites Haus als Vorlage für Satteldach, Solarmodule, Carport und ein einzelnes Stockwerk |
| `examples/car-page/` | Auf Wunsch: das eigene Auto als drehbares 3D-Modell, dessen Türen, Kofferraum und Lichter den Sensoren folgen. Das Modell bringst du mit |
| `my-home/` | Platz für dein Material, Vorlage und Geräteexport |
| `prompt/` | Die ganze Idee als einzelner Prompt, [Deutsch](prompt/de.md) und [Englisch](prompt/en.md), für eine KI ohne diesen Ordner. Sie fängt dann bei null an, das dauert deutlich länger |

Code und Kommentare sind auf Deutsch.

## Lizenz

[MIT](LICENSE). Die beiliegende Schrift ist ein umbenannter Auszug einer Adobe-Schrift unter der [SIL Open Font License](example/quelle/schrift-lizenz.txt).
