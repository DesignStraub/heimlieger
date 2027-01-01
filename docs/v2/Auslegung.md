# Auslegung v2 (Überschlag)

Erzeugt von [`cad/v2/auslegung.py`](../../cad/v2/auslegung.py) aus dem CAD-Modell. Nichts davon ist gemessen. Die Massen der Kaufteile sind geschätzt, bis auf den Akku (Händlerangabe).

## Masse

| Baugruppe | kg |
|---|---:|
| Rahmen | 23,5 |
| Hinterachse | 28,9 |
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
| **Leermasse** | **192** |
| Nutzlast | 100 |
| **Gesamt** | **292** |

Achslast vorn / hinten beladen: 117 / 175 kg.

## Antrieb

| Größe | Wert | Ansatz |
|---|---:|---|
| Leistung bei 15 km/h, eben | 386 W | Rollwiderstand 0,018; c_w·A 0,45 m²; Wirkungsgrad 72 %; 60 W Elektronik |
| Reichweite bei 15 km/h | 54 km | 1.536 Wh, davon 90 % nutzbar |
| Übersetzung gesamt | 16,7 : 1 | Getriebemotor 5,4 : 1, Kette 12 : 37 |
| Motordrehzahl bei 15 km/h | 3 185 1/min | Nenndrehzahl 3 000, Reifen Ø 416 mm |
| Tempo bei Nenndrehzahl | 14,1 km/h | |
| Zugkraft dauernd | 290 N | 20,6 Nm am Getriebe laut Händler, Kette 95 % |
| **Steigung dauernd** | **8,3 %** | beladen, 292 kg |
| 8 % Steigung, 8 km/h | 1 038 W aus dem Akku | 1,0-fache Nennlast |
| 15 % Rampe, 5 km/h | 1 104 W aus dem Akku | 1,6-fache Nennlast, nur kurz |
| Reichweite auf 8 % Steigung | 10,7 km, 852 Höhenmeter | bis der Akku leer ist |

> **Unsicher ist das Drehmoment.** Händler nennen für denselben Motor 20,6, 43 und 60 Nm. Gerechnet ist mit dem kleinsten Wert. Er passt zu 1500 W bei 555 1/min und 80 % Wirkungsgrad.

## Bremse

| Größe | Wert | Ansatz |
|---|---:|---|
| Anhalteweg aus 15 km/h, normal | 5,2 m | 2 m/s², 0,2 s Reaktion |
| Anhalteweg aus 15 km/h, Not | 2,8 m | 4,5 m/s², nur mit Gurt |
| Zangenkraft je Sattel vorn, Not | 1 728 N | Vorderachse trägt 53 % der Last |
| Zangenkraft je Sattel hinten, Parken | 747 N | 15 % Gefälle, beide Räder |

## Fahrwerk und Lenkung

| Größe | Wert | Ansatz |
|---|---:|---|
| Wendekreis außen | 7,7 m | 32° am kurveninneren Rad |
| Federrate vorn / hinten | 10 / 12 N/mm | 1,8 Hz Aufbaufrequenz |
| Zahnstangenkraft im Stand | 546 N | Reibwert 0,7, Spurhebel 90 mm |
| Moment am Ritzel im Stand | 5,6 Nm | Ritzelradius 10,2 mm, ohne Reibung im Lenkgetriebe |
| Ritzeldrehzahl für 25°/s | 37 1/min | |

## Kippen

| Größe | Wert | Ansatz |
|---|---:|---|
| Schwerpunkthöhe mit Person | 47 cm | aus CAD |
| Kippwinkel zur Seite | 40° | Spur 780 mm, ohne Wankneigung |
| Kippgrenze Querbeschleunigung | 8,2 m/s² | begrenzt auf 2,5 m/s² |
| Kleinster Radius bei 15 km/h | 6,9 m | aus dem Limit |

## Rahmen

| Größe | Wert | Ansatz |
|---|---:|---|
| Biegespannung Längsholm | 82 N/mm² | 3-fache Last in der Mitte, W = 17,4 cm³ |
| Durchbiegung bei Normallast | 2,3 mm | |

Aluprofile dieser Art haben meist um 200 N/mm² Streckgrenze. Schwachstelle sind nicht die Profile, sondern die Verbindungen. Deshalb sitzt an jedem Knoten der Vorderachse eine durchgeschraubte Platte statt nur ein Nutwinkel.

## Flügeltür

| Größe | Wert | Ansatz |
|---|---:|---|
| Masse je Tür | 5,2 kg | CAD |
| Gasfeder Länge zu / offen | 280 / 464 mm | Hub 184 mm |
| Momentenüberschuss mit 300 N, zu / offen | 16 / 8 Nm | positiv = drückt auf |
| Kleinster Wert dazwischen | 8 Nm | bei 85° |
