"""Ueberschlagsrechnung zum Heimlieger. Liest die CAD-Volumen, schreibt docs/Auslegung.md."""
import json, math
from pathlib import Path
R = Path(__file__).resolve().parent.parent
vol = json.load(open(R / "cad/cad_daten.json"))["volumen_cm3"]
allb = {b: v for c in vol.values() for b, v in c.items()}
def s(*p): return sum(v for b, v in allb.items() if b.startswith(p))
ALU = ("Laengs","Quer","Traverse","Stuetze","Lehnenstuetze","Pfosten","Schwinge","Gabelkopf","Eimerkonsole")
g = 9.81
teile = [  # Name, kg, Herkunft
 ("Aluminiumrahmen und Schwingen", s(*ALU)*2.70/1000, "CAD-Volumen × 2,70 g/cm³"),
 ("Liegeschalen und Armlehnen (Birkensperrholz)", (s("Schale")+s("Lehne_"))*0.68/1000, "CAD-Volumen × 0,68 g/cm³"),
 ("Dach, Türrahmen, Schürze (GFK, 3 mm)", (s("Heck","Dachholm","Bughaube","Tuerrahmen","Schuerze","Lichtband"))*0.5*1.8/1000, "CAD-Volumen × 0,5 (CAD zeigt 6 mm) × 1,8 g/cm³"),
 ("Scheiben (Polycarbonat, 3 mm)", s("Bugscheibe","Tuerglas")*0.5*1.2/1000, "CAD-Volumen × 0,5 × 1,2 g/cm³"),
 ("Türantriebe und Gasfedern", 3.0, "Annahme"),
 ("Polster (PUR-Schaum mit Bezug)", s("Polster","Kopfkissen")*0.05/1000, "CAD-Volumen × 0,05 g/cm³"),
 ("4 Radnabenmotoren mit Reifen", 4*4.5, "Annahme 4,5 kg je Rad"),
 ("4 Lenkantriebe", 4*1.2, "Annahme 1,2 kg je Stück"),
 ("Akku 2 × 48 V / 15 Ah", 2*4.8, "Annahme 150 Wh/kg"),
 ("Akkukasten, Rechner, Regler, Kabel", 7.0, "Annahme"),
 ("Sensorik und Licht", 2.0, "Annahme"),
 ("Eimer, Gurt, Kleinteile", 4.0, "Annahme"),
]
m0 = sum(t[1] for t in teile); mp = 100; m = m0+mp
v = 15/3.6; crr=.015; cwa=.45; eta=.75; pel=90; E=1440*.85
F = crr*m*g + .5*1.2*cwa*v*v; P = F*v/eta+pel; t=E/P
v6=6/3.6; Fs=m*g*(crr*math.cos(math.atan(.1))+math.sin(math.atan(.1))); Ps=Fs*v6/.7
M=Fs*.16/4
h=(m0*.55+mp*.72)/m; kipp=.36/h
brems=v*.2+v*v/(2*3); not_=v*.2+v*v/(2*4.5)
f=lambda x,n=1:f"{x:.{n}f}".replace(".",",")
o=["# Auslegung (Überschlag)","",
"Erzeugt von [`cad/auslegung.py`](../cad/auslegung.py). Annahmen sind als solche markiert, nichts davon ist gemessen.","",
"## Masse","","| Baugruppe | kg | Herkunft |","|---|---:|---|"]
o+=[f"| {a} | {f(b)} | {c} |" for a,b,c in teile]
o+=[f"| **Leermasse** | **{f(m0)}** | |",f"| Nutzlast | {mp} | Vorgabe |",f"| **Gesamt** | **{f(m)}** | |","",
"## Fahrleistung","","| Größe | Wert | Ansatz |","|---|---:|---|",
f"| Fahrwiderstand bei 15 km/h, eben | {f(F)} N | Rollwiderstand 0,015; c_w·A 0,45 m² |",
f"| Leistung bei 15 km/h inkl. 90 W Elektronik | {f(P,0)} W | Wirkungsgrad 75 % |",
f"| Fahrzeit / Reichweite bei 15 km/h | {f(t)} h / {f(t*15,0)} km | 1.440 Wh, davon 85 % nutzbar |",
f"| Leistung 10 % Steigung bei 6 km/h | {f(Ps,0)} W | Wirkungsgrad 70 % |",
f"| Drehmoment je Rad an 10 % Steigung | {f(M)} Nm | Radradius 160 mm |",
f"| Anhalteweg aus 15 km/h, komfortabel | {f(brems)} m | 3 m/s², 0,2 s Reaktion |",
f"| Anhalteweg aus 15 km/h, Notbremsung | {f(not_)} m | 4,5 m/s², nur mit Gurt sinnvoll |","",
"## Kippsicherheit","","| Größe | Wert | Ansatz |","|---|---:|---|",
f"| Schwerpunkthöhe mit Person | {f(h*100,0)} cm | Fahrzeug 55 cm, Person 72 cm (Annahme) |",
f"| Statischer Kippwinkel zur Seite | {f(math.degrees(math.atan(kipp)),0)}° | halbe Spurweite 36 cm |",
f"| Kippgrenze Querbeschleunigung | {f(kipp*g)} m/s² | begrenzt auf 2,0 m/s² |",
f"| Kleinster Kurvenradius bei 15 km/h | {f(v*v/2)} m | aus dem 2,0-m/s²-Limit |",""]
(R/"docs/Auslegung.md").write_text("\n".join(o)); print("\n".join(o))
