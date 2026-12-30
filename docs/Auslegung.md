# Auslegung (Überschlag)

Erzeugt von [`cad/auslegung.py`](../cad/auslegung.py). Annahmen sind als solche markiert, nichts davon ist gemessen.

## Masse

| Baugruppe | kg | Herkunft |
|---|---:|---|
| Aluminiumrahmen und Schwingen | 12,5 | CAD-Volumen × 2,70 g/cm³ |
| Liegeschalen und Armlehnen (Birkensperrholz) | 11,1 | CAD-Volumen × 0,68 g/cm³ |
| Dach, Türrahmen, Schürze (GFK, 3 mm) | 20,3 | CAD-Volumen × 0,5 (CAD zeigt 6 mm) × 1,8 g/cm³ |
| Scheiben (Polycarbonat, 3 mm) | 7,5 | CAD-Volumen × 0,5 × 1,2 g/cm³ |
| Türantriebe und Gasfedern | 3,0 | Annahme |
| Polster (PUR-Schaum mit Bezug) | 4,5 | CAD-Volumen × 0,05 g/cm³ |
| 4 Radnabenmotoren mit Reifen | 18,0 | Annahme 4,5 kg je Rad |
| 4 Lenkantriebe | 4,8 | Annahme 1,2 kg je Stück |
| Akku 2 × 48 V / 15 Ah | 9,6 | Annahme 150 Wh/kg |
| Akkukasten, Rechner, Regler, Kabel | 7,0 | Annahme |
| Sensorik und Licht | 2,0 | Annahme |
| Eimer, Gurt, Kleinteile | 4,0 | Annahme |
| **Leermasse** | **104,3** | |
| Nutzlast | 100 | Vorgabe |
| **Gesamt** | **204,3** | |

## Fahrleistung

| Größe | Wert | Ansatz |
|---|---:|---|
| Fahrwiderstand bei 15 km/h, eben | 34,7 N | Rollwiderstand 0,015; c_w·A 0,45 m² |
| Leistung bei 15 km/h inkl. 90 W Elektronik | 283 W | Wirkungsgrad 75 % |
| Fahrzeit / Reichweite bei 15 km/h | 4,3 h / 65 km | 1.440 Wh, davon 85 % nutzbar |
| Leistung 10 % Steigung bei 6 km/h | 546 W | Wirkungsgrad 70 % |
| Drehmoment je Rad an 10 % Steigung | 9,2 Nm | Radradius 160 mm |
| Anhalteweg aus 15 km/h, komfortabel | 3,7 m | 3 m/s², 0,2 s Reaktion |
| Anhalteweg aus 15 km/h, Notbremsung | 2,8 m | 4,5 m/s², nur mit Gurt sinnvoll |

## Kippsicherheit

| Größe | Wert | Ansatz |
|---|---:|---|
| Schwerpunkthöhe mit Person | 63 cm | Fahrzeug 55 cm, Person 72 cm (Annahme) |
| Statischer Kippwinkel zur Seite | 30° | halbe Spurweite 36 cm |
| Kippgrenze Querbeschleunigung | 5,6 m/s² | begrenzt auf 2,0 m/s² |
| Kleinster Kurvenradius bei 15 km/h | 8,7 m | aus dem 2,0-m/s²-Limit |
