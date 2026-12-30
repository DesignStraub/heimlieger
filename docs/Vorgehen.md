# Vorgehen: vom CAD zum animierten Short

So ist der Heimlieger entstanden. Der Ablauf passt für jedes Projekt, das ein CAD-Modell und ein kurzes Video braucht.

## Ablauf

| Schritt | Werkzeug | Ergebnis |
|---|---|---|
| 1. Modell als Skript aufbauen | Fusion 360 über MCP-Server | `cad/build_*.py` |
| 2. Prüfen und exportieren | Fusion 360 | F3D, STEP, ein STL je Körper, `cad_daten.json` |
| 3. Auslegung rechnen | Python | `docs/Auslegung.md` |
| 4. Sprechertext festlegen | JSON | `video/sprechertext.json` |
| 5. Stimme erzeugen, Timing ableiten | ElevenLabs, `stimmen.py`, `ton.py` | `timing.json`, `mix.wav` |
| 6. Standbilder prüfen | Blender | Kontaktbogen |
| 7. Alles rendern (rund eine Stunde auf einem M2 Pro) | `render.sh` | Einzelbilder je Szene |
| 8. Untertitel und Schnitt | `schnitt.py`, ffmpeg | fertiges MP4 |
| 9. Hochladen | `youtube.py`, YouTube Data API | erst privat, nach Prüfung öffentlich |

## Was sich bewährt hat

- **CAD als Skript statt Klickfolge.** Eine Änderung am Dach ist eine Zahl im Skript. Danach liefen Aufbau, Kollisionsprüfung und Export in einem Aufruf durch.
- **Ein STL je Körper, Name aus dem CAD.** Blender ordnet Material und Bewegung über den Körpernamen zu. Räder heißen `Reifen_VL`, also drehen sie sich von allein richtig.
- **Der Ton gibt die Zeit vor.** `ton.py` misst jede Sprecherdatei und schreibt Szenenlängen, Einsätze und Lautstärke in `timing.json`. Blender liest daraus Schnitt und Mundbewegung. Eine neue Stimme braucht deshalb keine Handarbeit in der Animation. Mit `ton.py elevenlabs fest` passt sie sich in das vorhandene Timing ein, dann müssen nur die Bilder neu gerendert werden, in denen gesprochen wird.
- **Erst Platzhalterstimme, dann ElevenLabs.** Die Mac-Stimmen (`say`) kosten nichts und reichen für Timing und Bildprüfung. Das Zeichenkontingent von ElevenLabs geht erst für den fertigen Text drauf.
- **Eine Aufnahme je Rolle.** Alle Sätze einer Figur stehen in einem Text, getrennt durch `<break time="2.0s" />` (Modell Eleven Multilingual v2). `stimmen.py` zerlegt die Datei an den Pausen und legt jeden Satz auf seinen Schnitt. Das spart 11 Downloads und hält die Stimme gleichmäßig.
- **Standbilder vor dem Render.** Drei bis vier Bilder je Szene bei 40 % Größe brauchen wenige Sekunden. Fast alle Fehler waren dort schon sichtbar.
- **Zwei Stile mischen.** Kurze realistische Bilder tragen das Produkt, billige Comic-Szenen tragen die Witze. Aufwand fließt nur in die Kinobilder.
- **EEVEE statt Cycles.** Mit Raytracing dauert ein Bild 3 statt 30 bis 60 Sekunden und sieht bei Nacht fast gleich aus. Cycles bleibt für das Schlussbild.
- **Realismus kommt vom Licht.** Nasser Boden, wenig Nebel, Tiefenschärfe und dunkle Räume wirken stärker als feinere Modelle.
- **Animation als Entwurfsprüfung nutzen.** Dass der Kopf im ersten Stand das Lidar verdeckte, fiel im Video auf und nicht im CAD.

## Stolperstellen

| Problem | Lösung |
|---|---|
| Skizzen auf der XZ-Ebene sind in Fusion gespiegelt | Punkte immer mit `modelToSketchSpace` umrechnen |
| STL kommt in unbekannter Einheit an | Maßstab aus einem bekannten Maß ableiten, hier dem Reifendurchmesser |
| Neonfarben werden im AgX-Farbraum weiß | Leuchtstärke unter 3 halten |
| Tausende Einzelobjekte bremsen Blender (3,8 s je Bild) | Unbewegte Kulissen mit `verschmelzen()` zusammenfassen (0,7 s je Bild) |
| Entwürfe dauern zu lange | Samples senken: `SAMPLES=20 video/render.sh` |
| `ffmpeg` aus Homebrew hat hier keinen Textfilter | Untertitel mit Pillow als PNG erzeugen und überlagern |
| Bewegungsunschärfe verschmiert den Kameraschnitt | Letzten Schlüssel jeder Einstellung auf „konstant“ setzen |
| Bier und Glas werden in EEVEE schwarz | Getränk als leuchtendes, undurchsichtiges Material bauen, Glas nur als dünne Spiegelschicht |
| Drei Renderläufe gleichzeitig füllen 16 GB Speicher | Szenen nacheinander rendern |
| Fusion-MCP bricht nach 30 Sekunden ab | Fusion rechnet weiter. Ergebnis in eine Datei schreiben und danach lesen |
| Volle Körper verfälschen die Masse | Rohre hohl zeichnen, Material je Bauteil getrennt rechnen |

## Für das nächste Projekt

1. Ordner `cad/`, `docs/` und `video/` übernehmen.
2. `build_*.py` neu schreiben. Die Helfer `box`, `tube`, `cyl` und `slab` bleiben.
3. In `szene.py` die Funktion `cadmat` an die neuen Körpernamen anpassen. Figuren, Häuser, Kamera und Mundbewegung bleiben.
4. `sprechertext.json` schreiben und in `ton.py` unter `PLAN` die Pausen je Szene setzen.
5. Standbilder prüfen, dann rendern.

## Grenzen

- Parameter in Fusion sind angelegt, aber nicht mit den Skizzen verknüpft. Maße ändert man im Skript und baut neu auf.
- Die Rechnungen sind Überschläge. Sie ersetzen keine Festigkeitsprüfung.
