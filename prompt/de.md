# Prompt: 3D-Wandtablet für Home Assistant

Kopiere alles unter der Linie in einen neuen Chat und fülle vorher den Abschnitt „Mein Zuhause“ aus. Lücken sind in Ordnung, danach wird gefragt. Je genauer der Grundriss, desto weniger Korrekturrunden.

**Das muss da sein**

- Grundriss mit Maßen für jedes Stockwerk
- Fotos vom Haus von allen Seiten, am besten auch eins von oben
- Eine KI, die Programme ausführen und Dateien erstellen kann (zum Beispiel Claude), auch Blender
- Eine Verbindung von der KI zu deinem Home Assistant mit Schreibzugriff auf `www/`
- Modell und Bildschirmgröße des Tablets

**Das hilft**

- Fotos der Räume und grobe Maße der Möbel
- Liste der Lampen mit Entität und Raum
- Geräte, die in Home Assistant Bereichen zugeordnet sind
- Ein vorhandenes Dashboard als Vorlage für den Funktionsumfang

Rechne mit mehreren Runden und einigen Stunden Rechenzeit. PINs und Passwörter gehören nicht in den Chat.

---

Baue mir ein Home-Assistant-Dashboard für ein fest montiertes Wandtablet. Im Mittelpunkt steht mein echtes Haus als 3D-Modell: außen als Startbild, innen als drehbares Puppenhaus, in dem ich Lampen und Geräte direkt antippe.

## Mein Zuhause
- Tablet: [Modell und, falls bekannt, Bildschirmgröße, zum Beispiel Fire HD 10, 1280×800]
- Nutzer: [wer bedient es, Kinder?]
- Sprache der Texte auf dem Tablet: [zum Beispiel Deutsch]
- Haus außen: [Fotos oder Beschreibung: Dachform, Farben, Fenster, Haustür, Carport, Solarmodule, Auto, Garten]
- Umgebung: [was rund ums Haus zu sehen ist: Straße, Wald, Berge, See]
- Blick aufs Haus: [von welcher Seite das Startbild es zeigen soll, zum Beispiel schräg auf Haustür und Einfahrt]
- Grundriss je Stockwerk: [Plan mit Maßen, Norden, Raumhöhe, Fenster mit Breite, Türen mit Breite und Anschlag, offene Durchgänge, Treppe mit Laufrichtung, große Möbel]
- Räume mit den Namen, die ich benutze: [Liste]
- Lampen und ungefährer Platz: [so weit bekannt, zum Beispiel „light.esstisch, über dem Esstisch“. Genau setzt du sie später selbst in der Werkstatt]
- Seiten, die ich brauche: [zum Beispiel Räume, Beschattung, Energie, Haushalt, Sicherheit, Medien, Pakete, Essen]
- Vorhandenes Dashboard als Vorlage für den Funktionsumfang: [Name oder keins]
- Was nie versehentlich passieren darf: [zum Beispiel Haustür öffnen]
- Was eine PIN braucht: [zum Beispiel Medienzeit freigeben, die PIN selbst nicht hier hineinschreiben]
- Besonderes: [zum Beispiel Weihnachtsbeleuchtung mit Zeitraum, Saugroboter]

## Regeln
1. Bestehende Dashboards, Automationen, Geräte und Themes nur lesen, nie ändern. Leg ein neues Dashboard an, dazu eigene Dateien in `www/<name>/` und eine eigene Karte mit eigenem Namen.
2. Beim Entwickeln und Testen nichts schalten. Teste gegen nachgebildete Zustände und nur zum Schluss mit echten Werten, dort nur ansehen.
3. Erfinde keine Entitäten, Dienste oder Maße. Lies nach, was es gibt. Fehlt etwas, frag mich oder kennzeichne die Annahme.
4. Keine fremden Bibliotheken, keine Dateien aus dem Internet zur Laufzeit, keine kostenpflichtigen Dienste.
5. Schreib keine PIN, keine Schlüssel und keine Adresse in Code, Protokolle oder Antworten. Die PIN steht nur in der Dashboard-Konfiguration: Trag dort eine zufällige ein und sag mir, wo ich sie ändere. Weise mich darauf hin, dass sie Kinder abhält, aber kein echter Schutz ist, weil jeder Client die Konfiguration lesen kann.
6. Lass jede größere Etappe unabhängig prüfen, am besten von einem zweiten Agenten, der den Code nicht geschrieben hat. Geht das nicht, prüfe selbst mit frischem Blick und sag es dazu.
7. Antworte ich nicht, triff die naheliegende Entscheidung, notiere sie als Annahme und mach weiter. Nur bei etwas, das sich nicht rückgängig machen lässt, wartest du.
8. Quelldateien, Blender-Skripte und Tests liegen außerhalb von `www/`, denn dieser Ordner ist ohne Anmeldung abrufbar. Leg eine kurze Anleitung dazu, wie man später eine Lampe, eine Wand oder ein Außenbild ändert.

## Ablauf
**1. Bestandsaufnahme (nur lesen).** Entitäten, Bereiche, Dienste mit ihren Feldern, vorhandenes Dashboard. Erstelle eine Liste: Funktion, Entität, Dienst, mögliche Zustände.

**2. Plan prüfen und fragen.** Prüf den Grundriss auf Widersprüche: Passen Türen neben Treppe und Möbel, ist jeder Raum erreichbar, hat jedes Rollo ein Fenster? Stell mir dann gesammelt nur die Fragen, deren Antwort das Ergebnis ändert.

**3. Rohmodell zeigen.** Haus außen und alle Stockwerke schnell und grob gerechnet. Hol dir meine Korrekturen, bevor du lange rechnest. Achte besonders auf Wandversätze, Türen, Fenster, Möbelgrößen und Himmelsrichtung.

**4. Werkstatt bauen.** Gib mir eine eigene Seite, auf der ich das Modell selbst einrichte (siehe „Werkstatt“). Warte, bis ich die Lampen gesetzt habe, und übernimm die Positionen, bevor du das Licht im Haus fertig machst.

**5. Startseite bauen, zeigen, warten.** Danach die Innenansicht, danach die übrigen Seiten.

**6. Ausliefern** und mit echten Werten ansehen, ohne etwas zu schalten. Viele Schreibwerkzeuge für Home Assistant können nur Text. Für Bilder und Netze nimm dann die App „File editor“ oder eine Netzwerkfreigabe, oder sag mir, welche Dateien ich wohin kopieren soll. Erst die Binärdateien, zuletzt die Karte und die Versionsnummer.

## Aufbau
- **Eine Quelle für das Haus:** `haus.json` enthält Räume (Name, Stockwerk, Bereich in Home Assistant, Fläche als Polygon, Platz des Schilds, Lichtzone), Lampen (Entität, Raum, Art, Positionen, Knopfposition), Türen und Kameraziele. Eine Lampe verschieben oder einen Raum umbenennen darf nur diese Datei betreffen und kein neues Rechnen auslösen. Lade sie deshalb am Zwischenspeicher vorbei.
- **Code in Modulen:** Karte, Gestaltung, Seiten, Himmel und Wetter, 3D-Innenansicht. Reines JavaScript als Web Component.
- **Bilder und Netze gebündelt:** wenige Binärdateien plus `manifest.json` mit Anfang und Länge jedes Teils.
- **Versionsnummer an jeder anderen Datei** (`?v=`). Ändern sich Binärdateien, muss sich ihre Nummer ändern, sonst mischt das Tablet alte und neue Bilder.

## Werkstatt
Eine Seite zum Einrichten, getrennt vom Dashboard und nicht in `www/`: als privates Artefakt, wenn du das kannst, sonst als einzelne HTML-Datei, die ich am PC öffne.
- Grundriss je Stockwerk von oben, maßstäblich, mit Wänden, Türen, Fenstern und Möbeln.
- Jede Lampe ist ein Punkt, den ich mit Maus oder Finger verschiebe. Ich kann Name, Raum, Art (Decke, Pendel, Wand, Stehlampe, LED-Streifen) und Höhe ändern, Lampen hinzufügen und entfernen. Hat eine Lampe mehrere Leuchtstellen, bekommt sie mehrere Punkte, ein LED-Streifen Anfang und Ende.
- Lampen aus Home Assistant, deren Platz du nicht kennst, liegen in einer Liste „Noch nicht platziert“. Rate ihre Position nicht.
- Genauso verschiebbar: Raumschilder und Kameraziele wie Fernseher und Waschmaschine.
- Ein Auswahlfeld „Was soll auf die Karte?“ für alle anderen Geräte: Steckdosen, Rollos, Tore, Heizung, Lüfter, Medien, Schlösser, Fenster- und Bewegungsmelder, Rauchmelder, Temperaturen. Nach Raum sortiert, mit Suche und Filtern. Blende aus, was niemand auf einer Karte sucht (Kindersicherungen, Status-LEDs, Kameraoptionen, Diagnosewerte), aber lass es erreichbar. Je Gerät kann ich einstellen: erst nach zweitem Tipp schalten, immer zeigen.
- Ein Textfeld für Anmerkungen, zum Beispiel „Tür geht andersherum auf“.
- Rückgängig, und mein Stand bleibt beim Neuladen erhalten. Mit „Übernehmen“ bekommst du ihn: Lies ihn selbst aus, wenn du das kannst, sonst kopiere ich dir den angezeigten Text in den Chat.
- Alles im selben Format und Koordinatensystem wie `haus.json`. Prüf beim Übernehmen, ob jede Lampe in ihrem Raum liegt, und frag bei Abweichungen nach.
- Die Werkstatt schaltet nichts und braucht keine Verbindung zu Home Assistant.

## Startseite
- Schrägansicht des Hauses aus der Luft, mit Blender (Cycles) vorab gerechnet. Eine Szene, feste Kamera, Varianten für Jahreszeit und Licht: Frühling, Sommer, Herbst, Winter und Schnee, jeweils Tag, trüb und Nacht.
- Veränderliches als eigene Ebenen mit Transparenz: Auto nur, wenn es da ist (andersherum eingeparkt, wenn sein Kompass das meldet), erleuchtete Fenster passend zu den Lampen dahinter, Festbeleuchtung nur im genannten Zeitraum. Rechne sie in derselben Szene, damit Schatten und Kanten stimmen.
- Jahreszeit aus dem Datum, Licht aus Sonnenstand und Wetter, Schnee nur bei echtem Schnee oder Frost mit Niederschlag. Regen, Schneefall und Nebel leicht animiert auf einem Canvas.
- Gibt es in der Umgebung etwas Besonderes, darf es sich bewegen, etwa Züge auf einer Brücke. Baue solche Dinge über den Bildrand hinaus, sonst entsteht dort eine Lücke. Zeiten nur aus belegten Quellen, geschätzte als geschätzt kennzeichnen.
- Auf dem Bild nur das Nötige: Uhr, Datum, Wetter, Hinweise, die gerade zählen, und unten eine Leiste mit höchstens vier Zielen. Schilder direkt am Objekt, etwa das Schloss an der Haustür.

## Innenansicht
- Erreichbar über die Seite mit den Räumen. WebGL2 ohne Bibliothek. Wände in gut 1,4 m Höhe geschnitten, ein anderes Stockwerk als Miniatur oben rechts, ein Tipp darauf tauscht.
- Grundhelligkeit und weiche Schatten vorab in Texturen gebacken. Tag und Nacht regelst du live über die Helligkeit. Lampen leuchten live in ihrer echten Farbe und Helligkeit, aber nur in ihrer Lichtzone: Das sind alle Räume, die ohne Tür offen miteinander verbunden sind. So scheint nichts durch Wände.
- Ein Finger dreht, zwei Finger zoomen. Bis 8 px Bewegung gilt es als Tipp. Doppeltipp führt zur Ausgangslage zurück und macht rückgängig, was sein erster Tipp ausgewählt hat.
- Kamerafahrten zu wichtigen Geräten, etwa Fernseher oder Waschmaschine, und wieder zurück.
- Jede Lampe hat einen Knopf an ihrer Stelle: Tippen schaltet, dimmen geht dort, wo Home Assistant es für die Lampe meldet. Der Knopf sitzt höchstens in 0,9 m Höhe, sonst wirkt er verrutscht, das Licht kommt trotzdem aus der echten Höhe. Knöpfe, die sich in der aktuellen Ansicht überdecken, schieben sich auseinander.
- Andere Geräte, die ich in der Werkstatt ausgewählt habe, bekommen einen Knopf mit dem Symbol ihrer Art. Ein einfacher Schalter schaltet direkt, alles andere öffnet seine Bedienung neben der 3D-Ansicht. Melder und Messwerte zeigen nur an. Kühlschrank, Netzwerk, Tore und Ähnliches brauchen einen zweiten Tipp, ein Schloss lässt sich hier nur abschließen.
- Lass keinen Knopfwald entstehen: Bei mehr als etwa 12 je Stockwerk zeigt die Übersicht Lampen und aktive Geräte, der Rest erscheint je Raum oder Filter, und die Knöpfe werden kleiner (mindestens 44 px).
- Nur zeichnen, wenn sich etwas ändert. Beim Schließen GPU-Speicher und Lauscher freigeben. Ohne WebGL2 erscheint eine normale Liste.
- Falls ein Saugroboter Räume kennt: Raum antippen, auch mehrere, dann „Hier saugen“. Nutze die Zuordnung in Home Assistant statt fester Raumnummern.

## Weitere Seiten
- Gebaut werden nur die Seiten aus „Mein Zuhause“. Sie liegen als Ebene über der Startseite, ohne Neuladen. Unten steht eine Leiste mit „Start“ und allen Seiten.
- Jede Seite bekommt eine Darstellung, die zu ihrem Inhalt passt, zum Beispiel ein Fenster, dessen Rollo auf der echten Position steht, oder den Strompreis als Tageskurve mit dem günstigsten Zeitpunkt. Keine Wand aus gleichen Kacheln.
- Räume zeigen immer die 3D-Ansicht mit der Bedienung daneben. Hat eine andere Seite einen festen Ort im Haus, etwa Haushalt oder Medien, fährt dort die Kamera hin.
- Nach 5 Minuten ohne Berührung zurück zur Startseite, auf Seiten zum längeren Lesen wie Rezepten nach 30.

## Gestaltung
- Ruhig: ein dunkler Grundton, eine Akzentfarbe, dazu eine Warnfarbe nur für echte Warnungen, eine Schrift (mitgeliefert), Symbole aus einem Satz. Kein Glühen, keine Farbverläufe als Dekoration, keine Emojis.
- Aus 2 bis 3 Metern lesbar: Schrift mindestens 20 px, Wichtiges deutlich größer. Tippflächen mindestens 44 px, besser 56.
- Nachts dunkles Bild, keine hellen Flächen.
- Alle Texte in meiner Sprache, kurz und so, wie man es zu Hause sagt.

## Sicherheit und Fehlerfälle
- Aufschließen braucht zwei getrennte Tipps: Der zweite zählt frühestens nach 0,6 und spätestens nach 5 Sekunden, geprüft beim Tipp selbst, nicht über einen Zeitgeber.
- Erscheint oder wechselt eine Taste, nimmt sie 0,6 Sekunden lang keinen Tipp an. Ein Doppeltipp darf nie etwas auslösen, das gerade erst unter dem Finger aufgetaucht ist.
- Kein Weg führt an der PIN vorbei, auch nicht über Seitenwechsel, Doppeltipp oder Zeitablauf. Fünf falsche Eingaben sperren eine Minute, auch über ein Neuladen hinweg.
- `unavailable`, `unknown` und fehlende Entitäten zeigen „–“ oder „Nicht erreichbar“, nie „Aus“ oder „Kein Alarm“. Nie „undefined“, „NaN“ oder „null“.
- Texte aus Entitäten immer maskieren, HTML darin nie ausführen.
- Öffnen, Wechseln und Schließen von Seiten ruft nie einen Dienst auf.

## Tests, bevor du etwas auslieferst
Baue eine Testseite mit nachgebildetem Home Assistant (Zustände aus der Bestandsaufnahme, ohne Namen und Adressen nach außen zu geben), die Dienstaufrufe nur protokolliert, und prüfe automatisch in einem echten Browser:
1. Jede Funktion ruft genau den richtigen Dienst mit der richtigen Entität auf, und das genau einmal.
2. Alle Regeln aus „Sicherheit und Fehlerfälle“, auch mit schnellen Doppeltipps und offener PIN-Eingabe.
3. Alle Entitäten nacheinander fehlend, `unavailable` und `unknown`.
4. Layout in der Tabletgröße: Nichts ragt heraus oder überdeckt sich, auch bei langen Texten.
5. Karte aus- und wieder einhängen: keine übrigen Intervalle, Lauscher oder Abos.
6. Werkstatt: eine Lampe verschieben, neu laden, übernehmen. Sie sitzt danach im Dashboard an genau dieser Stelle, ohne dass neu gerechnet wurde.
7. Baue probeweise einen Fehler ein, etwa die Tippsperre auf 0, und prüf, ob deine Tests ihn finden.
8. Sieh dir jede Seite als Bild an, bei Tag und bei Nacht. Zahlen allein reichen nicht.

Nenne mir am Ende ehrlich, was du geprüft hast, was nicht (zum Beispiel das Tempo auf dem echten Tablet) und welche Annahmen im Modell stecken.
