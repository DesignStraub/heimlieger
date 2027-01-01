# Auslegung v2 (Überschlag)

Erzeugt von [`cad/v2/auslegung.py`](../../cad/v2/auslegung.py) aus dem CAD-Modell. Nichts davon ist gemessen. Die Massen der Kaufteile sind geschätzt, bis auf den Akku (Händlerangabe).

## Masse

| Baugruppe | kg |
|---|---:|
| Rahmen | 23,5 |
| Hinterachse | 24,7 |
| Vorderachse | 14,8 |
| Räder | 21,4 |
| Lenkung | 4,8 |
| Bremse | 7,1 |
| Akku und Elektrik | 19,9 |
| Liege | 18,0 |
| Gerüst | 8,8 |
| Platten und Scheiben | 18,8 |
| Flügeltüren | 12,0 |
| Licht und Sensoren | 2,5 |
| Schrauben, Kabel, Kleber, Schlösser (Annahme) | 12,0 |
| **Leermasse** | **188** |
| Nutzlast | 100 |
| **Gesamt** | **288** |

Achslast vorn / hinten beladen: 118 / 171 kg.

## Antrieb

| Größe | Wert | Ansatz |
|---|---:|---|
| Leistung bei 15 km/h, eben | 382 W | Rollwiderstand 0,018; c_w·A 0,45 m²; Wirkungsgrad 72 %; 60 W Elektronik |
| Reichweite bei 15 km/h | 54 km | 1.536 Wh, davon 90 % nutzbar |
| Motordrehzahl bei 15 km/h | 1 817 1/min | Übersetzung 9,5 : 1, Reifen Ø 416 mm |
| Zugkraft dauernd | 102 N | 2,62 Nm laut Händler, Getriebe 85 % |
| Steigung dauernd | 1,8 % | aus der Dauerzugkraft |
| 6 % Steigung, 10 km/h | 5,7 Nm, 50 A | 2,2-fache Nennlast |
| 10 % Steigung, 6 km/h | 8,6 Nm, 75 A | 3,3-fache Nennlast, nur kurz und mit Temperaturfühler |

> **Der 1000-W-Motor ist zu knapp.** Dauerhaft schafft er beladen nur 1,8 %. Deshalb steht in der Stückliste die 1500-W-Ausführung. Mit 1,5-fachem Moment wären es 3,6 %, kurze Rampen gehen mit Überlast. Für längere Berge braucht es eine größere Übersetzung.

## Bremse

| Größe | Wert | Ansatz |
|---|---:|---|
| Anhalteweg aus 15 km/h, normal | 5,2 m | 2 m/s², 0,2 s Reaktion |
| Anhalteweg aus 15 km/h, Not | 2,8 m | 4,5 m/s², nur mit Gurt |
| Zangenkraft je Sattel vorn, Not | 1 730 N | Vorderachse trägt 54 % der Last |
| Zangenkraft je Sattel hinten, Parken | 736 N | 15 % Gefälle, beide Räder |

## Fahrwerk und Lenkung

| Größe | Wert | Ansatz |
|---|---:|---|
| Wendekreis außen | 7,7 m | 32° am kurveninneren Rad |
| Federrate vorn / hinten | 10 / 11 N/mm | 1,8 Hz Aufbaufrequenz |
| Zahnstangenkraft im Stand | 548 N | Reibwert 0,7, Spurhebel 90 mm |
| Moment am Ritzel im Stand | 5,6 Nm | Ritzelradius 10,2 mm, ohne Reibung im Lenkgetriebe |
| Ritzeldrehzahl für 25°/s | 37 1/min | |

## Kippen

| Größe | Wert | Ansatz |
|---|---:|---|
| Schwerpunkthöhe mit Person | 47 cm | aus CAD |
| Kippwinkel zur Seite | 39° | Spur 780 mm, ohne Wankneigung |
| Kippgrenze Querbeschleunigung | 8,1 m/s² | begrenzt auf 2,5 m/s² |
| Kleinster Radius bei 15 km/h | 6,9 m | aus dem Limit |

## Rahmen

| Größe | Wert | Ansatz |
|---|---:|---|
| Biegespannung Längsholm | 80 N/mm² | 3-fache Last in der Mitte, W = 17,4 cm³ |
| Durchbiegung bei Normallast | 2,3 mm | |

Aluprofile dieser Art haben meist um 200 N/mm² Streckgrenze. Schwachstelle sind nicht die Profile, sondern die Verbindungen. Deshalb sitzt an jedem Knoten der Vorderachse eine durchgeschraubte Platte statt nur ein Nutwinkel.

## Flügeltür

| Größe | Wert | Ansatz |
|---|---:|---|
| Masse je Tür | 5,2 kg | CAD |
| Gasfeder Länge zu / offen | 280 / 464 mm | Hub 184 mm |
| Momentenüberschuss mit 300 N, zu / offen | 16 / 8 Nm | positiv = drückt auf |
| Kleinster Wert dazwischen | 8 Nm | bei 85° |
