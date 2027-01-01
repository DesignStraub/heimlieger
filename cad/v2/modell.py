"""Heimlieger v2: Fahrgestell aus Kaufteilen, Karosserie aus ebenen Platten.

Aufruf:  uv run --with build123d python cad/v2/modell.py [pruefen|export]

Koordinaten in mm: x nach vorn (0 = Hinterachse), y nach links, z nach oben (0 = Strasse).
Kaufteile sind vereinfacht. Ihre Masse stehen oben als Konstanten und muessen am
echten Teil nachgemessen werden, bevor gebohrt oder gesaegt wird.
"""
import json
import math
import sys
from pathlib import Path

from build123d import (Align, Axis, Box, BuildLine, BuildSketch, Circle, Compound, Cylinder, ExportDXF, Location,
                       Plane, Polygon, Polyline, Pos, Rectangle, RegularPolygon, Rot, Sphere, Torus, Vector, Wire,
                       export_step, export_stl, extrude, make_face)

HIER = Path(__file__).resolve().parent

# ------------------------------------------------------------- Hauptmasse
RADSTAND = 1700
RAD_R = 208          # Reifen 4.00-8, rund 415 mm
REIFEN_B = 100
SPUR_Y = 390         # Radmitte: halbe Achsbreite 380 + 10 mm Adapterscheibe
ACHSE_B = 760        # Hinterachs-Set 30 Zoll, Aussenkante Nabe bis Nabe
HOLM_Y = 180         # Mitte Laengsholm
HOLM_Z = (220, 300)
KINGPIN_Y = 328
LENK_MAX = 32        # Grad
B = 460              # halbe Karosseriebreite
GURT_Z = 640         # Guertellinie
DACH_Z, DACH_Y = 1150, 300
TUER_Y = 90          # Scharnierachse neben der Mitte
TUER_AUF = 85
PL = 3               # Plattendicke
TEILE = []


def teil(name, k, gruppe, schritt, material, kg=None, rho=None):
    """kg fest vorgegeben (Kaufteil) oder aus rho in g/cm3."""
    k.label = name
    TEILE.append(dict(name=name, k=k, gruppe=gruppe, schritt=schritt, material=material,
                      kg=kg if kg is not None else k.volume / 1e6 * rho))
    return k


def beide(name, f, *a, **kw):
    """f(s) liefert den Koerper fuer s=+1 (links) und s=-1 (rechts)."""
    for s, n in ((1, "L"), (-1, "R")):
        teil(f"{name}_{n}", f(s), *a, **kw)


def kasten(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def zyl(p, q, r):
    p, q = Vector(*p), Vector(*q)
    return Plane(p, z_dir=q - p) * Cylinder(r, (q - p).length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rohr(p, q, r, w=2):
    return zyl(p, q, r) - zyl(p, q, r - w)


def nutprofil(p, q, b=40, h=40, oben=(0, 0, 1)):
    """Aluprofil Nut 8. h liegt in Richtung 'oben'."""
    p, q = Vector(*p), Vector(*q)
    d = (q - p).normalized()
    o = Vector(*oben)
    o = (o - d * o.dot(d)).normalized()
    pl = Plane(p, x_dir=o.cross(d), z_dir=d)
    L = (q - p).length
    k = pl * Box(b, h, L, align=(Align.CENTER, Align.CENTER, Align.MIN))
    n = round(h / 40)
    schnitt = []
    for i in range(n):
        y = (i - (n - 1) / 2) * 40
        for s in (1, -1):
            schnitt.append(pl * Pos(s * (b / 2 - 6), y) * Box(12.2, 8, L, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        schnitt.append(pl * Pos(0, y) * Cylinder(6, L, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for s in (1, -1):
        schnitt.append(pl * Pos(0, s * (h / 2 - 6)) * Box(8, 12.2, L, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return k - schnitt


def vierkant(p, q, a=25, w=2, oben=(0, 0, 1)):
    p, q = Vector(*p), Vector(*q)
    d = (q - p).normalized()
    o = Vector(*oben)
    if abs(o.dot(d)) > .95:
        o = Vector(1, 0, 0)
    o = (o - d * o.dot(d)).normalized()
    pl = Plane(p, x_dir=o.cross(d), z_dir=d)
    m = (Align.CENTER, Align.CENTER, Align.MIN)
    L = (q - p).length
    return pl * Box(a, a, L, align=m) - pl * Box(a - 2 * w, a - 2 * w, L, align=m)


SCHABLONEN = {}


def platte(name, punkte, innen, t=PL, loecher=()):
    """Ebene Platte aus Eckpunkten der Aussenhaut, Dicke nach innen. Prueft die Ebenheit."""
    P = [Vector(*p) for p in punkte]
    n = Vector(0, 0, 0)
    for a, b in zip(P, P[1:] + P[:1]):
        n += a.cross(b)
    n = n.normalized()
    for p in P:
        assert abs((p - P[0]).dot(n)) < .05, f"{name}: Platte nicht eben ({(p - P[0]).dot(n):.2f} mm)"
    if n.dot(Vector(*innen)) < 0:
        n = n * -1
    f = make_face(Wire.make_polygon(P, close=True))
    k = extrude(f, amount=t, dir=n)
    for l in loecher:
        k -= l
    return k


# ------------------------------------------------------------- 1 Rahmen
R = ("Rahmen", 1, "Alu")
KG80, KG40, KG25 = 3.0, 1.5, .50  # kg je m: 80x40 leicht, 40x40 leicht, Vierkantrohr 25x25x2
x0, x1 = 260, 1850
beide("Laengsholm", lambda s: nutprofil((x0, s * HOLM_Y, 260), (x1, s * HOLM_Y, 260), 40, 80), *R, kg=KG80 * 1.59)
for i, x in enumerate((330, 600, 820, 1130, 1420, 1600, 1830), 1):
    teil(f"Quertraeger_{i}", nutprofil((x, -160, 240), (x, 160, 240)), *R, kg=KG40 * .32)
beide("Heckstuetze", lambda s: nutprofil((290, s * HOLM_Y, 300), (290, s * HOLM_Y, 460), oben=(1, 0, 0)), *R, kg=KG40 * .16)
beide("Hecktraeger", lambda s: nutprofil((310, s * HOLM_Y, 480), (-320, s * HOLM_Y, 480)), *R, kg=KG40 * .63)


def strebe(s):
    k = nutprofil((494, s * HOLM_Y, 270), (231, s * HOLM_Y, 490), oben=(0, 0, 1))
    return k & kasten(310, 700, s * 150, s * 210, 300, 460)


beide("Heckstrebe", strebe, *R, kg=KG40 * .22)
teil("Federtraverse_hinten", nutprofil((10, -200, 520), (10, 200, 520)), *R, kg=KG40 * .4)
teil("Hecktraverse", nutprofil((-300, -160, 480), (-300, 160, 480)), *R, kg=KG40 * .32)
beide("Schweller", lambda s: nutprofil((290, s * 434, 240), (1430, s * 434, 240)), *R, kg=KG40 * 1.14)
for i, x in enumerate((330, 870, 1410), 1):
    beide(f"Ausleger_{i}", lambda s: nutprofil((x, s * 200, 240), (x, s * 414, 240)), *R, kg=KG40 * .214)
beide("Federturm_vorn", lambda s: nutprofil((1700, s * HOLM_Y, 300), (1700, s * HOLM_Y, 530), oben=(1, 0, 0)), *R, kg=KG40 * .23)
teil("Federtraverse_vorn", nutprofil((1700, -160, 510), (1700, 160, 510)), *R, kg=KG40 * .32)

# ------------------------------------------------------------- 2 Hinterachse
H = ("Hinterachse", 2)
AZ = RAD_R
beide("Achsrohr_hinten", lambda s: zyl((0, s * 60, AZ), (0, s * 345, AZ), 18), *H, "Stahl", kg=2.0)
beide("Nabe_hinten", lambda s: zyl((0, s * 345, AZ), (0, s * 372, AZ), 30) + zyl((0, s * 372, AZ), (0, s * 380, AZ), 68), *H, "Stahl", kg=1.0)
teil("Differenzial", zyl((0, -60, AZ), (0, 60, AZ), 62) + zyl((0, 60, AZ), (0, 78, AZ), 34), *H, "Guss", kg=5.0)
# Getriebemotor 5,4 : 1, Kette 420 mit 12 : 37 Zaehnen, alles auf der Schwinge. Die Kettenlaenge bleibt beim Federn gleich.
MX, MZ, R12, R37 = -150, AZ + 30, 12 * 12.7 / 2 / math.pi, 37 * 12.7 / 2 / math.pi
teil("Getriebemotor_48V_1500W", zyl((MX, -95, MZ), (MX, 35, MZ), 60) + zyl((MX, 35, MZ), (MX, 68, MZ), 52) + zyl((MX, 68, MZ), (MX, 90, MZ), 8), *H, "Schwarz", kg=7.5)


def kette():
    """Umriss aus zwei Kreisen und den Aussentangenten, 420er Kette."""
    d = math.hypot(MX, MZ - AZ)
    w, t = math.atan2(MZ - AZ, MX), math.acos((R37 - R12) / d)
    f = lambda m, r, a: (m[0] + r * math.cos(a), 84, m[1] + r * math.sin(a))

    def band(dr):
        pl = [f((0, AZ), R37 + dr, w + t), f((MX, MZ), R12 + dr, w + t), f((MX, MZ), R12 + dr, w - t), f((0, AZ), R37 + dr, w - t)]
        k = extrude(make_face(Wire.make_polygon([Vector(*q) for q in pl], close=True)), amount=5, dir=(0, 1, 0), both=True)
        return k + zyl((0, 79, AZ), (0, 89, AZ), R37 + dr) + zyl((MX, 79, MZ), (MX, 89, MZ), R12 + dr)
    return band(5) - band(-4)


teil("Kettenrad_37", zyl((0, 81, AZ), (0, 87, AZ), R37 - 4.5) - zyl((0, 79, AZ), (0, 89, AZ), 20), *H, "Stahl", kg=.9)
teil("Kettenritzel_12", zyl((MX, 81, MZ), (MX, 87, MZ), R12 - 4.5) - zyl((MX, 79, MZ), (MX, 89, MZ), 8.2), *H, "Stahl", kg=.15)
teil("Kette_420", kette(), *H, "Guss", kg=.7)
beide("Motorhalter", lambda s: kasten(MX - 45, -40, s * 99, s * 104, AZ - 46, AZ + 40) + kasten(-70, -40, s * 99, s * 104.9, AZ - 46, AZ - 20), *H, "Stahl", kg=.6)
teil("Motorplatte", kasten(MX - 45, MX + 45, -99, 62, MZ - 68, MZ - 62), *H, "Stahl", kg=.7)


def schwinge(s):
    return kasten(-45, 300, s * 105, s * 135, AZ - 48, AZ - 18) + zyl((0, s * 105, AZ), (0, s * 135, AZ), 42) \
        - zyl((0, s * 100, AZ), (0, s * 140, AZ), 18.2) + zyl((330, s * 100, 185), (330, s * 140, 185), 20) \
        + kasten(290, 330, s * 105, s * 135, 166, 190)


beide("Schwinge", schwinge, *H, "Stahl", kg=1.7)
teil("Schwingenquerrohr", zyl((230, -105, AZ - 33), (230, 105, AZ - 33), 13), *H, "Stahl", kg=.5)
beide("Schwingenlager", lambda s: kasten(305, 355, s * 142, s * 150, 165, 220) + kasten(305, 355, s * 92, s * 98, 165, 220), *H, "Stahl", kg=.3)


def feder(p, q, r=22):
    a, b = Vector(*p), Vector(*q)
    d = (b - a).normalized()
    L = (b - a).length
    k = zyl(a, b, 7) + zyl(a + d * 18, a + d * L * .55, 13)
    for i in range(9):  # Schraubenfeder als Ringstapel
        k += Plane(a + d * (L * .2 + i * L * .075), z_dir=d) * Torus(r - 4, 4)
    return k + Plane(a, z_dir=(1, 0, 0) if abs(d.X) < .5 else (0, 1, 0)) * Cylinder(11, 26) \
        + Plane(b, z_dir=(1, 0, 0) if abs(d.X) < .5 else (0, 1, 0)) * Cylinder(11, 26)


beide("Federbein_hinten", lambda s: feder((40, s * 120, AZ + 54), (10, s * 120, 485)), *H, "Feder", kg=1.1)

# ------------------------------------------------------------- 3 Vorderachse
V = ("Vorderachse", 3)
X = RADSTAND


def lenker(s, yi, zi, ya, za):
    k = zyl((X, s * ya, za - 14), (X, s * ya, za + 14), 15)
    for dx in (-100, 100):
        k += zyl((X + dx, s * yi, zi), (X + .12 * dx, s * ya, za), 10) + zyl((X + dx - 20, s * yi, zi), (X + dx + 20, s * yi, zi), 14)
    return k


beide("Querlenker_unten", lambda s: lenker(s, 40, 165, KINGPIN_Y, 150), *V, "Stahl", kg=1.3)
beide("Querlenker_oben", lambda s: lenker(s, 128, 348, KINGPIN_Y, 300), *V, "Stahl", kg=.9)
beide("Lenkerbock_unten", lambda s: kasten(1574, 1579, s * 18, s * 62, 150, 220) + kasten(1621, 1626, s * 18, s * 62, 150, 220)
      + kasten(1774, 1779, s * 18, s * 62, 150, 220) + kasten(1821, 1826, s * 18, s * 62, 150, 220), *V, "Stahl", kg=.5)


def bock_oben(s):
    k = None
    for x in (1600, 1800):
        a = kasten(x - 40, x + 40, s * 105, s * 200, 300, 306) + kasten(x - 27, x - 22, s * 110, s * 146, 306, 366) \
            + kasten(x + 22, x + 27, s * 110, s * 146, 306, 366)
        k = a if k is None else k + a
    return k


beide("Lenkerbock_oben", bock_oben, *V, "Stahl", kg=.9)


def achsschenkel(s):
    return zyl((X, s * KINGPIN_Y, 166), (X, s * KINGPIN_Y, 284), 14) + zyl((X, s * KINGPIN_Y, AZ), (X, s * 372, AZ), 12) \
        + zyl((X, s * (KINGPIN_Y + 2), 200), (1612, s * 300, 200), 9)


beide("Achsschenkel", achsschenkel, *V, "Stahl", kg=1.4)
beide("Nabe_vorn", lambda s: zyl((X, s * 347, AZ), (X, s * 372, AZ), 28) + zyl((X, s * 372, AZ), (X, s * 380, AZ), 68)
      - zyl((X, s * 340, AZ), (X, s * 373, AZ), 12.2), *V, "Stahl", kg=.9)
beide("Federbein_vorn", lambda s: feder((X, s * 262, 172), (X, s * 236, 505)), *V, "Feder", kg=1.2)
beide("Federbock_vorn", lambda s: kasten(X - 24, X - 18, s * 200, s * 252, 480, 528) + kasten(X + 18, X + 24, s * 200, s * 252, 480, 528), *V, "Stahl", kg=.3)

# ------------------------------------------------------------- 4 Raeder


def reifen(x, s):
    c = (x, s * SPUR_Y, AZ)
    k = zyl((x, s * (SPUR_Y - 50), AZ), (x, s * (SPUR_Y + 50), AZ), RAD_R) - zyl((x, s * (SPUR_Y - 51), AZ), (x, s * (SPUR_Y + 51), AZ), 104)
    k = k.fillet(22, k.edges().filter_by(lambda e: e.length > 1000))
    for dy in (-22, 0, 22):
        r = zyl((x, s * SPUR_Y + dy - 2.5, AZ), (x, s * SPUR_Y + dy + 2.5, AZ), RAD_R + 1)
        k -= r - zyl((x, s * SPUR_Y + dy - 3, AZ), (x, s * SPUR_Y + dy + 3, AZ), RAD_R - 6)
    return k


def felge(x, s):
    k = rohr((x, s * (SPUR_Y - 42), AZ), (x, s * (SPUR_Y + 42), AZ), 104, 5)
    k += zyl((x, s * 390, AZ), (x, s * 396, AZ), 100)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k += zyl((x + 50 * math.cos(a), s * 396, AZ + 50 * math.sin(a)), (x + 50 * math.cos(a), s * 408, AZ + 50 * math.sin(a)), 9)
        a = math.radians(90 * i)
        k -= zyl((x + 74 * math.cos(a), s * 380, AZ + 74 * math.sin(a)), (x + 74 * math.cos(a), s * 400, AZ + 74 * math.sin(a)), 15)
    return k


for x, n in ((0, "H"), (X, "V")):
    for s, l in ((1, "L"), (-1, "R")):
        teil(f"Adapterscheibe_{n}{l}", zyl((x, s * 380, AZ), (x, s * 390, AZ), 68), "Raeder", 4, "Alu", kg=.35)
        teil(f"Reifen_{n}{l}", reifen(x, s), "Raeder", 4, "Gummi", kg=2.6)
        teil(f"Felge_{n}{l}", felge(x, s), "Raeder", 4, "Felge", kg=2.4)

# ------------------------------------------------------------- 5 Lenkung
L = ("Lenkung", 5)
teil("Zahnstangenlenkung", zyl((1546, -150, 200), (1546, 150, 200), 18) + kasten(1524, 1568, 50, 100, 178, 222), *L, "Guss", kg=2.0)
beide("Spurstange", lambda s: zyl((1546, s * 150, 200), (1606, s * 292, 200), 7), *L, "Stahl", kg=.3)
teil("Lenkmotor", kasten(1452, 1522, 40, 110, 174, 219) + zyl((1300, 75, 187), (1452, 75, 187), 31), *L, "Schwarz", kg=2.2)
teil("Lenkgeber", kasten(1512, 1523.5, 112, 140, 186, 214), *L, "Platine", kg=.05)

# ------------------------------------------------------------- 6 Bremse
BR = ("Bremse", 6)
beide("Bremsscheibe_vorn", lambda s: zyl((X, s * 352, AZ), (X, s * 356, AZ), 66) - zyl((X, s * 350, AZ), (X, s * 358, AZ), 28.2), *BR, "Stahl", kg=.4)
beide("Bremssattel_vorn", lambda s: kasten(X + 42, X + 84, s * 343, s * 350, AZ - 24, AZ + 24), *BR, "Rot", kg=.5)
beide("Bremsscheibe_hinten", lambda s: zyl((0, s * 206, AZ), (0, s * 210, AZ), 90) - zyl((0, s * 204, AZ), (0, s * 212, AZ), 18.2), *BR, "Stahl", kg=.8)
beide("Bremssattel_hinten", lambda s: kasten(55, 105, s * 184, s * 232, AZ - 25, AZ + 30) - kasten(50, 95, s * 204, s * 212, AZ - 40, AZ + 45), *BR, "Rot", kg=.6)
teil("Bremsaktor_vorn", kasten(1180, 1230, -150, -100, 262, 305) + zyl((1230, -125, 283), (1385, -125, 283), 14), *BR, "Schwarz", kg=1.5)
teil("Federspeicher_hinten", zyl((430, -130, 282), (590, -130, 282), 16) + kasten(390, 430, -152, -108, 262, 302), *BR, "Rot", kg=1.0)

# ------------------------------------------------------------- 7 Akku und Elektrik
E = ("Elektrik", 7)
teil("Akkuwanne", kasten(800, 1150, -158, 158, 178, 181) + kasten(842, 845, -158, 158, 181, 215) + kasten(1105, 1108, -158, 158, 181, 215), *E, "Alu", kg=.9)
teil("Akku_48V_30Ah", kasten(846, 1104, -136, 136, 182, 362), *E, "Blau", kg=12.7)
teil("Elektrikkasten", kasten(-285, 85, -160, 160, 542, 690), *E, "Schwarz", kg=6.0)
teil("Hauptschalter", zyl((-335, 300, 480), (-352, 300, 480), 24), *E, "Rot", kg=.3)

# ------------------------------------------------------------- 8 Liege
S = ("Liege", 8)
LT = 40  # Lehnenwinkel zur Waagerechten
SX, SZ = 560, 312


def brett(xa, za, xb, zb, br, t=12, off=0):
    d = Vector(xb - xa, 0, zb - za)
    n = Vector(-d.Z, 0, d.X).normalized()
    if n.Z < 0:
        n = n * -1
    p = [Vector(xa, 0, za) + n * off, Vector(xb, 0, zb) + n * off]
    f = make_face(Wire.make_polygon([(v.X, -br / 2, v.Z) for v in p] + [(v.X, br / 2, v.Z) for v in reversed(p)], close=True))
    return extrude(f, amount=t, dir=n)


lehne = (SX - 690, SZ + 690 * math.tan(math.radians(LT)), SX, SZ)
for n, (a, br) in {"Lehne": (lehne, 480), "Sitz": ((SX + 12, SZ - 8, 1010, 430), 460), "Wade": ((1016, 430, 1535, 318), 380)}.items():
    teil(f"Brett_{n}", brett(*a, br), *S, "Holz", rho=.68)
    xa, za, xb, zb = a
    if n == "Lehne":  # Platz fuer das Sitzpolster
        xb, zb = xb - 64, zb + 64 * math.tan(math.radians(LT))
    if n == "Sitz":
        xa, za = xa + 3, za + .8
    if n == "Wade":  # die Fersen liegen direkt auf dem Brett
        xb, zb = 1400, 430 - 112 * 384 / 519
    teil(f"Polster_{n}", brett(xa, za, xb, zb, br - 10, 60, 13), *S, "Polster", rho=.06)
teil("Fussbrett", kasten(1545, 1557, -198, 198, 303, 612), *S, "Holz", rho=.68)
teil("Kopfkissen", Pos(-45, 0, 985) * Rot(0, LT, 0) * Box(150, 340, 60), *S, "Weiss", kg=.5)
teil("Beckengurt", kasten(560, 610, -231, 231, 408, 412), *S, "Gurt", kg=1.5)
teil("Lehnenstuetze", kasten(-190, -165, -195, 195, 500, 915) - kasten(-200, -155, -168, 168, 525, 890), *S, "Alu", kg=1.0)
teil("Getraenkehalter", rohr((785, -331, 560), (785, -331, 650), 44, 3) + zyl((785, -331, 560), (785, -331, 563), 44), *S, "Schwarz", kg=.2)
teil("Eimer", rohr((520, 340, 264), (520, 340, 470), 72, 2) + zyl((520, 340, 264), (520, 340, 267), 72), *S, "Gelb", kg=.4)
teil("Not_Aus_innen", zyl((700, 331, 642), (700, 331, 662), 22) + kasten(668, 732, 301, 361, 612.5, 642), *S, "Rot", kg=.3)
beide("Armlehne", lambda s: kasten(330, 740, s * 300, s * 362, 590, 612) + kasten(640, 665, s * 318, s * 343, 263.5, 590), *S, "Polster", kg=.5)
beide("Bodenblech", lambda s: kasten(350, 1430, s * 202, s * 428, 260, 263), *S, "Dibond_dunkel", rho=1.27)

teil("Unterboden_hinten", kasten(360, 798, -158, 158, 216, 219), *S, "Dibond_dunkel", rho=1.27)
teil("Unterboden_vorn", kasten(1152, 1290, -158, 158, 216, 219), *S, "Dibond_dunkel", rho=1.27)

# ------------------------------------------------------------- 9 Geruest
G = ("Geruest", 9, "Alu_dunkel")
i_ = 16
YB, ZB, YD, ZD = B - i_, GURT_Z - 12, DACH_Y - 10, DACH_Z - 18


STAEBE = {}


def stab(name, p, q, paar=True):
    laenge = (Vector(*p) - Vector(*q)).length / 1000
    STAEBE[name] = (round(laenge * 1000), 2 if paar else 1)
    if paar:
        beide(name, lambda s: vierkant((p[0], s * p[1], p[2]), (q[0], s * q[1], q[2])), *G, kg=KG25 * laenge)
    else:
        teil(name, vierkant(p, q), *G, kg=KG25 * laenge)


stab("Tuerpfosten_hinten", (270, YB, 260), (270, YB, ZB))
stab("Tuerpfosten_vorn", (1222, YB, 260), (1222, YB, ZB))
stab("Guertelrohr_hinten", (-322, YB, ZB), (257, YB, ZB))
stab("Guertelrohr_vorn", (1235, YB, ZB), (1535, YB, ZB))
stab("C_Saeule", (270, YB, ZB + 13), (88, YD, ZD - 13))
stab("A_Saeule", (1530, YB, ZB + 13), (628, YD, ZD - 13))
stab("Dachrohr_hinten", (75, YD, ZD), (-135, YD, ZD))
stab("Dachholm", (600, 62, ZD), (100, 62, ZD))
stab("Dachspriegel_hinten", (-148, -YD - 12, ZD), (-148, YD + 12, ZD), False)
stab("Dachspriegel_Mitte", (88, -YD - 12, ZD), (88, YD + 12, ZD), False)
stab("Dachspriegel_vorn", (620, -YD - 12, ZD), (620, YD + 12, ZD), False)
stab("Windlauf", (1548, -YB - 12, ZB), (1548, YB + 12, ZB), False)
stab("Heckrohr", (-322, YB, ZB - 13), (-322, YB, 262))
stab("Heckscheibenrohr", (-322, YB, ZB + 13), (-150, YD, ZD - 13))
stab("Heckquerrohr_oben", (-322, -YB + 13, ZB), (-322, YB - 13, ZB), False)
stab("Heckquerrohr_unten", (-322, -YB + 13, 275), (-322, YB - 13, 275), False)
stab("Haubenrohr", (1562, YB, ZB - 10), (1958, YB, 486))
stab("Bugrohr", (1972, YB, 470), (1972, YB, 250))
stab("Bugquerrohr_oben", (1972, -YB - 12, 482), (1972, YB + 12, 482), False)
stab("Bugquerrohr_unten", (1972, -YB + 13, 262), (1972, YB - 13, 262), False)
stab("Bugtraeger", (1850, 180, 262), (1959, 180, 262))
stab("Hecktraeger_aussen", (-322, 180, 455), (-322, 180, 290))

# ------------------------------------------------------------- 10 Platten und Scheiben
K = ("Karosserie", 10)
DI, GL = 1.27, 1.2  # g/cm3: Alu-Verbund 3 mm (3,8 kg/m2), Polycarbonat


def bogen(x, s):
    return zyl((x, s * (B - 20), AZ), (x, s * (B + 20), AZ), 250)


def haube_z(x):
    return GURT_Z - (x - 1560) * (GURT_Z - 500) / 430


def spiegeln(p, s):
    return [(a, s * b, c) for a, b, c in p]


def haut(name, pts, innen, material, paar=True, loch=None, schritt=10, gruppe="Karosserie"):
    rho = GL if material == "Scheibe" else DI
    if paar:
        beide(name, lambda s: platte(name, spiegeln(pts, s), (innen[0], s * innen[1], innen[2]), loecher=[loch(s)] if loch else ()),
              gruppe, schritt, material, rho=rho)
    else:
        teil(name, platte(name, pts, innen), gruppe, schritt, material, rho=rho)
    SCHABLONEN[name] = pts, loch


Sb = 4  # Fuge an der Tuer
haut("Seite_hinten", [(-340, B, 250), (283, B, 250), (283, B, GURT_Z), (-340, B, GURT_Z)], (0, -1, 0), "Lack", loch=lambda s: bogen(0, s))
haut("Seite_vorn", [(1209, B, 205), (1990, B, 230), (1990, B, 500), (1560, B, GURT_Z), (1209, B, GURT_Z)], (0, -1, 0), "Lack", loch=lambda s: bogen(X, s))
haut("Schwellerblende", [(283, B, 205), (1209, B, 205), (1209, B, 326), (283, B, 326)], (0, -1, 0), "Dibond_dunkel")
haut("C_Blende", [(-340, B, GURT_Z), (283, B, GURT_Z), (103, DACH_Y, DACH_Z), (-150, DACH_Y, DACH_Z)], (0, -1, -.3), "Lack")
haut("Dreieckfenster", [(1209, B, GURT_Z), (1560, B, GURT_Z), (640, DACH_Y, DACH_Z), (619, DACH_Y, DACH_Z)], (0, -1, -.3), "Scheibe")
dach = [(-150, -300), (103, -300), (103, -TUER_Y + 2), (617, -TUER_Y + 2), (617, -300), (640, -300)]
dach = dach + [(x, -y) for x, y in reversed(dach)]
haut("Dach", [(x, y, DACH_Z) for x, y in dach], (0, 0, -1), "Dibond_dunkel", False)
haut("Frontscheibe", [(640, -DACH_Y, DACH_Z), (1560, -B, GURT_Z), (1560, B, GURT_Z), (640, DACH_Y, DACH_Z)], (-1, 0, -1), "Scheibe", False)
haut("Motorhaube", [(1560, -B, GURT_Z), (1990, -B, 500), (2060, -330, haube_z(2060)), (2060, 330, haube_z(2060)), (1990, B, 500), (1560, B, GURT_Z)],
     (0, 0, -1), "Lack", False)
haut("Front", [(2060, -330, 230), (2060, 330, 230), (2060, 330, haube_z(2060)), (2060, -330, haube_z(2060))], (-1, 0, 0), "Dibond_dunkel", False)
# Die Bugecke ist leicht geknickt: untere und obere Kante liegen in einer senkrechten Ebene
haut("Bugecke", [(1990, B, 230), (2060, 330, 230), (2060, 330, haube_z(2060)), (1990, B, 500)], (-1, -1, 0), "Lack")
haut("Heckscheibe", [(-150, -DACH_Y, DACH_Z), (-150, DACH_Y, DACH_Z), (-340, B, GURT_Z), (-340, -B, GURT_Z)], (1, 0, -.3), "Scheibe", False)
haut("Heckklappe", [(-340, -B, 250), (-340, B, 250), (-340, B, GURT_Z), (-340, -B, GURT_Z)], (1, 0, 0), "Lack", False)


def radlauf(x, s):
    return zyl((x, s * B, AZ), (x, s * (B + 14), AZ), 266) - zyl((x, s * (B - 1), AZ), (x, s * (B + 15), AZ), 250) \
        - kasten(x - 300, x + 300, s * (B - 5), s * (B + 20), -100, 232)


for x, n in ((0, "hinten"), (X, "vorn")):
    beide(f"Radlauf_{n}", lambda s: radlauf(x, s), *K, "Gummi", kg=.25)

# Trennwaende halten Spritzwasser aus dem Innenraum
beide("Radwand_vorn_quer", lambda s: kasten(1441, 1444, s * 202, s * 444, 264, 612), *K, "Dibond_dunkel", rho=DI)
beide("Radwand_vorn_laengs", lambda s: kasten(1444, 1557, s * 199, s * 202, 303, 612), *K, "Dibond_dunkel", rho=DI)
beide("Radwand_hinten_quer", lambda s: kasten(252, 255, s * 245, s * 428, 264, 612), *K, "Dibond_dunkel", rho=DI)
beide("Radwand_hinten_oben", lambda s: kasten(-308, 252, s * 245, s * 430, 609, 612), *K, "Dibond_dunkel", rho=DI)

# ------------------------------------------------------------- 11 Fluegeltueren
T = ("Tuer", 11)
t0, t1, o0, o1, tz = 287, 1205, 107, 613, 330
haut("Tuer_unten", [(t0, B, tz), (t1, B, tz), (t1, B, GURT_Z), (t0, B, GURT_Z)], (0, -1, 0), "Lack", schritt=11, gruppe="Tuer")
haut("Tuer_Fenster", [(t0, B, GURT_Z), (t1, B, GURT_Z), (o1, DACH_Y, DACH_Z), (o0, DACH_Y, DACH_Z)], (0, -1, -.3), "Scheibe", schritt=11, gruppe="Tuer")
haut("Tuer_Dach", [(o0, TUER_Y, DACH_Z), (o1, TUER_Y, DACH_Z), (o1, DACH_Y, DACH_Z), (o0, DACH_Y, DACH_Z)], (0, 0, -1), "Dibond_dunkel", schritt=11, gruppe="Tuer")


def tuerrahmen(s):
    y, yd = YB, YD
    a, b, c, d = t0 + 23, t1 - 17, o0 + 24, o1 - 56
    P = [((a, y, tz + 16), (b, y, tz + 16)), ((a, y, tz + 16), (a, y, ZB)), ((b, y, tz + 16), (b, y, ZB)), ((a, y, ZB), (b, y, ZB)),
         ((a, y, ZB), (c, yd, ZD)), ((b, y, ZB), (d, yd, ZD)), ((c, yd, ZD), (d, yd, ZD)),
         ((c, yd, ZD), (c, TUER_Y + 14, ZD)), ((d, yd, ZD), (d, TUER_Y + 14, ZD)), ((c, TUER_Y + 14, ZD), (d, TUER_Y + 14, ZD)), ((238, TUER_Y + 24, ZD), (238, yd - 10, ZD))]
    k = None
    for p, q in P:
        v = vierkant((p[0], s * p[1], p[2]), (q[0], s * q[1], q[2]), 20, 1.5)
        k = v if k is None else k + v
    return k


beide("Tuerrahmen", tuerrahmen, *T, "Alu_dunkel", kg=.30 * 6.9)
beide("Scharnier", lambda s: zyl((o0 + 30, s * TUER_Y, DACH_Z + 5), (o1 - 30, s * TUER_Y, DACH_Z + 5), 5), *T, "Stahl", kg=.5)
# Gasfeder: unten auf einer Konsole an der C-Saeule, oben an der Quersprosse im Tuerdach
GF_U, GF_O = (238, 334, 858), (238, 220, 1114)
beide("Gasfeder", lambda s: zyl((GF_U[0], s * GF_U[1], GF_U[2]), tuple(GF_U[i] * .3 * (s if i == 1 else 1) + GF_O[i] * .7 * (s if i == 1 else 1) for i in range(3)), 9)
      + zyl((GF_U[0], s * GF_U[1], GF_U[2]), (GF_O[0], s * GF_O[1], GF_O[2]), 4), *T, "Schwarz", kg=.3)
beide("Gasfederkonsole", lambda s: kasten(183, 250, s * 340, s * 346, 842, 874) + kasten(183, 189, s * 340, s * 362, 842, 874), *T, "Stahl", kg=.1)
beide("Tuergriff", lambda s: kasten(1040, 1150, s * B, s * (B + 12), 560, 580), *T, "Schwarz", kg=.15)

# ------------------------------------------------------------- 12 Licht und Sensoren
N = ("Licht_Sensoren", 12)
beide("Scheinwerfer", lambda s: kasten(2060, 2068, s * 130, s * 318, 430, 462), *N, "Licht_weiss", kg=.4)
teil("Lichtleiste_vorn", kasten(2060, 2064, -130, 130, 444, 450), *N, "Licht_weiss", kg=.1)
beide("Blinker_vorn", lambda s: kasten(2060, 2066, s * 270, s * 318, 408, 424), *N, "Licht_orange", kg=.1)
teil("Lidar_vorn", zyl((2085, 0, 315), (2085, 0, 356), 28) + kasten(2060, 2115, -40, 40, 300, 315), *N, "Sensor", kg=.2)
teil("Lidar_hinten", zyl((-365, 0, 315), (-365, 0, 356), 28) + kasten(-395, -340, -40, 40, 300, 315), *N, "Sensor", kg=.2)
teil("Kamera_vorn", kasten(600, 645, -45, 45, DACH_Z, DACH_Z + 28), *N, "Sensor", kg=.1)
teil("GPS_Antenne", zyl((-60, 0, DACH_Z), (-60, 0, DACH_Z + 20), 45), *N, "Weiss", kg=.2)
teil("Ruecklicht", kasten(-348, -340, -400, 400, 560, 578), *N, "Licht_rot", kg=.4)
beide("Blinker_hinten", lambda s: kasten(-348, -340, s * 350, s * 400, 535, 552), *N, "Licht_orange", kg=.1)
for i, y in enumerate((-280, -140, 140, 280), 1):
    teil(f"Ultraschall_vorn_{i}", zyl((2060, y, 290), (2066, y, 290), 10), *N, "Sensor", kg=.02)

NACH = {t["name"]: t for t in TEILE}


# ------------------------------------------------------------- Fahrgast 1,85 m (nur Pruefkoerper)
def fahrgast():
    r = math.radians(LT)
    dx, dz = -math.cos(r), math.sin(r)
    nx, nz = math.sin(r), math.cos(r)
    h = (600, 480)
    po = lambda d, n=0: (h[0] + dx * d + nx * n, h[1] + dz * d + nz * n)
    k = []
    for s in (1, -1):
        a, sch = po(530, 15), po(530, 15)
        k.append(zyl((h[0], s * 90, h[1]), (1030, s * 105, 590), 72))
        k.append(Pos(1030, s * 105, 590) * Sphere(68))
        k.append(zyl((1030, s * 105, 590), (1465, s * 90, 430), 50))
        k.append(kasten(1440, 1540, s * 50, s * 140, 345, 595))
        k.append(zyl((sch[0], s * 195, sch[1]), (380, s * 265, 660), 46))
        k.append(zyl((380, s * 265, 660), (640, s * 255, 665), 38))
    a, b = po(-20), po(540)
    k.append(zyl((a[0], 0, a[1]), (b[0], 0, b[1]), 125))
    k.append(zyl((po(300)[0], -110, po(300)[1]), (po(300)[0], 110, po(300)[1]), 110))
    k.append(Pos(po(735, 20)[0], 0, po(735, 20)[1]) * Sphere(108))
    return Compound(k)


# ------------------------------------------------------------- Bewegungen
def dreh(k, p, d, grad):
    return k.rotate(Axis(p, d), grad)


TUERTEILE = ("Tuer_unten", "Tuer_Fenster", "Tuer_Dach", "Tuerrahmen", "Tuergriff")


def tuer(s, grad):
    n = "L" if s > 0 else "R"
    return [dreh(NACH[f"{t}_{n}"]["k"], (0, s * TUER_Y, DACH_Z + 5), (1, 0, 0), s * grad) for t in TUERTEILE]


def rad_vorn(s, lenk, hub):
    n = "L" if s > 0 else "R"
    return [Pos(0, 0, hub) * dreh(NACH[f"{t}_V{n}"]["k"], (X, s * KINGPIN_Y, 0), (0, 0, 1), lenk) for t in ("Reifen", "Felge")]


def schnitt(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    for c in "XYZ":
        if getattr(ba.max, c) <= getattr(bb.min, c) or getattr(bb.max, c) <= getattr(ba.min, c):
            return 0
    i = a & b
    if i is None:
        return 0
    return sum(x.volume for x in i) if isinstance(i, (list, tuple)) else (i.volume or 0)


ERLAUBT = {("Hauptschalter", "Heckklappe"), ("Front", "Lidar_vorn"), ("Heckklappe", "Lidar_hinten"),
           ("C_Saeule_L", "Gasfederkonsole_L"), ("C_Saeule_R", "Gasfederkonsole_R")}  # Durchbrueche und Schraubstellen


def melde(wo, a, b, na, nb):
    v = schnitt(a, b)
    return [(wo, na, nb, round(v))] if v > 150 and (na, nb) not in ERLAUBT else []


def p_ruhe(rest, n):
    """Ruhelage, alle gegen alle. Gewollt sind nur Gehrungen im Platten- und Rohrstoss."""
    f, stoss = [], {"Geruest", "Karosserie"}
    for i, a in enumerate(TEILE):
        if i % n != rest:
            continue
        for b in TEILE[i + 1:]:
            if a["gruppe"] in stoss and b["gruppe"] in stoss:
                continue
            if a["gruppe"] == b["gruppe"] and a["gruppe"] in ("Tuer", "Vorderachse", "Hinterachse"):
                continue
            f += melde("Ruhe", a["k"], b["k"], a["name"], b["name"])
    return f


def p_lenkung(hub):
    f = []
    fest = [t for t in TEILE if t["gruppe"] not in ("Raeder", "Vorderachse", "Bremse", "Lenkung")]
    fest += [t for t in TEILE if t["name"].startswith(("Federbock_vorn", "Federbein_vorn", "Lenkmotor", "Zahnstangen", "Lenkerbock"))]
    for lenk in (-LENK_MAX, -16, 0, 16, LENK_MAX):
        for k in rad_vorn(1, lenk, hub):
            for t in fest:
                f += melde(f"Lenkung {lenk} Grad, Hub {hub}", k, t["k"], "Rad vorn", t["name"])
    return f


def p_hinten(_):
    f = []
    for hub in (-30, 50):
        for a in ("Getriebemotor_48V_1500W", "Kette_420", "Motorhalter_L", "Motorplatte", "Differenzial", "Reifen_HL", "Achsrohr_hinten_L"):
            for t in TEILE:
                if t["gruppe"] not in ("Hinterachse", "Raeder", "Bremse"):
                    f += melde(f"Hinterachse Hub {hub}", Pos(0, 0, hub) * NACH[a]["k"], t["k"], a, t["name"])
    return f


def p_tuer(g):
    f, li, re = [], tuer(1, g), tuer(-1, g)
    for k in li:
        for t in TEILE:
            if t["gruppe"] != "Tuer":
                f += melde(f"Tuer {g} Grad", k, t["k"], "Tuer links", t["name"])
        for b in re:  # Gegenseite
            f += melde(f"Tuer {g} Grad", k, b, "Tuer links", "Tuer rechts")
    return f


def p_gasfeder(g):
    w = math.radians(g)
    dy, dz = GF_O[1] - TUER_Y, GF_O[2] - DACH_Z - 5
    o = (GF_O[0], TUER_Y + dy * math.cos(w) - dz * math.sin(w), DACH_Z + 5 + dy * math.sin(w) + dz * math.cos(w))
    a, b = Vector(*GF_U), Vector(*o)
    k = zyl(a + (b - a) * .06, a + (b - a) * .92, 9)
    f = []
    for t in TEILE:
        if t["gruppe"] != "Tuer":
            f += melde(f"Gasfeder {g} Grad", k, t["k"], "Gasfeder", t["name"])
    for t in tuer(1, g):
        f += melde(f"Gasfeder {g} Grad", k, t, "Gasfeder", "Tuer links")
    return f


def p_gast(_):
    f = []
    for c in fahrgast().solids():
        for t in TEILE:
            if t["gruppe"] != "Liege":
                f += melde("Fahrgast 1,85 m", c, t["k"], "Koerper", t["name"])
    return f


def _lauf(a):
    return globals()[a[0]](*a[1:])


def pruefen():
    from multiprocessing import get_context
    jobs = [("p_ruhe", i, 6) for i in range(6)] + [("p_lenkung", h) for h in (-30, 0, 50)] + [("p_hinten", 0), ("p_gast", 0)]
    jobs += [("p_tuer", g) for g in (3, 5, 20, 45, 70, TUER_AUF)] + [("p_gasfeder", g) for g in (0, 10, 30, 50, 70, TUER_AUF)]
    with get_context("spawn").Pool(4) as p:
        return [f for r in p.imap(_lauf, jobs) for f in r]


def daten():
    alle = Compound([t["k"] for t in TEILE])
    bb = alle.bounding_box()
    auf = Compound(tuer(1, TUER_AUF)).bounding_box()
    sp = [sum(t["kg"] * getattr(t["k"].center(), c) for t in TEILE) / sum(t["kg"] for t in TEILE) for c in "XYZ"]
    gr = {}
    for t in TEILE:
        gr[t["gruppe"]] = gr.get(t["gruppe"], 0) + t["kg"]
    fl = {m: sum(t["k"].volume / PL / 1e6 for t in TEILE if t["material"] == m and t["gruppe"] in ("Karosserie", "Tuer", "Liege")) for m in ("Lack", "Dibond_dunkel", "Scheibe")}
    fg = fahrgast().solids()
    fm = sum(s.volume for s in fg)
    fsp = [sum(s.volume * getattr(s.center(), c) for s in fg) / fm for c in "XYZ"]
    return dict(groesse_mm=[round(bb.size.X), round(bb.size.Y), round(bb.size.Z)],
                offen_mm=dict(breite=round(2 * auf.max.Y), hoehe=round(auf.max.Z)),
                gasfeder=[GF_U, GF_O], radstand=RADSTAND, spur=2 * SPUR_Y, lenkwinkel=LENK_MAX, rad_r=RAD_R,
                leer_kg=round(sum(t["kg"] for t in TEILE), 1), schwerpunkt_mm=[round(v) for v in sp],
                fahrgast_schwerpunkt_mm=[round(v) for v in fsp],
                gruppen_kg={k: round(v, 1) for k, v in gr.items()}, flaechen_m2={k: round(v, 2) for k, v in fl.items()})


def export():
    stl = HIER / "stl"
    stl.mkdir(exist_ok=True)
    for f in stl.glob("*.stl"):
        f.unlink()
    for t in TEILE:
        export_stl(t["k"], str(stl / f"{t['name']}.stl"), tolerance=.15, angular_tolerance=.12)
    export_stl(fahrgast(), str(stl / "_Fahrgast.stl"), tolerance=.5)
    gruppen = []
    for g in dict.fromkeys(t["gruppe"] for t in TEILE):
        c = Compound([t["k"] for t in TEILE if t["gruppe"] == g])
        c.label = g
        c.children = [t["k"] for t in TEILE if t["gruppe"] == g]
        gruppen.append(c)
    bau = Compound(children=gruppen)
    bau.label = "Heimlieger_v2"
    export_step(bau, str(HIER / "heimlieger_v2.step"))
    dxf = HIER / "schablonen"
    dxf.mkdir(exist_ok=True)
    masse = {}
    for name, (pts, loch) in SCHABLONEN.items():
        k = (NACH.get(name) or NACH[name + "_L"])["k"]
        fl = max(k.faces(), key=lambda a: a.area)
        flach = Plane(fl.center(), z_dir=fl.normal_at()).to_local_coords(fl)
        ex = ExportDXF()
        ex.add_shape(flach)
        ex.write(str(dxf / f"{name}.dxf"))
        s = flach.bounding_box().size
        masse[name] = [round(max(s.X, s.Y)), round(min(s.X, s.Y)), round(fl.area / 1e6, 3)]
    (HIER / "teile.json").write_text(json.dumps([{k: (round(v, 3) if k == "kg" else v) for k, v in t.items() if k != "k"} for t in TEILE], indent=1))
    d = daten()
    d["platten"] = masse
    d["staebe"] = STAEBE
    (HIER / "daten.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    return d


if __name__ == "__main__":
    modus = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
    print(len(TEILE), "Teile")
    if modus == "pruefen":
        for f in pruefen():
            print("KOLLISION", *f, sep=" | ")
        print(json.dumps(daten(), indent=1, ensure_ascii=False))
    else:
        print(json.dumps(export(), indent=1, ensure_ascii=False))
