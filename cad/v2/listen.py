"""Schreibt docs/v2/Stueckliste.md und docs/v2/Schnittliste.md und zeichnet die Massblaetter.
Aufruf: uv run --with pillow python cad/v2/listen.py"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = Path(__file__).resolve().parents[2]
D = json.loads((W / "cad/v2/daten.json").read_text())
DOC, IMG = W / "docs/v2", W / "docs/images/v2"
eur = lambda x: f"{x:,.0f}".replace(",", ".")

# Stufe, Teil, Menge, Euro gesamt, Herkunft, Link, Worauf achten.  Herkunft: F = Angebot gefunden, G = geschaetzt
T = [
 ("1 Rollendes Fahrgestell", [
  ("Hinterachse 30 Zoll (760 mm) mit Differenzial **für Kettenantrieb**, Naben, Bremssattel", "1", 220, "G", "", "Suchwort: tricycle differential axle chain sprocket. Vor dem Kauf bestätigen lassen, dass es ein echtes Differenzial ist. Notlösung: starre Kart-Achse mit 37er-Kettenrad, dann radieren die Reifen in engen Kurven"),
  ("Zweite Bremsscheibe mit Sattel hinten", "1", 50, "G", "", "gleiche Nabe wie im Achs-Set"),
  ("Vorderachsteile 110er-Quad: Querlenker 200/300 mm, Achsschenkel, Naben, 2 Scheibenbremsen mit Hauptzylinder", "1 Satz", 170, "F*", "https://www.amazon.com/Steering-Knuckle-Spindle-Hydraulic-Cylinder/dp/B0G8K1VLPF", "4-Loch-Naben nehmen, damit vorn und hinten dieselbe Felge passt"),
  ("Federbeine vorn 340 mm, hinten 230 bis 240 mm", "4", 110, "G", "", "Federrate laut Auslegung, Vorspannung einstellbar"),
  ("Zahnstangenlenkung 110er-Buggy, 320 mm", "1", 70, "F*", "https://www.amazon.com/go-kart-front-suspension-kit/s?mltAsin=B0D62G2JZD", "mindestens 100 mm Gesamthub"),
  ("Räder 4.80/4.00-8, Lochkreis 100 mm, 2er-Set", "2 Sets", 242, "F", "https://www.kaufland.at/product/366172537/", "schmal und rund 41 cm hoch"),
  ("Adapterscheiben Alu 10 mm (Lochkreis Nabe auf 4 × 100)", "4", 60, "G", "", "nach echter Nabe bohren lassen"),
  ("Aluprofil 80 × 40, Nut 8", "3,2 m", 129, "F", "https://alu-verkauf.de/en/collections/systemprofile-nut-8-40x40/products/aluprofil-systemprofil-80-x-40-nut-8-mm-aw-en-almgsi0-5_eloxiert-schw", "zugeschnitten bestellen"),
  ("Aluprofil 40 × 40 leicht, Nut 8", "9,6 m", 190, "G", "", "zugeschnitten bestellen"),
  ("Winkel, Nutensteine, Schrauben M8, Knotenplatten 5 mm", "1 Satz", 180, "G", "", "Festigkeit 8.8, Schraubensicherung mittelfest"),
  ("Stahlwinkel und Laschen für Lenker- und Federböcke", "1 Satz", 60, "G", "", "5 bis 6 mm Stahl, laserschneiden lassen"),
 ]),
 ("2 Antrieb, Lenkung, Bremse", [
  ("LiFePO4-Akku 48 V / 30 Ah mit BMS, 260 × 180 × 273 mm", "1", 336, "F", "https://www.ebay.de/itm/355991327552", "Lage im Fahrzeug mit dem Hersteller klären, er liegt hier auf der Seite"),
  ("Ladegerät 58,4 V LiFePO4", "1", 60, "G", "", ""),
  ("Getriebemotor BM1418ZXF 48 V / 1500 W, innen 5,4 : 1, rund 555 U/min am Abtrieb", "1", 150, "F*", "https://www.aliexpress.us/item/3256812085617826.html", "Ausführung 48 V und 1500 W. Drehmoment am Abtrieb schriftlich geben lassen, mindestens 20 Nm"),
  ("Kette 420, Ritzel 12 Zähne, Kettenrad 37 Zähne", "1 Satz", 45, "G", "", "Ritzel muss auf die Motorwelle passen, Kettenrad auf das Differenzial"),
  ("Motorregler Flipsky 75100 (VESC-Basis)", "1", 137, "F", "https://www.ebay.de/itm/175957038533", "Hallsensor-Stecker prüfen"),
  ("Schneckengetriebemotor 24 V, 120 W für die Lenkung", "1", 100, "F*", "https://www.ebay.de/itm/397299681958", "mindestens 10 Nm bei rund 40 U/min, vor dem Kauf im Datenblatt prüfen"),
  ("Motortreiber 24 V / 30 A und Winkelsensor am Ritzel", "1", 45, "G", "", ""),
  ("Linearantrieb mit Potentiometer, 50 mm Hub, 750 N (Bremse vorn)", "1", 60, "F*", "https://www.ebay.de/itm/204316623230", ""),
  ("Zugfeder, Haltemagnet 24 V und Seilzug (Federspeicher hinten)", "1 Satz", 45, "G", "", "Magnet muss die Federkraft mit Reserve halten"),
  ("Hauptschalter, Schütz, Vorladung, Sicherungen, Kabel, Stecker", "1 Satz", 130, "G", "", "Sicherung direkt am Akku"),
  ("Spannungswandler 48 auf 24 V und 48 auf 12 V", "2", 50, "G", "", ""),
  ("Not-Aus-Taster, 2 ESP32, CAN-Module, Fernsteuerung mit Empfänger", "1 Satz", 135, "G", "", "Fernsteuerung mit sauberem Failsafe"),
 ]),
 ("3 Liege und Karosserie", [
  ("Birkensperrholz 12 mm, Schaum, Bezug, Kissen", "1 Satz", 130, "G", "", ""),
  ("4-Punkt-Gurt", "1", 45, "G", "", "am Rahmen verschrauben, nie am Sperrholz"),
  ("Alu-Vierkantrohr 25 × 25 × 2 und 20 × 20 × 1,5", "19 + 15 m", 200, "G", "", ""),
  ("Alu-Verbundplatte 3 mm", "6,5 m²", 270, "F", "https://www.ebay.de/b/Dibond-3mm/141296/bn_7005334638", "Nettofläche 4,8 m² plus Verschnitt"),
  ("Polycarbonat 3 mm, UV-stabil", "3 m²", 168, "F", "https://acrylglas-shop.com/polycarbonat-makrolon", "normale Platten vergilben draußen"),
  ("Gasfedern 300 N, ausgezogen rund 480 mm, Hub 200 mm", "2", 30, "F*", "https://www.kaufland.de/product/396647775/", "Längen laut Auslegung prüfen"),
  ("Stangenscharniere, Türschlösser, Dichtungen", "1 Satz", 90, "G", "", ""),
  ("Karosseriekleber, Nieten, Kantenschutz, Folie", "1 Satz", 130, "G", "", ""),
  ("LED-Scheinwerfer, Rücklicht, Blinker", "1 Satz", 80, "G", "", ""),
  ("Getränkehalter und Eimer", "je 1", 10, "G", "", "nicht weglassen"),
 ]),
 ("4 Selbst fahren", [
  ("Lidar RPLIDAR C1", "2", 162, "F", "https://www.generationrobots.com/en/404200-360-rplidar-c1-slamtec.html", "12 m Reichweite, bei Sonne weniger"),
  ("Rechner Raspberry Pi 5, 8 GB, mit Gehäuse und SSD", "1", 180, "G", "", "ein Jetson Orin Nano Super kostet derzeit über 500 €"),
  ("Kamera mit Tiefenbild und eigenem KI-Chip", "1", 200, "G", "", ""),
  ("RTK-GPS mit Antenne", "1", 220, "G", "", "zentimetergenau nur mit Korrekturdienst und freiem Himmel"),
  ("Ultraschall, Lagesensor, Gurtkontakt, Sitzkontakt", "1 Satz", 70, "G", "", ""),
 ]),
]
ges = [sum(t[2] for t in s[1]) for s in T]
o = ["# Stückliste v2", "", "Erzeugt von [`cad/v2/listen.py`](../../cad/v2/listen.py). Preise vom 1. Januar 2027 in Euro. **Nichts davon ist bestellt oder am echten Teil nachgemessen.**", "",
     "| Herkunft | Bedeutung |", "|---|---|", "| F | Angebot mit Preis gefunden |", "| F* | ähnliches Angebot gefunden, Preis mit Aufschlag für Versand und Zoll oder passende Ausführung geschätzt |", "| G | geschätzt |", "",
     "| Ausbaustufe | € |", "|---|---:|"] + [f"| {s[0]} | {eur(g)} |" for s, g in zip(T, ges)]
o += [f"| **Zusammen** | **{eur(sum(ges))}** |", "", f"Plane 15 % Reserve ein, also rund {eur(round(sum(ges) * 1.15, -2))} €. Die Stufen kann man nacheinander kaufen. Nach Stufe 2 fährt das Fahrgestell ferngesteuert.", "",
      "**Sparweg:** Ein gebrauchtes, defektes 110er-Kinderquad liefert Querlenker, Achsschenkel, Naben, Federbeine, Bremsen und Lenkungsteile auf einmal. Die Teile passen dann sicher zusammen.", ""]
for s, g in zip(T, ges):
    o += [f"## Stufe {s[0]}", "", "| Teil | Menge | € | Herkunft | Worauf achten |", "|---|---|---:|---|---|"]
    o += [f"| {f'[{a}]({l})' if l else a} | {n} | {eur(p)} | {h} | {w} |" for a, n, p, h, l, w in s[1]]
    o += [f"| **Summe** | | **{eur(g)}** | | |", ""]
(DOC / "Stueckliste.md").write_text("\n".join(o))
print([*zip([s[0] for s in T], ges)], sum(ges))

P = [("80 × 40", "Längsholm", 2, 1590), ("40 × 40", "Querträger", 7, 320), ("40 × 40", "Schweller", 2, 1140), ("40 × 40", "Ausleger", 6, 214), ("40 × 40", "Heckträger", 2, 630),
     ("40 × 40", "Heckstütze", 2, 160), ("40 × 40", "Heckstrebe, beide Enden auf Gehrung", 2, 250), ("40 × 40", "Federtraverse hinten", 1, 400), ("40 × 40", "Hecktraverse", 1, 320),
     ("40 × 40", "Federturm vorn", 2, 230), ("40 × 40", "Federtraverse vorn", 1, 320)]
N = {"Dreieckfenster": "Dreieckfenster (Scheibe)", "Frontscheibe": "Frontscheibe (Scheibe)", "Heckscheibe": "Heckscheibe (Scheibe)", "Tuer_Fenster": "Tür, Fenster (Scheibe)", "Tuer_unten": "Tür, unten", "Tuer_Dach": "Tür, Dachteil"}
um = lambda x: N.get(x, x).replace("Saeule", "Säule").replace("Tuer", "Tür").replace("Guertel", "Gürtel").replace("Hecktraeger", "Heckträger").replace("Bugtraeger", "Bugträger").replace("aussen", "außen").replace("C_S", "C-S").replace("A_S", "A-S").replace("_", " ")
o = ["# Schnittliste v2", "", "Maße in mm, direkt aus dem CAD-Modell. **Erst die Kaufteile messen, dann sägen.** Weicht die Hinterachse von 760 mm ab, ändern sich Spur und Karosseriebreite.", "",
     "## Aluprofile (Rahmen)", "", "| Profil | Teil | Stück | Länge |", "|---|---|---:|---:|"] + [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in P]
o += ["", "## Vierkantrohr 25 × 25 × 2 (Gerüst)", "", "Länge in der Rohrmitte. Schräge Enden am Gerüst anzeichnen, jedes Rohr mit 20 mm Zugabe sägen.", "", "| Teil | Stück | Länge |", "|---|---:|---:|"]
o += [f"| {um(k)} | {v[1]} | {v[0]} |" for k, v in D["staebe"].items()]
o += [f"| **Zusammen** | | **{sum(a * b for a, b in D['staebe'].values()) / 1000:.1f} m** |".replace(".", ","), "", "Die beiden Türrahmen bestehen aus Rohr 20 × 20 × 1,5, zusammen rund 15 m. Ihre Maße nimmt man am fertigen Gerüst ab.", "",
      "## Platten", "", "Zu jeder Platte gibt es eine Schneidvorlage im Maßstab 1 : 1 als DXF. Platten mit zwei Stück sind links und rechts gespiegelt.", "", "| Platte | Stück | Umriss | Vorlage |", "|---|---:|---|---|"]
EIN = ("Dach", "Frontscheibe", "Motorhaube", "Front", "Heckscheibe", "Heckklappe")
o += [f"| {um(k)} | {1 if k in EIN else 2} | {v[0]} × {v[1]} | [DXF](../../cad/v2/schablonen/{k}.dxf) |" for k, v in D["platten"].items()]
(DOC / "Schnittliste.md").write_text("\n".join(o) + "\n")

# ------------------------------------------------ Massblatt
K = 1600 / 2.75
F = lambda n: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", n)
BL = (20, 50, 110)


def mass(d, p, q, t):
    d.line([p, q], fill=BL, width=3)
    for a in (p, q):
        d.line([(a[0], a[1] - 10), (a[0], a[1] + 10)] if p[1] == q[1] else [(a[0] - 10, a[1]), (a[0] + 10, a[1])], fill=BL, width=3)
    b = d.textlength(t, font=F(26))
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    d.text((m[0] - b / 2, m[1] - 34) if p[1] == q[1] else (m[0] + 14, m[1] - 15), t, font=F(26), fill=BL)


s = Image.open(IMG / "seite.jpg"); d = ImageDraw.Draw(s)
X, Z = (lambda x: 800 - (x - .855) * K), (lambda z: 500 - (z - .6) * K)
mass(d, (X(2.06), Z(-.16)), (X(-.34), Z(-.16)), "2400")
mass(d, (X(1.7), Z(-.06)), (X(0), Z(-.06)), "Radstand 1700")
f = Image.open(IMG / "front.jpg"); d = ImageDraw.Draw(f)
mass(d, (800 - .39 * K, Z(-.07)), (800 + .39 * K, Z(-.07)), "Spur 780")
mass(d, (800 - .474 * K, Z(-.16)), (800 + .474 * K, Z(-.16)), "948")
b = Image.open(IMG / "oben.jpg")
aus = Image.new("RGB", (2300, 1940), (236, 238, 240))
aus.paste(s.crop((0, 60, 1600, 1000)), (0, 90)); aus.paste(f.crop((430, 60, 1130, 1000)), (1600, 90)); aus.paste(b.crop((0, 130, 1600, 870)), (0, 1100))
d = ImageDraw.Draw(aus)
d.text((40, 24), "Heimlieger v2 · Ansichten, Maße in mm", font=F(44), fill=(20, 20, 20))
for i, z in enumerate(("Länge ohne Lidar", "Breite ohne Radläufe: 920", f"Türen offen: {D['offen_mm']['breite']} breit,", f"{D['offen_mm']['hoehe']} hoch", f"Räder: Ø {2 * D['rad_r']}", f"Lenkwinkel: {D['lenkwinkel']}°")):
    if i:
        d.text((1660, 1150 + 52 * i), z, font=F(32), fill=(40, 40, 40))
mass(d, (X(-.47), Z(1.178) + 30), (X(-.47), Z(0) + 30), "1178")
aus.save(IMG / "ansichten.jpg", quality=88)
