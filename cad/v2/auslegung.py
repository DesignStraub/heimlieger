"""Ueberschlagsrechnung Heimlieger v2. Liest cad/v2/daten.json, schreibt docs/v2/Auslegung.md."""
import json
import math
from pathlib import Path

W = Path(__file__).resolve().parents[2]
D = json.loads((W / "cad/v2/daten.json").read_text())
g, r, L = 9.81, D["rad_r"] / 1000, D["radstand"] / 1000
KLEIN, MP = 12.0, 100
m0 = D["leer_kg"] + KLEIN
m = m0 + MP
sx = (D["schwerpunkt_mm"][0] * m0 + D["fahrgast_schwerpunkt_mm"][0] * MP) / m / 1000
h = (D["schwerpunkt_mm"][2] * m0 + D["fahrgast_schwerpunkt_mm"][2] * MP) / m / 1000
vorn = m * sx / L
v = 15 / 3.6
crr, cwa, eta, pel = .018, .45, .72, 60
F = crr * m * g + .6 * cwa * v * v
P = F * v / eta + pel
E = 51.2 * 30 * .9
t = E / P
# Getriebemotor BM1418ZXF laut Haendler: 1500 W, 3000 1/min, innen 5,4 : 1, 20,6 Nm am Abtrieb. Dazu Kette 12 : 37.
IG, IK, MAB, nN, etg = 5.4, 37 / 12, 20.6, 3000, .95
i, MN = IG * IK, MAB / IG
KT = MN / 26.2  # Nm/A, Volllaststrom laut Haendler
FN = MAB * IK * etg / r


def steig(p, vk):
    a = math.atan(p / 100)
    f = m * g * (crr * math.cos(a) + math.sin(a))
    mm = f * r / i / etg
    return f, mm, mm / KT, f * vk / 3.6 / .6


S8, S15 = steig(8, 8), steig(15, 5)
p_dauer = 100 * (FN / (m * g) - crr)
n15 = v / (2 * math.pi * r) * 60 * i
spur = D["spur"] / 1000
kipp = spur / 2 / h
lam = math.radians(D["lenkwinkel"])
rk = L / math.tan(lam) + .328          # Mitte Fahrzeug, kurveninneres Rad auf Anschlag
ra = math.hypot(L, rk + .328) + .06
nor, notb = v * .2 + v * v / 4, v * .2 + v * v / 9
# Bremse
a = 4.5
fv = (vorn * g + m * a * h / L) / (m * g)
mv = m * a * fv / 2 * r
zang = mv / (2 * .38 * .055)
park = m * g * math.sin(math.atan(.15))
mh = park / 2 * r
zangh = mh / (2 * .38 * .078)
# Rahmen: 80x40 leicht, Ix laut Datenblatt item
Wx = 69.54 / 4
Pm = (m - 65) * g * 3 / 2
sig = Pm * L / 4 / Wx
dl = Pm / 3 * (L * 1000) ** 3 / (48 * 70000 * 69.54e4)
# Federn, 1,8 Hz Aufbau
w2 = (2 * math.pi * 1.8) ** 2
kv = (vorn / 2 - 12) * w2 / (((262 - 40) / (328 - 40)) ** 2) / 1000
kh = ((m - vorn) / 2 - 16) * w2 / (((330 - 40) / 330) ** 2) / 1000
# Lenkung im Stand: Bohrmoment je Rad aus Reibwert und halber Aufstandslaenge
ml = 2 * .7 * vorn / 2 * g * math.hypot(.05, .035)
fz = ml / .09
# Tuer und Gasfeder (300 N), Winkel um die Scharnierachse
mt = D["gruppen_kg"]["Tuer"] / 2 - .8
(_, yu, zu), (_, yo, zo) = D["gasfeder"]
U, O = (yu - 90, zu - 1155), (yo - 90, zo - 1155)
bil, lg = [], []
for w in range(0, 86, 5):
    c, s_ = math.cos(math.radians(w)), math.sin(math.radians(w))
    q = (O[0] * c - O[1] * s_, O[0] * s_ + O[1] * c)
    d = (q[0] - U[0], q[1] - U[1])
    l = math.hypot(*d)
    lg.append(l)
    cy = (290 * c + 400 * s_)          # Schwerpunkt Tuer 290 mm aussen, 400 mm unter dem Scharnier
    bil.append((w, 300 * (q[0] * d[1] - q[1] * d[0]) / l / 1000 - mt * g * cy / 1000))
f = lambda x, n=1: f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
o = ["# Auslegung v2 (Überschlag)", "",
     "Erzeugt von [`cad/v2/auslegung.py`](../../cad/v2/auslegung.py) aus dem CAD-Modell. Nichts davon ist gemessen. Die Massen der Kaufteile sind geschätzt, bis auf den Akku (Händlerangabe).", "",
     "## Masse", "", "| Baugruppe | kg |", "|---|---:|"]
N = {"Raeder": "Räder", "Geruest": "Gerüst", "Tuer": "Flügeltüren", "Elektrik": "Akku und Elektrik", "Licht_Sensoren": "Licht und Sensoren", "Karosserie": "Platten und Scheiben"}
o += [f"| {N.get(k, k)} | {f(x)} |" for k, x in D["gruppen_kg"].items()]
o += [f"| Schrauben, Kabel, Kleber, Schlösser (Annahme) | {f(KLEIN)} |", f"| **Leermasse** | **{f(m0, 0)}** |", f"| Nutzlast | {MP} |", f"| **Gesamt** | **{f(m, 0)}** |", "",
      f"Achslast vorn / hinten beladen: {f(vorn, 0)} / {f(m - vorn, 0)} kg.", "",
      "## Antrieb", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Leistung bei 15 km/h, eben | {f(P, 0)} W | Rollwiderstand 0,018; c_w·A 0,45 m²; Wirkungsgrad 72 %; 60 W Elektronik |",
      f"| Reichweite bei 15 km/h | {f(t * 15, 0)} km | 1.536 Wh, davon 90 % nutzbar |",
      f"| Übersetzung gesamt | {f(i)} : 1 | Getriebemotor 5,4 : 1, Kette 12 : 37 |",
      f"| Motordrehzahl bei 15 km/h | {f(n15, 0)} 1/min | Nenndrehzahl {f(nN, 0)}, Reifen Ø 416 mm |",
      f"| Tempo bei Nenndrehzahl | {f(nN / n15 * 15)} km/h | |",
      f"| Zugkraft dauernd | {f(FN, 0)} N | 20,6 Nm am Getriebe laut Händler, Kette 95 % |",
      f"| **Steigung dauernd** | **{f(p_dauer)} %** | beladen, {f(m, 0)} kg |",
      f"| 8 % Steigung, 8 km/h | {f(S8[3], 0)} W aus dem Akku | {f(S8[1] / MN)}-fache Nennlast |",
      f"| 15 % Rampe, 5 km/h | {f(S15[3], 0)} W aus dem Akku | {f(S15[1] / MN)}-fache Nennlast, nur kurz |",
      f"| Reichweite auf 8 % Steigung | {f(E / S8[3] * 8)} km, {f(E / S8[3] * 8 * 80, 0)} Höhenmeter | bis der Akku leer ist |", "",
      "> **Unsicher ist das Drehmoment.** Händler nennen für denselben Motor 20,6, 43 und 60 Nm. Gerechnet ist mit dem kleinsten Wert. Er passt zu 1500 W bei 555 1/min und 80 % Wirkungsgrad.", "",
      "## Bremse", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Anhalteweg aus 15 km/h, normal | {f(nor)} m | 2 m/s², 0,2 s Reaktion |",
      f"| Anhalteweg aus 15 km/h, Not | {f(notb)} m | 4,5 m/s², nur mit Gurt |",
      f"| Zangenkraft je Sattel vorn, Not | {f(zang, 0)} N | Vorderachse trägt {f(fv * 100, 0)} % der Last |",
      f"| Zangenkraft je Sattel hinten, Parken | {f(zangh, 0)} N | 15 % Gefälle, beide Räder |", "",
      "## Fahrwerk und Lenkung", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Wendekreis außen | {f(2 * ra)} m | {D['lenkwinkel']}° am kurveninneren Rad |",
      f"| Federrate vorn / hinten | {f(kv, 0)} / {f(kh, 0)} N/mm | 1,8 Hz Aufbaufrequenz |",
      f"| Zahnstangenkraft im Stand | {f(fz, 0)} N | Reibwert 0,7, Spurhebel 90 mm |",
      f"| Moment am Ritzel im Stand | {f(fz * .0102)} Nm | Ritzelradius 10,2 mm, ohne Reibung im Lenkgetriebe |",
      f"| Ritzeldrehzahl für 25°/s | {f(.09 * math.radians(25) / .0102 * 60 / 2 / math.pi, 0)} 1/min | |", "",
      "## Kippen", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Schwerpunkthöhe mit Person | {f(h * 100, 0)} cm | aus CAD |",
      f"| Kippwinkel zur Seite | {f(math.degrees(math.atan(kipp)), 0)}° | Spur {D['spur']} mm, ohne Wankneigung |",
      f"| Kippgrenze Querbeschleunigung | {f(kipp * g)} m/s² | begrenzt auf 2,5 m/s² |",
      f"| Kleinster Radius bei 15 km/h | {f(v * v / 2.5)} m | aus dem Limit |", "",
      "## Rahmen", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Biegespannung Längsholm | {f(sig, 0)} N/mm² | 3-fache Last in der Mitte, W = 17,4 cm³ |",
      f"| Durchbiegung bei Normallast | {f(dl)} mm | |", "",
      "Aluprofile dieser Art haben meist um 200 N/mm² Streckgrenze. Schwachstelle sind nicht die Profile, sondern die Verbindungen. Deshalb sitzt an jedem Knoten der Vorderachse eine durchgeschraubte Platte statt nur ein Nutwinkel.", "",
      "## Flügeltür", "", "| Größe | Wert | Ansatz |", "|---|---:|---|",
      f"| Masse je Tür | {f(mt)} kg | CAD |",
      f"| Gasfeder Länge zu / offen | {f(lg[0], 0)} / {f(max(lg), 0)} mm | Hub {f(max(lg) - lg[0], 0)} mm |",
      f"| Momentenüberschuss mit 300 N, zu / offen | {f(bil[0][1], 0)} / {f(bil[-1][1], 0)} Nm | positiv = drückt auf |",
      f"| Kleinster Wert dazwischen | {f(min(b for _, b in bil), 0)} Nm | bei {min(bil, key=lambda b: b[1])[0]}° |", ""]
(W / "docs/v2").mkdir(parents=True, exist_ok=True)
(W / "docs/v2/Auslegung.md").write_text("\n".join(o))
print("\n".join(o))
