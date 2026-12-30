"""HEIMLIEGER - Aufbau des CAD-Modells in Fusion 360.

Aufruf ueber den MCP-Server (execute_code) oder als Fusion-Skript:
    exec(open("<pfad>/build_heimlieger.py").read(), {"adsk": adsk, "app": app, "OUT": "<ordner>"})

Achsen: +X = Fahrtrichtung (Fuesse voraus), Y = Breite, Z = hoch, Boden = Z 0.
Einheit im Skript: cm (interne Einheit von Fusion).
"""
import math
import os

import adsk.core
import adsk.fusion

P3 = adsk.core.Point3D.create
VI = adsk.core.ValueInput
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

design = adsk.fusion.Design.cast(app.activeProduct)
design.designType = adsk.fusion.DesignTypes.ParametricDesignType
root = design.rootComponent

# ---------------------------------------------------------------- Parameter
PARAMS = {
    "radstand": (136, "Achsabstand"),
    "spurweite": (72, "Radmitte zu Radmitte"),
    "rad_d": (32, "Reifendurchmesser"),
    "rad_b": (6, "Reifenbreite"),
    "rahmen_l": (176, "Rahmenlaenge"),
    "rahmen_z": (38, "Unterkante Rahmen"),
    "rohr": (4, "Vierkantrohr aussen"),
    "wand": (0.25, "Rohrwandstaerke"),
    "liege_b": (62, "Breite der Liegeflaeche"),
    "polster": (8, "Polsterdicke"),
    "dach_h": (152, "Oberkante Dach"),
    "kabine_b": (86, "Aussenbreite Kabine"),
    "guertel_z": (66, "Guertellinie: Unterkante Tueren"),
    "akku_l": (60, "Akkukasten Laenge"),
    "akku_b": (40, "Akkukasten Breite"),
    "akku_h": (16, "Akkukasten Hoehe"),
}
for n, (v, c) in PARAMS.items():
    if not design.userParameters.itemByName(n):
        design.userParameters.add(n, VI.createByString("%s cm" % v), "cm", c)
V = {n: v for n, (v, _) in PARAMS.items()}


# ---------------------------------------------------------------- Helfer
def comp(name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ.component


def plane(c, base, offset):
    pi = c.constructionPlanes.createInput()
    pi.setByOffset(base, VI.createByReal(offset))
    p = c.constructionPlanes.add(pi)
    p.isLightBulbOn = False
    return p


def base_plane(c, axis):
    return {"x": c.yZConstructionPlane, "y": c.xZConstructionPlane, "z": c.xYConstructionPlane}[axis]


def pt(axis, a, u, v):
    """Weltpunkt aus Achslage a und den beiden uebrigen Koordinaten."""
    return {"x": P3(a, u, v), "y": P3(u, a, v), "z": P3(u, v, a)}[axis]


def extrude(c, sk, prof, dist, axis, name, op=NEW):
    # Vorzeichen so drehen, dass dist immer in +Achsrichtung zeigt
    d = sk.xDirection.crossProduct(sk.yDirection)
    s = {"x": d.x, "y": d.y, "z": d.z}[axis]
    val = dist if s > 0 else (-dist if not isinstance(dist, str) else "-(%s)" % dist)
    vi = VI.createByString(val) if isinstance(val, str) else VI.createByReal(val)
    ei = c.features.extrudeFeatures.createInput(prof, op)
    ei.setDistanceExtent(False, vi)
    f = c.features.extrudeFeatures.add(ei)
    if op == NEW:
        f.bodies.item(0).name = name
        return f.bodies.item(0)
    return f


def poly(c, name, axis, a, pts, dist):
    """Geschlossenes Profil senkrecht zu axis bei Lage a, ausgetragen um dist."""
    sk = c.sketches.add(plane(c, base_plane(c, axis), a))
    q = [sk.modelToSketchSpace(pt(axis, a, *p)) for p in pts]
    for p in q:
        p.z = 0
    L = sk.sketchCurves.sketchLines
    first = L.addByTwoPoints(q[0], q[1])
    prev = first
    for p in q[2:]:
        prev = L.addByTwoPoints(prev.endSketchPoint, p)
    L.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
    sk.isLightBulbOn = False
    return extrude(c, sk, sk.profiles.item(0), dist, axis, name)


def box(c, name, x, y, z):
    return poly(c, name, "z", z[0], [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z[1] - z[0])


def tube(c, name, axis, a, u, v, dist, size=None):
    """Vierkantrohr, Mitte (u, v) senkrecht zu axis, echt hohl."""
    s = (size or V["rohr"]) / 2
    w = V["wand"]
    sk = c.sketches.add(plane(c, base_plane(c, axis), a))
    for h in (s, s - w):
        q = [sk.modelToSketchSpace(pt(axis, a, u + i * h, v + j * h)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for p in q:
            p.z = 0
        L = sk.sketchCurves.sketchLines
        l0 = L.addByTwoPoints(q[0], q[1])
        l1 = L.addByTwoPoints(l0.endSketchPoint, q[2])
        l2 = L.addByTwoPoints(l1.endSketchPoint, q[3])
        L.addByTwoPoints(l2.endSketchPoint, l0.startSketchPoint)
    sk.isLightBulbOn = False
    prof = next(p for p in sk.profiles if p.profileLoops.count == 2)
    return extrude(c, sk, prof, dist, axis, name)


def cyl(c, name, axis, a, u, v, r, dist, ri=0):
    sk = c.sketches.add(plane(c, base_plane(c, axis), a))
    m = sk.modelToSketchSpace(pt(axis, a, u, v))
    m.z = 0
    sk.sketchCurves.sketchCircles.addByCenterRadius(m, r)
    if ri:
        sk.sketchCurves.sketchCircles.addByCenterRadius(m, ri)
    sk.isLightBulbOn = False
    prof = sk.profiles.item(0) if not ri else next(p for p in sk.profiles if p.profileLoops.count == 2)
    return extrude(c, sk, prof, dist, axis, name)


def fillet(c, body, r, test=None):
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if test is None or test(e):
            col.add(e)
    if not col.count:
        return
    fi = c.features.filletFeatures.createInput()
    fi.addConstantRadiusEdgeSet(col, VI.createByReal(r), True)
    try:
        c.features.filletFeatures.add(fi)
    except RuntimeError as ex:
        LOG.append("Rundung %s uebersprungen: %s" % (body.name, str(ex)[:80]))


LOG = []
RS, SW = V["radstand"] / 2, V["spurweite"] / 2
RD, RB = V["rad_d"] / 2, V["rad_b"]
RZ, RO = V["rahmen_z"], V["rohr"]
RT = RZ + RO                      # Oberkante Rahmen
XL = V["rahmen_l"] / 2

# ---------------------------------------------------------------- Rahmen
c = comp("Rahmen")
for s, n in ((1, "links"), (-1, "rechts")):
    tube(c, "Laengstraeger_" + n, "x", -XL, s * SW, RZ + RO / 2, 2 * XL)
yi = SW - RO / 2
for i, x in enumerate((-XL + RO / 2, -30, 30, XL - RO / 2)):
    tube(c, "Quertraeger_%d" % (i + 1), "y", -yi, x, RZ + RO / 2, 2 * yi)

# ---------------------------------------------------------------- Fahrmodule
for tag, sx, sy in (("VL", 1, 1), ("VR", 1, -1), ("HL", -1, 1), ("HR", -1, -1)):
    x, y = sx * RS, sy * SW
    c = comp("Rad_" + tag)
    t = cyl(c, "Reifen_" + tag, "y", y - RB / 2, x, RD, RD, RB, RD - 4.5)
    fillet(c, t, 1.6, lambda e: abs(e.length - 2 * math.pi * RD) < 0.1)
    f = cyl(c, "Felge_" + tag, "y", y - RB / 2 + 0.8, x, RD, RD - 4.5, RB - 1.6)
    # fuenf Durchbrueche, damit man die Drehung sieht
    sk = c.sketches.add(plane(c, c.xZConstructionPlane, y - RB / 2 + 0.8))
    for k in range(5):
        a = 2 * math.pi * k / 5
        m = sk.modelToSketchSpace(P3(x + 8 * math.cos(a), y - RB / 2 + 0.8, RD + 8 * math.sin(a)))
        m.z = 0
        sk.sketchCurves.sketchCircles.addByCenterRadius(m, 2.1)
    sk.isLightBulbOn = False
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        col.add(p)
    extrude(c, sk, col, RB - 1.6, "y", "", CUT)
    # Achse reicht nach innen durch die Schwinge
    yin = y - sy * RB / 2            # Reifeninnenseite
    cyl(c, "Achse_" + tag, "y", min(yin, yin - sy * 4.0), x, RD, 1.0, 4.0)

    c = comp("Lenkmodul_" + tag)
    y0, y1 = sorted((yin - sy * 1.2, yin - sy * 3.0))
    box(c, "Schwinge_" + tag, (x - 2.5, x + 2.5), (y0, y1), (RD + 1.3, 35.5))
    y0, y1 = sorted((yin - sy * 3.0, y + sy * 2.5))
    box(c, "Gabelkopf_" + tag, (x - 2.5, x + 2.5), (y0, y1), (35.5, 37))
    cyl(c, "Lenkmotor_" + tag, "z", RT, x, y, 4.2, 5)
    cyl(c, "Lenkachse_" + tag, "z", 37, x, y, 1.2, 1.0)

# ---------------------------------------------------------------- Akku / Rechner
c = comp("Energie")
al, ab, ah = V["akku_l"] / 2, V["akku_b"] / 2, V["akku_h"]
b = box(c, "Akkukasten", (-al, al), (-ab, ab), (RZ - ah, RZ - 0.2))
fillet(c, b, 1.5, lambda e: abs(e.length - (ah - 0.2)) < 0.01)
c = comp("Rechner")
box(c, "Rechnerbox", (-62, -34), (-14, 14), (RT, RT + 7))

# ---------------------------------------------------------------- Liegeflaeche
HIP, KNEE, FOOT = (-22, 51), (30, 57), (92, 49)
HEAD = (-78, 92)
pl, th = V["polster"], 1.2
lb = V["liege_b"] / 2


def slab(c, name, a, b, t0, t1, width):
    """Platte zwischen a und b (Seitenansicht), Dicke von t0 bis t1 normal zur Strecke."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dz)
    n = (-dz / l, dx / l)
    p = [(a[0] + n[0] * t0, a[1] + n[1] * t0), (b[0] + n[0] * t0, b[1] + n[1] * t0),
         (b[0] + n[0] * t1, b[1] + n[1] * t1), (a[0] + n[0] * t1, a[1] + n[1] * t1)]
    return poly(c, name, "y", -width, p, 2 * width)


def shorten(a, b, g0, g1):
    dx, dz = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dz)
    return ((a[0] + dx * g0 / l, a[1] + dz * g0 / l), (b[0] - dx * g1 / l, b[1] - dz * g1 / l))


c = comp("Liegeschale")
slab(c, "Schale_Ruecken", *shorten(HEAD, HIP, 0, 0.6), 0, th, lb)
slab(c, "Schale_Sitz", *shorten(HIP, KNEE, 0.6, 0.6), 0, th, lb)
slab(c, "Schale_Beine", *shorten(KNEE, FOOT, 0.6, 0), 0, th, lb)
for i, (x, z) in enumerate(((-24, 50.6), (28, 56.4), (82, 49.9))):
    for s in (1, -1):
        tube(c, "Stuetze_%d%s" % (i + 1, "L" if s > 0 else "R"), "z", RT, x, s * 26, z - RT, 3)
    tube(c, "Traverse_%d" % (i + 1), "y", -SW + RO / 2, x, RT - 1.5 - 0.0, 2 * SW - RO, 3) if i != 1 else None

# Lehnenstuetze: Traverse plus zwei Pfosten unter der Rueckenschale
tube(c, "Traverse_Lehne", "y", -SW + RO / 2, -65, RT - 1.5, 2 * SW - RO, 3)
for s in (1, -1):
    tube(c, "Lehnenstuetze_" + ("L" if s > 0 else "R"), "z", RT, -65, s * 20, 38.0, 3)

c = comp("Polster")
for nm, a, b_, g0, g1 in (("Ruecken", HEAD, HIP, 0, 4.2), ("Sitz", HIP, KNEE, 4.2, 0.3), ("Beine", KNEE, FOOT, 0.3, 0)):
    b = slab(c, "Polster_" + nm, *shorten(a, b_, g0, g1), th, th + pl, lb)
    fillet(c, b, 1.8)
# Kopfkissen
d = shorten(HEAD, HIP, 3, 0)
dx, dz = HIP[0] - HEAD[0], HIP[1] - HEAD[1]
l = math.hypot(dx, dz)
k0 = d[0]
k1 = (k0[0] + dx / l * 18, k0[1] + dz / l * 18)
b = slab(c, "Kopfkissen", k0, k1, th + pl, th + pl + 5, 20)
fillet(c, b, 2)

# ---------------------------------------------------------------- Armlehnen und Zubehoer
c = comp("Armlehnen")
for s, n in ((1, "links"), (-1, "rechts")):
    for i, x in enumerate((-38, 14)):
        tube(c, "Pfosten_%s_%d" % (n, i + 1), "z", RT, x, s * SW, 24, 3)
    b = box(c, "Lehne_" + n, (-46, 22), (s * SW - 3.5, s * SW + 3.5), (RT + 24, RT + 27))
    fillet(c, b, 1.0)
c = comp("Zubehoer")
at = RT + 27
cyl(c, "Notaus_Sockel", "z", at, 14, SW, 3.2, 2)
b = cyl(c, "Notaus_Pilz", "z", at + 2, 14, SW, 3.0, 2.2)
fillet(c, b, 0.6)
# Getraenkehalter: Becher an der rechten Lehne, zur Innenseite offen genug fuer 0,5 l
b = cyl(c, "Getraenkehalter", "z", at, 12, -SW, 4.4, 8, 4.0)
# Schmaler Notfalleimer innen rechts, zwischen Rueckenpolster und Kabinenwand
b = box(c, "Notfalleimer", (-73, -47.5), (-41, -32), (RT + 6, RT + 27))
sf = c.features.shellFeatures
oc = adsk.core.ObjectCollection.create()
oc.add(max(b.faces, key=lambda f: f.centroid.z))
si = sf.createInput(oc, False)
si.insideThickness = VI.createByReal(.3)
sf.add(si)
box(c, "Eimerkonsole", (-59.5, -50), (-SW - 1.5, -SW + 1.5), (RT, RT + 6))

# ---------------------------------------------------------------- Kabine
GZ, KW, DH = V["guertel_z"], V["kabine_b"] / 2, V["dach_h"]
# x, halbe Breite, Dachhoehe
SPANTEN = [(-100, KW - 9, 118), (-88, KW - 1.6, 141), (-60, KW, DH), (-20, KW, DH - 5), (25, KW, DH - 27), (66, KW - .3, 100), (90, KW - 2.2, 83), (104, KW - 13, 74)]


def loft(c, name, profile, op=NEW):
    li = c.features.loftFeatures.createInput(op)
    for p in profile:
        li.loftSections.add(p)
    li.isSolid = True
    f = c.features.loftFeatures.add(li)
    if op == NEW:
        f.bodies.item(0).name = name
        return f.bodies.item(0)
    return f


def spant_dach(c, x, w, h, z0):
    """Superellipse als Dachquerschnitt, unten geschlossen."""
    sk = c.sketches.add(plane(c, c.yZConstructionPlane, x))
    pts = adsk.core.ObjectCollection.create()
    n = 14
    for i in range(n + 1):
        t = math.pi * i / n
        y = w * math.copysign(abs(math.cos(t)) ** (2 / 2.7), math.cos(t))
        z = z0 + (h - z0) * abs(math.sin(t)) ** (2 / 2.3) if 0 < i < n else z0
        q = sk.modelToSketchSpace(P3(x, y if abs(y) > 1e-6 else 0, z))
        q.z = 0
        pts.add(q)
    sp = sk.sketchCurves.sketchFittedSplines.add(pts)
    sk.sketchCurves.sketchLines.addByTwoPoints(sp.endSketchPoint, sp.startSketchPoint)
    sk.isLightBulbOn = False
    return sk.profiles.item(0)


def spant_schuerze(c, x, w, z0, z1, ein):
    sk = c.sketches.add(plane(c, c.yZConstructionPlane, x))
    q = [sk.modelToSketchSpace(P3(x, *p)) for p in ((-w, z1), (w, z1), (w - ein, z0), (-w + ein, z0))]
    for p in q:
        p.z = 0
    L = sk.sketchCurves.sketchLines
    a = L.addByTwoPoints(q[0], q[1])
    b_ = L.addByTwoPoints(a.endSketchPoint, q[2])
    d_ = L.addByTwoPoints(b_.endSketchPoint, q[3])
    L.addByTwoPoints(d_.endSketchPoint, a.startSketchPoint)
    sk.isLightBulbOn = False
    return sk.profiles.item(0)


def combine(c, target, tools, op):
    oc = adsk.core.ObjectCollection.create()
    for t in tools:
        oc.add(t)
    ci = c.features.combineFeatures.createInput(target, oc)
    ci.operation = op
    ci.isKeepToolBodies = False
    c.features.combineFeatures.add(ci)


INTER = adsk.fusion.FeatureOperations.IntersectFeatureOperation
WS = 0.6                                    # Wandstaerke Kabine


def haut(c, name):
    """Hohle Dachhaut als neuer Koerper in Komponente c."""
    b = loft(c, name, [spant_dach(c, x, w, h, GZ + .4) for x, w, h in SPANTEN])
    i = [(x + (WS if k == 0 else -WS if k == len(SPANTEN) - 1 else 0), w - WS, h - WS) for k, (x, w, h) in enumerate(SPANTEN)]
    t = loft(c, "innen", [spant_dach(c, x, w, h, GZ - .2) for x, w, h in i])
    combine(c, b, [t], CUT)
    return b


def quader(c, x, y, z, r=0, achse=None):
    b = box(c, "werkzeug", x, y, z)
    if r:
        fillet(c, b, r, lambda e: abs(e.boundingBox.maxPoint.y - e.boundingBox.minPoint.y) > 5 and
               abs(e.boundingBox.maxPoint.x - e.boundingBox.minPoint.x) < .1 and abs(e.boundingBox.maxPoint.z - e.boundingBox.minPoint.z) < .1)
    return b


TX0, TX1, TY = -64, 38, 9                    # Tueroeffnung und halbe Holmbreite
c = comp("Dach")
b = haut(c, "Heck")
combine(c, b, [quader(c, (-130, TX0 - .2), (-60, 60), (50, 180))], INTER)
b = haut(c, "Dachholm")
combine(c, b, [quader(c, (TX0, TX1), (-TY + .2, TY - .2), (90, 180))], INTER)
# Bug: Haube unten, Scheibe oben
b = haut(c, "Bugscheibe")
combine(c, b, [quader(c, (TX1 + .2, 88), (-60, 60), (GZ + 6, 180))], INTER)
b = haut(c, "Bughaube")
combine(c, b, [quader(c, (TX1 + .2, 130), (-60, 60), (50, 180))], INTER)
combine(c, b, [quader(c, (TX1 - 1, 88.2), (-60, 60), (GZ + 5.8, 180))], CUT)
cyl(c, "Lidar_Sockel", "z", DH - 2.5, -50, 0, 6, 4)
b = cyl(c, "Lidar", "z", DH + 1.5, -50, 0, 5.2, 7)
fillet(c, b, .8)

for s, n in ((1, "links"), (-1, "rechts")):
    c = comp("Tuer_" + n)
    ya, yb = sorted((s * TY, s * 70))
    b = haut(c, "Tuerrahmen_" + n)
    combine(c, b, [quader(c, (TX0, TX1), (ya, yb), (GZ - 5, 180))], INTER)
    fy = sorted((s * (TY + 5), s * 70))
    combine(c, b, [quader(c, (TX0 + 7, TX1 - 7), fy, (GZ + 9, 180), 7)], CUT)
    b = haut(c, "Tuerglas_" + n)
    combine(c, b, [quader(c, (TX0 + 7.15, TX1 - 7.15), (fy[0] + (.15 if s > 0 else 0), fy[1] - (.15 if s < 0 else 0)), (GZ + 9.15, 180), 6.85)], INTER)

c = comp("Schuerze")
SZ0 = RZ - 3


def schuerze(name, z0, z1):
    e = lambda z: 1.0 * (GZ - z) / (GZ - SZ0)
    b = loft(c, name, [spant_schuerze_z(x, w, z0, z1, e) for x, w, _ in SPANTEN])
    t = loft(c, "innen", [spant_schuerze_z(x + (WS if k == 0 else -WS if k == len(SPANTEN) - 1 else 0), w - WS, z0 - .5, z1 + .5, e) for k, (x, w, _) in enumerate(SPANTEN)])
    combine(c, b, [t], CUT)
    return b


def spant_schuerze_z(x, w, z0, z1, e):
    sk_w1, sk_w0 = w - e(z1), w - e(z0)
    return spant_schuerze(c, x, sk_w1, z0, z1, sk_w1 - sk_w0)


schuerze("Schuerze", SZ0, GZ - 1.4)
schuerze("Lichtband", GZ - 1.2, GZ + .2)
c = comp("Front")
for s, n in ((1, "links"), (-1, "rechts")):
    cyl(c, "Scheinwerferring_" + n, "x", 103.8, s * 14, 53, 7.0, 1.6, 5.6)
    cyl(c, "Scheinwerfer_" + n, "x", 103.9, s * 14, 53, 5.4, 1.0)
box(c, "Radar", (103.9, 104.6), (-5, 5), (40, 44))
box(c, "Ruecklicht", (-100.8, -100.1), (-26, 26), (54, 57))
for s, n in ((1, "links"), (-1, "rechts")):
    cyl(c, "Kamera_" + n, "x", 103.9, s * 3.5, 60.5, 1.4, 1.2)

# ---------------------------------------------------------------- Farben je Koerper (nur Ansicht)
app.activeViewport.fit()
RESULT = {"koerper": sum(o.component.bRepBodies.count for o in root.allOccurrences),
          "komponenten": root.occurrences.count, "log": LOG}
