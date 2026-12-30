# Heimlieger

Eine selbstfahrende Liege, die dich über Radwege und durch die Innenstadt zur Party bringt und danach wieder nach Hause. Du liegst, sie fährt. Mit Dach, Flügeltüren und Getränkehalter.

![Heimlieger mit offenen Flügeltüren](docs/images/hero.jpg)

**[Short auf YouTube ansehen](https://www.youtube.com/shorts/qpUEEvzZ7Cw)** (58 Sekunden, auch [als Datei](video/heimlieger_vorschau.mp4))

> **Stand: Konzeptstudie.** Nichts davon ist gebaut, getestet oder für die Straße zugelassen. Bitte nicht betrunken nachbauen.

![Ansichten mit Hauptmaßen](docs/images/ansichten.png)

## Eckdaten

| | |
|---|---|
| Maße | 206 × 87 × 161 cm, mit offenen Türen 178 cm breit |
| Antrieb | 4 Nabenmotoren, jedes Rad einzeln lenkbar |
| Tempo | 15 km/h auf Radwegen, 6 km/h in engen Bereichen |
| Leermasse / Nutzlast | rund 104 kg / 100 kg |
| Reichweite | rund 65 km (gerechnet) |
| Sensorik | Lidar, 2 Kameras, Radar |
| Wichtigstes Bauteil | Getränkehalter |

## Inhalt

| Pfad | Inhalt |
|---|---|
| [docs/Konzept.md](docs/Konzept.md) | Technisches Konzept mit offenen Punkten |
| [docs/Auslegung.md](docs/Auslegung.md) | Masse, Reichweite, Bremsweg, Kippsicherheit |
| [docs/Vorgehen.md](docs/Vorgehen.md) | Arbeitsablauf mit Fusion 360, Blender und Claude, für weitere Projekte |
| [docs/YouTube.md](docs/YouTube.md) | Titel, Beschreibung und Sendezeit |
| `cad/heimlieger.f3d`, `cad/heimlieger.step` | CAD-Modell |
| `cad/build_heimlieger.py` | Skript, das das Modell in Fusion 360 aufbaut |
| `video/kino.py` | Realistische Kinobilder |
| `video/szene.py` | Comic-Szenen und gemeinsame Bausteine |
| `video/ton.py`, `video/schnitt.py` | Ton, Untertitel und Schnitt |

## Video neu bauen

Voraussetzungen: Blender 5.1 mit der Erweiterung MPFB samt „MakeHuman System Assets“, `ffmpeg`, `uv`, macOS (Schriften und Platzhalterstimmen).

```bash
uv run --with numpy python video/ton.py elevenlabs fest
video/render.sh
uv run --with pillow python video/schnitt.py video/heimlieger_short.mp4
```

Die Stimmaufnahmen liegen nicht im Repo. Eigene Aufnahmen zerlegt `video/stimmen.py` in einzelne Sätze, siehe [Vorgehen](docs/Vorgehen.md).

## Entstehung

CAD, Animation, Ton und Texte sind mit starker KI-Unterstützung entstanden (Claude von Anthropic). Kalle ist eine frei erfundene Figur aus MakeHuman-Daten (CC0). Die Stimmen stammen von [ElevenLabs](https://elevenlabs.io) (kostenloser Tarif, keine kommerzielle Nutzung). Musik und Geräusche sind synthetisch erzeugt. Das Schlaflied ist von Johannes Brahms und gemeinfrei.
