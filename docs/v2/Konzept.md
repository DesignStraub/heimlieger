# Konzept Heimlieger v2

Die erste Fassung war eine Gondel auf vier kleinen Rädern. Im Video funktioniert sie, bauen könnte man sie kaum. Version 2 behält Liege, Dach und Flügeltüren und stellt sie auf ein richtiges Autofahrgestell.

![Heimlieger v2](../images/v2/hero.jpg)

## Was sich geändert hat

| | v1 | v2 | Warum |
|---|---|---|---|
| Antrieb | 4 Nabenmotoren | 1 Getriebemotor, Kette und Differenzial hinten | schafft Berge, ein Regler statt vier |
| Lenkung | 4 drehbare Radmodule | Achsschenkel vorn mit Zahnstange | Kaufteile, lässt sich mechanisch begrenzen |
| Federung | nicht konstruiert | Doppelquerlenker vorn, Schwinge hinten | Kopfsteinpflaster |
| Räder | Ø 32 cm | Ø 42 cm | rollen besser über Kanten, sehen nach Auto aus |
| Rahmen | geschweißtes Rohr | geschraubte Aluprofile | kein Schweißen, nachträglich verstellbar |
| Karosserie | gewölbtes GFK aus Formen | ebene Platten auf Rohrgerüst | Stichsäge statt Formenbau |
| Bremse | nur über die Motoren | Hydraulik vorn, Federspeicher hinten | bremst auch ohne Strom |
| Schwerpunkt beladen | 63 cm | 47 cm | kippt deutlich später |

**Was man dafür aufgibt:** Seitwärtsfahren und Wenden auf der Stelle gehen nicht mehr. Der Wendekreis beträgt knapp 8 m. Und v2 ist schwerer: rund 190 statt 104 kg. Die alte Zahl war allerdings auch zu optimistisch.

## Eckdaten

| | |
|---|---|
| Länge × Breite × Höhe | 240 × 95 × 118 cm |
| Mit offenen Türen | 189 cm breit, 149 cm hoch |
| Radstand / Spur | 170 / 78 cm |
| Leermasse / Nutzlast | rund 190 / 100 kg |
| Tempo | höchstens 15 km/h |
| Reichweite | rund 54 km eben, rund 10 km bergauf bei 8 % (gerechnet) |
| Steigung | gut 8 % dauernd, 15 % kurz (gerechnet) |
| Teilekosten | rund 4.800 €, mit Reserve 5.500 € |

## So ist es aufgebaut

![Fahrgestell](../images/v2/chassis.jpg)

Zwei durchgehende Längsholme tragen alles. Der Akku liegt tief zwischen ihnen unter den Knien. Die Elektrik sitzt trocken hinter der Lehne.

![Durchsicht](../images/v2/rontgen.jpg)

Alle Karosserieteile sind eben. Deshalb gibt es für jede Platte eine [Schneidvorlage](Schnittliste.md#platten).

## Was geprüft ist

Das CAD-Modell prüft sich bei jedem Lauf selbst. Im jetzigen Stand gibt es keine ungewollte Überschneidung:

- alle Teile gegeneinander, ausgenommen Nachbarteile innerhalb von Achsen, Türen sowie Gerüst und Platten
- Vorderrad bei fünf Lenkwinkeln, jeweils ausgefedert, in Ruhe und eingefedert
- Hinterachse aus- und eingefedert
- Tür und Gasfeder von geschlossen bis ganz offen
- Person mit 1,85 m Größe

## Was noch offen ist

1. **Antrieb:** Rechnerisch schafft er beladen gut 8 % Steigung auf Dauer und 15 % für kurze Rampen. Das hängt am Drehmoment des Motors, und dazu widersprechen sich die Händler. Gerechnet ist mit dem kleinsten Wert. Ein Differenzial mit Kettenrad muss man beim Händler gezielt anfragen.
2. **Kaufteile:** Viele Händler nennen keine genauen Maße. Lochkreise, Lenkerlängen und Federlängen muss man nachmessen.
3. **Festigkeit:** Der Längsholm ist überschlägig gerechnet. Knoten, Lenkerböcke und Gerüst sind es nicht.
4. **Wanken:** Die hinteren Federn stehen nah beieinander. Ob es einen Stabilisator braucht, zeigt die Kurvenfahrt in Schritt 7.
5. **Radwege:** 95 cm Breite sind auf schmalen Wegen viel.
6. **Notausstieg:** Liegt das Auto auf der Seite, bleibt eine Tür. Die Heckscheibe sollte deshalb herausdrückbar sein.
7. **Klima:** Lüfter und Sonnenschutz fehlen noch.
8. **Software:** noch nicht geschrieben.

## Modell ändern

Alle Maße stehen in [`cad/v2/modell.py`](../../cad/v2/modell.py). Zahl ändern, dann:

```bash
uv run --with build123d python cad/v2/modell.py pruefen
```

```bash
uv run --with build123d python cad/v2/modell.py export
```

Danach `cad/v2/auslegung.py`, `cad/v2/bilder.py` (in Blender) und `cad/v2/listen.py` laufen lassen. Wer lieber klickt, öffnet `heimlieger_v2.f3d` in Fusion 360. Die Körper dort sind importiert und haben keine Parameter.
