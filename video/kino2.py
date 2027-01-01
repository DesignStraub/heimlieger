"""Short 2: Nachtfahrt mit Heimlieger v2.  Blender -b --factory-startup -P kino2.py -- <A..H> still 0.5 [..] | anim [von bis]
Alles selbst gebaut: Strasse, Regen, Laeden. Auto kommt aus cad/v2/stl (vorher: modell.py export)."""
import bpy, json, math, os, random, sys
from mathutils import Matrix, Vector

V = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(V)
argv = sys.argv[sys.argv.index("--") + 1:]
S, MODE = argv[0], argv[1]
FPS = 24
BILDER = dict(A=48, B=24, C=24, D=60, E=48, F=48, G=60, H=60)     # 15,5 s, Schnitte auf dem Takt (12 Bilder je Schlag)
N = BILDER[S]
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, N
COL = sc.collection
MATS = {}


# ---------------------------------------------------------------- Material
def neu(n):
    m = bpy.data.materials.new(n)
    MATS[n] = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, b = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], o.inputs[0])
    return m, nt, b


def stoff(n, rgb, rough=.5, metal=0, coat=0, emit=0):
    m, nt, b = neu(n)
    for k, v in {"Base Color": (*rgb, 1), "Roughness": rough, "Metallic": metal, "Coat Weight": coat, "Coat Roughness": .04}.items():
        b.inputs[k].default_value = v
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def rausch(nt, scale, detail=5, art="ShaderNodeTexNoise", koord="Object"):
    tc, n = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new(art)
    n.inputs["Scale"].default_value = scale
    if "Detail" in n.inputs:
        n.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[koord], n.inputs["Vector"])
    return n


def rampe(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for q, (p, c) in zip(e, stops):
        q.position, q.color = p, (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]


def bump(nt, b, src, st, dist, vor=None, ziel=("Normal",)):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = st, dist
    nt.links.new(src, n.inputs["Height"])
    if vor:
        nt.links.new(vor.outputs[0], n.inputs["Normal"])
    for z in ziel:
        nt.links.new(n.outputs[0], b.inputs[z])
    return n


def tropfen(nt, b, ziel=("Normal", "Coat Normal")):
    """Regentropfen auf Lack und Glas: zwei Groessen runder Kuppen."""
    vor = None
    for sk, g in ((95, .26), (210, .30)):
        v = rausch(nt, sk, 0, "ShaderNodeTexVoronoi")
        v.inputs["Randomness"].default_value = 1
        vor = bump(nt, b, rampe(nt, v.outputs["Distance"], [(0, 1.0), (g * .6, .75), (g, 0.0)]), .55, .0035 if sk < 100 else .0015, vor, ziel)


def asphalt():
    m, nt, b = neu("asphalt")
    p = rausch(nt, .42, 4)
    pf = rampe(nt, p.outputs[0], [(.47, 0.0), (.56, 1.0)])           # 1 = Pfuetze
    k = rausch(nt, 170, 3)
    nt.links.new(rampe(nt, k.outputs[0], [(.3, (.008, .008, .009)), (.75, (.035, .035, .037))]), b.inputs["Base Color"])
    nt.links.new(rampe(nt, p.outputs[0], [(.42, .34), (.55, .03)]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = .7
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1
    nt.links.new(pf, inv.inputs[1])
    nt.links.new(k.outputs[0], mul.inputs[0])
    nt.links.new(inv.outputs[0], mul.inputs[1])
    a = bump(nt, b, mul.outputs[0], .8, .012)
    w = rausch(nt, 16, 2, "ShaderNodeTexVoronoi")                    # Ringe der Regentropfen
    ring = nt.nodes.new("ShaderNodeMath")
    ring.operation = "SINE"
    sk = nt.nodes.new("ShaderNodeMath")
    sk.operation = "MULTIPLY"
    sk.inputs[1].default_value = 42
    nt.links.new(w.outputs["Distance"], sk.inputs[0])
    nt.links.new(sk.outputs[0], ring.inputs[0])
    bump(nt, b, ring.outputs[0], .05, .002, a)
    return m


def glas(n, rgb, tr=True):
    m = bpy.data.materials.new(n)
    MATS[n] = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mi = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    t, g, f = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeFresnel")
    t.inputs[0].default_value = (*rgb, 1)
    g.inputs["Roughness"].default_value = .02
    f.inputs[0].default_value = 1.4
    if tr:
        for z in (g, f):
            tropfen(nt, z, ("Normal",))
    nt.links.new(f.outputs[0], mi.inputs[0])
    nt.links.new(t.outputs[0], mi.inputs[1])
    nt.links.new(g.outputs[0], mi.inputs[2])
    nt.links.new(mi.outputs[0], o.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


# ---------------------------------------------------------------- Helfer
def haenge(o, m=None, p=None):
    if o.name not in COL.objects:
        COL.objects.link(o)
    if m:
        o.data.materials.clear()
        o.data.materials.append(m)
    if p:
        o.parent = p
    return o


def leer(n, loc=(0, 0, 0), p=None):
    o = bpy.data.objects.new(n, None)
    o.location = loc
    COL.objects.link(o)
    o.parent = p
    return o


def netz(n, v, f, mats, idx=None, p=None):
    me = bpy.data.meshes.new(n)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(n, me)
    COL.objects.link(o)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    o.parent = p
    return o


class Bau:
    """Sammelt Quader und Flaechen zu einem Netz."""
    def __init__(s):
        s.v, s.f, s.i, s.m = [], [], [], []

    def mi(s, m):
        if m not in s.m:
            s.m.append(m)
        return s.m.index(m)

    def q(s, a, b, m):
        k = len(s.v)
        (x0, y0, z0), (x1, y1, z1) = a, b
        s.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        s.f += [tuple(k + j for j in t) for t in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        s.i += [s.mi(m)] * 6

    def fertig(s, n, p=None):
        return netz(n, s.v, s.f, s.m, s.i, p)


def licht(art, loc, e, rgb=(1, 1, 1), g=.3, auf=None, p=None, gy=None, spot=None):
    l = bpy.data.lights.new("L", art)
    l.energy, l.color = e, rgb
    if art == "AREA":
        l.size = g
        if gy:
            l.shape, l.size_y = "RECTANGLE", gy
    else:
        l.shadow_soft_size = g
    if spot:
        l.spot_size, l.spot_blend = math.radians(spot), .7
    o = bpy.data.objects.new("L", l)
    o.location = loc
    if auf:
        o.rotation_euler = (Vector(auf) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    COL.objects.link(o)
    o.parent = p
    return o


def schrift(t, g, loc, m, rot, font="Arial Bold.ttf"):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.extrude, c.align_x = t, g, .015, "CENTER"
    c.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/" + font)
    o = bpy.data.objects.new("t", c)
    o.location, o.rotation_euler = loc, rot
    return haenge(o, m)


# ---------------------------------------------------------------- Strasse
RW = 3.6        # halbe Fahrbahn
def strasse(x0=-45, x1=60):
    asphalt()
    netz("fahrbahn", [(x0, -RW, 0), (x1, -RW, 0), (x1, RW, 0), (x0, RW, 0)], [(0, 1, 2, 3)], MATS["asphalt"])
    b = Bau()
    stein, platte = stoff("bord", (.09, .09, .088), .3), stoff("platte", (.05, .05, .052), .22)
    weiss = stoff("strich", (.42, .42, .40), .3)
    for s in (1, -1):
        x = x0
        while x < x1:
            b.q((x + .006, min(s * RW, s * (RW + .15)), 0), (x + .994, max(s * RW, s * (RW + .15)), .12), stein)
            x += 1
        x = x0
        while x < x1:
            for k in range(6):
                a, c = s * (RW + .155 + k * .5), s * (RW + .15 + (k + 1) * .5 - .005)
                b.q((x + .004, min(a, c), 0), (x + .496, max(a, c), .118 + random.uniform(-.002, .002)), platte)
            x += .5
    x = x0
    while x < x1:
        b.q((x, -.06, 0), (x + 1.5, .06, .004), weiss)
        x += 4
    b.fertig("gehweg")
    # Haeuser
    putz = [stoff(f"p{i}", c, .85) for i, c in enumerate(((.10, .085, .07), (.07, .075, .085), (.11, .06, .045), (.055, .055, .06)))]
    rahmen, dunkel = stoff("rahmen", (.02, .02, .022), .4), stoff("fdunkel", (.006, .008, .012), .05)
    warm = [stoff(f"fw{i}", c, .3, emit=e) for i, (c, e) in enumerate((((1, .55, .22), 2.2), ((1, .72, .42), 1.4), ((.55, .75, 1), 1.0)))]
    NEON = [("KIOSK", (1, .08, .25)), ("DÖNER", (1, .30, .04)), ("SPÄTI", (.05, .75, 1)), ("24 H", (.25, 1, .45)), ("BAR", (.75, .15, 1)), ("PIZZA", (1, .12, .05))]
    for s in (1, -1):
        b, x, k = Bau(), x0, 0
        yf = RW + 3.2
        while x < x1:
            w, h = random.choice((7.5, 9, 10.5)), random.choice((11, 13, 15))
            p = putz[(k + (s > 0)) % 4]
            Y = lambda a, c: (min(s * a, s * c), max(s * a, s * c))
            y = Y(yf, yf + 6)
            b.q((x, y[0], 0), (x + w, y[1], h), p)
            y = Y(yf - .12, yf)
            b.q((x, y[0], 3.35), (x + w, y[1], 3.55), rahmen)
            n = int(w / 1.5)
            for z in range(int((h - 4) / 2.6)):
                for j in range(n):
                    cx, cz = x + (j + .5) * w / n, 4.3 + z * 2.6
                    y = Y(yf - .05, yf)
                    b.q((cx - .5, y[0], cz), (cx + .5, y[1], cz + 1.55), rahmen)
                    y = Y(yf - .065, yf - .05)
                    m = random.choice(warm) if random.random() < .24 else dunkel
                    b.q((cx - .44, y[0], cz + .06), (cx - .03, y[1], cz + 1.49), m)
                    b.q((cx + .03, y[0], cz + .06), (cx + .44, y[1], cz + 1.49), m)
            # Laden mit beleuchtetem Inneren
            t, c = NEON[(k * 2 + (s > 0)) % 6]
            offen = k % 3 != 2
            y = Y(yf - .04, yf)
            lm = stoff(f"laden{s}{k}", tuple(.55 + .45 * q for q in c), .4, emit=1.3 if offen else .0) if offen else dunkel
            for j in range(3):
                q0, q1 = x + .5 + j * (w - 1) / 3 + .06, x + .5 + (j + 1) * (w - 1) / 3 - .06
                b.q((q0, y[0], .5), (q1, y[1], 2.9), lm)
                for r in range(4):                       # Regale als Schattenriss
                    for u in range(7):
                        if offen and random.random() < .6:
                            a = q0 + (u + .15) * (q1 - q0) / 7
                            yy = Y(yf - .05, yf - .04)
                            b.q((a, yy[0], .6 + r * .5), (a + (q1 - q0) / 11, yy[1], .6 + r * .5 + random.uniform(.15, .4)), rahmen)
            if offen:
                nm = stoff(f"neon{s}{k}", c, .3, emit=22)
                schrift(t, .62, (x + w / 2, s * (yf - .2), 3.68), nm, (math.pi / 2, 0, 0 if s > 0 else math.pi))
                licht("AREA", (x + w / 2, s * (yf - .35), 2.0), 75, tuple(.35 + .65 * q for q in c), w * .7, (x + w / 2, 0, .2), gy=2)
                licht("AREA", (x + w / 2, s * (yf - .5), 3.9), 40, c, 2, (x + w / 2, 0, 0), gy=.5)
            x += w + .01
            k += 1
        b.fertig("haeuser")
    # Laternen
    mast, kopf = stoff("mast", (.02, .022, .024), .35, .6), stoff("lkopf", (1, .78, .5), .3, emit=40)
    b = Bau()
    for i, x in enumerate(range(int(x0) + 3, int(x1), 9)):
        s = 1 if i % 2 else -1
        ym = s * (RW + .6)
        b.q((x - .05, ym - .05, .1), (x + .05, ym + .05, 5.2), mast)
        y = (min(ym, ym - s * 1.3), max(ym, ym - s * 1.3))
        b.q((x - .03, y[0], 5.14), (x + .03, y[1], 5.2), mast)
        b.q((x - .09, ym - s * 1.3 - .25, 5.1), (x + .09, ym - s * 1.3 + .25, 5.16), kopf)
        licht("SPOT", (x, ym - s * 1.3, 5.05), 950, (1, .74, .46), .12, (x, ym - s * 1.3, 0), spot=135)
        # Poller
        for u in (2.2, 4.4, 6.6):
            b.q((x + u - .04, ym - .29, .1), (x + u + .04, ym - .21, .95), mast)
    b.fertig("laternen")


def haltestelle(x, s=-1):
    """Wartehaus mit Leuchtplakat und H-Schild."""
    b = Bau()
    m, g = MATS["mast"], glas("hglas", (.75, .8, .82), False)
    y0, y1 = s * (RW + .9), s * (RW + 2.3)
    lo, hi = min(y0, y1), max(y0, y1)
    b.q((x, lo, 2.35), (x + 3.4, hi, 2.43), m)
    for a in (x, x + 3.34):
        b.q((a, y1 - .03, .1), (a + .06, y1 + .03, 2.35), m)
        b.q((a, y0 - .03, .1), (a + .06, y0 + .03, 2.35), m)
    b.q((x + .5, y1 - .35 if s > 0 else y1 + .05, .5), (x + 2.4, y1 - .05 if s > 0 else y1 + .35, .55), stoff("bank", (.12, .05, .02), .35))
    b.q((x + .1, y1 - .01, .3), (x + 3.3, y1 + .01, 2.2), g)
    b.q((x - .02, lo + .1, .4), (x + .1, hi - .1, 2.2), stoff("plakat", (.45, .8, 1), .3, emit=3.2))
    b.q((x + .2, lo + .2, 2.30), (x + 3.2, hi - .2, 2.345), stoff("hlicht", (.9, .95, 1), .3, emit=6))
    b.q((x - 1.2, s * (RW + .55) - .03, .1), (x - 1.14, s * (RW + .55) + .03, 2.5), m)
    b.fertig("halte")
    licht("AREA", (x + 1.7, (y0 + y1) / 2, 2.28), 90, (.85, .93, 1), 3, (x + 1.7, (y0 + y1) / 2, 0), gy=.8)
    for r, mm, d in ((.27, stoff("hgruen", (.01, .30, .08), .4, emit=.9), 0), (.235, stoff("hgelb", (1, .72, .02), .4, emit=1.3), .008)):
        for sg in (1, -1):
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=.02, vertices=48, location=(x - 1.17 + sg * d, s * (RW + .55), 2.7), rotation=(0, math.pi / 2, 0))
            haenge(bpy.context.object, mm)
    for sg in (1, -1):
        schrift("H", .36, (x - 1.17 + sg * .03, s * (RW + .55), 2.57), MATS["hgruen"], (math.pi / 2, 0, sg * math.pi / 2), "Arial Bold.ttf")


def regen(x0, x1, y0, y1, n, folge=None):
    """Zwei Netze aus duennen Streifen, die endlos durchfallen."""
    m, nt, b = neu("regen")
    b.inputs["Base Color"].default_value = (.7, .8, .9, 1)
    b.inputs["Alpha"].default_value = .22
    b.inputs["Roughness"].default_value = .1
    b.inputs["Emission Color"].default_value = (.6, .75, 1, 1)
    b.inputs["Emission Strength"].default_value = .10
    m.surface_render_method = "BLENDED"
    H, v, f = 5.0, [], []
    for _ in range(n):
        x, y, z = random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(0, H)
        a, l, d = random.uniform(0, math.pi), random.uniform(.05, .13), .0011
        c, s_ = math.cos(a) * d, math.sin(a) * d
        k = len(v)
        v += [(x - c, y - s_, z), (x + c, y + s_, z), (x + c + .012, y + s_, z + l), (x - c + .012, y - s_, z + l)]
        f.append((k, k + 1, k + 2, k + 3))
    for j in range(2):
        o = netz(f"regen{j}", v, f, m)
        o.visible_shadow = False
        for fr in range(0, N + 2):
            z = (j * H - fr * .31) % (2 * H) - H
            o.location = (folge(fr) if folge else 0, 0, z)
            o.keyframe_insert("location", frame=fr)


# ---------------------------------------------------------------- Auto
def auto(tr=True, schale=True):
    T = json.load(open(W + "/cad/v2/teile.json"))
    D = json.load(open(W + "/cad/v2/daten.json"))
    M = {}
    m, nt, b = neu("lack")
    b.inputs["Base Color"].default_value = (.004, .115, .125, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = .55, .30
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 1, .03
    if tr:
        tropfen(nt, b, ("Coat Normal",))
    M["Lack"] = m
    m, nt, b = neu("ddunkel")
    b.inputs["Base Color"].default_value = (.008, .009, .010, 1)
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = .28, .7
    if tr:
        tropfen(nt, b, ("Coat Normal",))
    M["Dibond_dunkel"] = m
    M["Scheibe"] = glas("scheibe", (.62, .70, .72), tr)
    m, nt, b = neu("gummi")
    b.inputs["Base Color"].default_value = (.012, .012, .013, 1)
    nt.links.new(rampe(nt, rausch(nt, 12, 6).outputs[0], [(.35, .5), (.65, .8)]), b.inputs["Roughness"])
    bump(nt, b, rausch(nt, 120, 4).outputs[0], .3, .002)
    M["Gummi"] = m
    m, nt, b = neu("polster")
    nt.links.new(rampe(nt, rausch(nt, 6).outputs[0], [(.3, (.20, .055, .014)), (.7, (.30, .09, .024))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .45
    bump(nt, b, rausch(nt, 320, 0, "ShaderNodeTexVoronoi").outputs[0], .25, .001)
    M["Polster"] = m
    M.update(Alu=stoff("alu", (.50, .52, .55), .28, 1), Alu_dunkel=stoff("alud", (.018, .019, .021), .35, .6), Stahl=stoff("stahl", (.03, .032, .035), .35, .7),
             Guss=stoff("guss", (.22, .23, .25), .45, .9), Schwarz=stoff("schwarz", (.010, .010, .011), .42), Feder=stoff("feder", (.55, .02, .012), .3, .2, .5),
             Felge=stoff("felge", (.42, .44, .47), .22, 1, .4), Rot=stoff("rot", (.5, .008, .008), .35, 0, .5), Platine=stoff("platine", (.01, .12, .04), .4),
             Blau=stoff("blau", (.012, .06, .26), .35, 0, .5), Holz=stoff("holz", (.25, .13, .055), .5), Weiss=stoff("weiss", (.6, .58, .54), .85),
             Gurt=stoff("gurt", (.25, .015, .012), .7), Gelb=stoff("gelb", (.65, .36, .01), .4), Sensor=stoff("sensor", (.008, .008, .010), .12, 0, .6),
             Licht_weiss=stoff("lw", (.88, .94, 1), .3, emit=26), Licht_rot=stoff("lr", (1, .012, .008), .3, emit=11), Licht_orange=stoff("lo", (1, .28, .01), .3, emit=1.0))
    wz = leer("AUTO")
    O = {}
    for t in T:
        bpy.ops.wm.stl_import(filepath=f"{W}/cad/v2/stl/{t['name']}.stl", global_scale=.001)
        o = bpy.context.object
        haenge(o, M[t["material"]])
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix()
        with bpy.context.temp_override(object=o, selected_editable_objects=[o], active_object=o, selected_objects=[o]):
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.remove_doubles(threshold=.00002)
            bpy.ops.mesh.tris_convert_to_quads()
            bpy.ops.object.mode_set(mode="OBJECT")
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
        if t["gruppe"] in ("Karosserie", "Tuer") and t["material"] != "Scheibe":
            q = o.modifiers.new("fase", "BEVEL")
            q.width, q.segments, q.limit_method, q.angle_limit = .0022, 2, "ANGLE", math.radians(40)
            o.modifiers.move(len(o.modifiers) - 1, 0)
        o.parent = wz
        O[t["name"]] = (o, t)
    # Raeder um ihre Achse
    for o, t in O.values():
        if t["gruppe"] == "Raeder":
            x = 1.7 if "_V" in t["name"] else 0
            o.data.transform(Matrix.Translation((-x, 0, -.208)))
            o.location = (x, 0, .208)
    # Scheinwerferkegel
    for s in (1, -1):
        licht("SPOT", (2.11, s * .24, .46), 170, (.86, .93, 1), .04, (7, s * .5, .02), wz, spot=62)
    licht("AREA", (-.40, 0, .56), 5, (1, .03, .02), .7, (-3, 0, .2), wz, gy=.05)
    return dict(wz=wz, O=O, D=D, M=M)


def taste(o, pfad, v, f):
    setattr(o, pfad, v)
    o.keyframe_insert(pfad, frame=f)


def fahre(A, x, y=-1.7):
    """x(f) in m: Auto und Raddrehung, dazu leichtes Nicken."""
    for f in range(0, N + 2):
        taste(A["wz"], "location", (x(f), y, .0025 * math.sin(f * .9) * min(1, abs(x(f) - x(f - 1)) * 12)), f)
        for o, t in A["O"].values():
            if t["gruppe"] == "Raeder":
                taste(o, "rotation_euler", (0, x(f) / .208, 0), f)


def tueren(A, grad):
    """grad(f): Oeffnungswinkel. Gasfeder laeuft als Stab mit."""
    U0, O0 = (Vector(a) / 1000 for a in A["D"]["gasfeder"])
    for o, t in A["O"].values():
        n = t["name"]
        if t["gruppe"] != "Tuer" or n.startswith(("Scharnier", "Gasfederkonsole")):
            continue
        s = 1 if n.endswith("_L") else -1
        p = Matrix.Translation((0, s * .09, 1.155))
        if n.startswith("Gasfeder_"):
            u, ob = Vector((U0.x, s * U0.y, U0.z)), Vector((O0.x, s * O0.y, O0.z))
            d0 = ob - u
            o.data.transform((Matrix.Translation(u) @ d0.to_track_quat("Z", "Y").to_matrix().to_4x4()).inverted())
        o.rotation_mode = "QUATERNION"
        for f in range(0, N + 2):
            R = p @ Matrix.Rotation(math.radians(s * grad(f)), 4, "X") @ p.inverted()
            if n.startswith("Gasfeder_"):
                d = R @ ob - u
                o.location, o.rotation_quaternion, o.scale = u, d.to_track_quat("Z", "Y"), (1, 1, d.length / d0.length)
            else:
                o.location, o.rotation_quaternion, _ = R.decompose()
            for k in ("location", "rotation_quaternion", "scale"):
                o.keyframe_insert(k, frame=f)


def person(A, augen=0.0, anzug=os.environ.get('ANZUG', 'male_casualsuit04')):
    sys.path.insert(0, V)
    import kalle_real as kr
    W40 = math.radians(40)

    kr.ANZUG = anzug

    class Gast(kr.Kalle):
        TU = Vector((-math.cos(W40), 0, math.sin(W40)))
        TN = Vector((math.sin(W40), 0, math.cos(W40)))

        def liegen(self, schlaf=False):
            for s, y in (("L", 1), ("R", -1)):
                self.glied((f"upperleg01.{s}", f"upperleg02.{s}"), (.965, .05 * y, .25))
                self.glied((f"lowerleg01.{s}", f"lowerleg02.{s}"), (.935, .0, -.345))
                self.aim(f"foot.{s}", (.45, .12 * y, .88))
                for f in range(2, 6):
                    for k, a in ((1, 14), (2, 20), (3, 14)):
                        self.bend(f"finger{f}-{k}.{s}", a)
                self.glied((f"upperarm01.{s}", f"upperarm02.{s}"), (.55, .22 * y, -.62))
                self.glied((f"lowerarm01.{s}", f"lowerarm02.{s}"), (.99, .02 * y, .03))
                self.aim(f"wrist.{s}", (.98, 0, -.10))
            for n in ("neck01", "neck02", "neck03", "head"):
                self.aim(n, (-.38, 0, .92))
            self.twist("head", -16)
    K = Gast()
    hp = (K.w("upperleg01.L") + K.w("upperleg01.R")) / 2
    K.rig.location += Vector((.575, 0, .515)) - hp
    kr.upd()
    for o in K.objs:
        if o.parent is None:
            o.parent = A["wz"]
    for n in ("eye-left-closure", "eye-right-closure"):
        K.key(n, augen, 1)
    K.key("mouth-corner-puller", .5, 1)
    return K


# ---------------------------------------------------------------- Kamera
CAM = bpy.data.cameras.new("K")
cam = haenge(bpy.data.objects.new("K", CAM))
sc.camera = cam
CAM.dof.use_dof, CAM.clip_start = True, .02
CAM.sensor_fit, CAM.sensor_height = "VERTICAL", 36
CAM.dof.aperture_blades = 0


def kamera(pos, ziel, brenn, blende, fokus=None, wackel=.004):
    """pos, ziel, fokus: f -> Vektor; brenn: f -> mm. Handkamera mit leiser Drehung."""
    for f in range(0, N + 2):
        w = Vector((math.sin(f * .13) + .5 * math.sin(f * .31), math.cos(f * .11) + .4 * math.sin(f * .27), math.sin(f * .17 + 1))) * wackel
        p, z = Vector(pos(f)) + w, Vector(ziel(f)) + w.zxy * .7
        cam.location = p
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = (z - p).to_track_quat("-Z", "Y")
        CAM.lens = brenn(f)
        fo = Vector(fokus(f)) if fokus else z
        CAM.dof.focus_distance = max(.05, (fo - p).dot((z - p).normalized()))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        CAM.keyframe_insert("lens", frame=f)
        CAM.dof.keyframe_insert("focus_distance", frame=f)
    CAM.dof.aperture_fstop = blende


def weich(q):
    q = max(0, min(1, q))
    return q * q * (3 - 2 * q)


def misch(a, b):
    a, b = Vector(a), Vector(b)
    return lambda f: a.lerp(b, .6 * weich((f - 1) / (N - 1)) + .4 * (f - 1) / (N - 1))


w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[1].default_value = .8
_t, _g = w.node_tree.nodes.new("ShaderNodeTexCoord"), w.node_tree.nodes.new("ShaderNodeSeparateXYZ")      # Stadtglimmen am Horizont
w.node_tree.links.new(_t.outputs["Generated"], _g.inputs[0])
w.node_tree.links.new(rampe(w.node_tree, _g.outputs[2], [(0, (.050, .030, .028)), (.10, (.016, .014, .022)), (.5, (.003, .005, .012))]), bg.inputs[0])
strasse()
STADTLICHT = {o.name for o in bpy.data.objects if o.type == "LIGHT"}
Y0 = -1.7
rel = lambda x, v: (lambda f: (x(f) + v[0], Y0 + v[1], v[2]))
BEL = 0.9

if S == "A":       # Strasse, Haltestelle, das Auto rollt an
    haltestelle(-8.2)
    A = auto()
    x = lambda f: -13 + 10.2 * (1 - (1 - min(1, f / (N * 1.25))) ** 1.7)
    fahre(A, x)
    regen(-12, 4, -4, 4, 9000)
    kamera(misch((2.9, -.55, .30), (2.5, -.75, .34)), lambda f: (x(f) + 1.5, Y0 + .1, .62 + .012 * (N - f) * .5), lambda f: 42, 1.8, lambda f: (x(f) + 2, Y0, .5))
    licht("AREA", (-9, 1.5, 4.5), 500, (.35, .6, 1), 3, (-3, Y0, .3))
if S == "B":       # Rad rollt durch die Pfuetze und haelt
    A = auto()
    x = lambda f: -.55 + .55 * weich(f / (N * .95))
    fahre(A, x)
    regen(.5, 4, -4, .5, 5000)
    kamera(misch((2.75, Y0 - 1.25, .13), (2.55, Y0 - 1.15, .15)), misch((1.66, Y0 - .38, .24), (1.72, Y0 - .38, .24)), lambda f: 48, 1.6, lambda f: (x(f) + 1.72, Y0 - .44, .2), .002)
    licht("AREA", (.2, Y0 - 2.2, 1.2), 28, (1, .45, .22), .8, (1.6, Y0 - .4, .2))
if S == "C":       # Front und Lidar
    A = auto()
    fahre(A, lambda f: 0)
    regen(1.5, 4, -4, .5, 5000)
    kamera(misch((3.05, Y0 - .75, .42), (3.0, Y0 - .35, .46)), misch((2.05, Y0 - .18, .44), (2.05, Y0 - .06, .46)), lambda f: 62, 2.0, lambda f: (2.10, Y0 - .15, .42), .002)
    lr = A["M"]["Licht_weiss"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 1.5), (5, 1.5), (6, 40), (8, 6), (10, 34), (24, 26)):
        lr.default_value = v
        lr.keyframe_insert("default_value", frame=f)
    licht("AREA", (3.2, Y0 - 2.0, 1.6), 45, (1, .25, .5), .8, (2, Y0, .4))
if S == "D":       # Fluegeltueren im Gegenlicht
    A = auto()
    fahre(A, lambda f: 0)
    tueren(A, lambda f: 85 * weich((f - 5) / 36))
    regen(-3, 5, -5, 1.5, 11000)
    kamera(misch((5.3, Y0 - 1.75, .30), (4.6, Y0 - 1.3, .36)), misch((.9, Y0 + .12, .68), (.9, Y0 + .12, .78)), lambda f: 35, 2.0, lambda f: (1.3, Y0 - .3, .6))
    licht("AREA", (-3.6, Y0 + .6, 2.6), 900, (.30, .62, 1), 1.6, (.8, Y0, .7))
    licht("AREA", (-2.2, Y0 - 2.4, 1.0), 30, (1, .45, .25), .8, (.8, Y0, .6))
    licht("AREA", (5.5, Y0 - 3.2, 2.4), 120, (.85, .93, 1), 2.2, (1.6, Y0, .5))
    licht("AREA", (.2, 0, 1.10), 9, (1, .58, .26), .25, (.5, 0, .5), A["wz"], gy=.06)
if S == "E":       # Innen: liegen und schauen
    A = auto(tr=True)
    K = person(A, .12)
    for o in K.objs:
        if any(q in o.name.lower() for q in ("short", "high-poly", "eyebrow", "teeth", "hair")):
            o.hide_render = True
    x = lambda f: -16 + f * 4.17 / FPS
    fahre(A, x)
    regen(1.5, 9, -3, 3, 7000, x)
    for n in A["M"]["Scheibe"].node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value = .10
        if n.type == "FRESNEL":
            n.inputs[0].default_value = 1.18
        if n.type == "BSDF_TRANSPARENT":
            n.inputs[0].default_value = (.9, .95, .96, 1)
    CAM.clip_start = .10
    kamera(rel(x, (.27, .0, 1.03)), lambda f: (x(f) + 2.2, Y0 + .12 * math.sin(f * .06), .80), lambda f: 20, 3.2, rel(x, (2.6, 0, .7)), .005)
    licht("AREA", (.55, .0, 1.08), .12, (1, .55, .25), .3, (.1, 0, .8), A["wz"], gy=.05)
    for i in range(5):    # vorbeiziehende Lichter
        c = ((1, .55, .25), (.2, .65, 1), (1, .15, .4))[i % 3]
        q = licht("AREA", (0, 0, 0), 8, c, .35, (0, 0, -1), A["wz"])
        for f in range(0, N + 2):
            px = 3.2 - ((f / FPS * 4.17 + i * 1.7) % 8.5)
            sg = 1 if i % 2 else -1
            p = Vector((px, sg * .95, 1.35))
            q.location, q.rotation_euler = p, (Vector((.1, 0, .9)) - p).to_track_quat("-Z", "Y").to_euler()
            q.keyframe_insert("location", frame=f)
            q.keyframe_insert("rotation_euler", frame=f)
    BEL = 1.9
if S == "F":       # Mitfahrt seitlich, tief
    A = auto()
    K = person(A, .3)
    x = lambda f: -20 + f * 4.6 / FPS
    fahre(A, x)
    regen(-3, 6, -4, 2, 9000, x)
    kamera(lambda f: (x(f) + 1.25 - .5 * f / N, -6.3, .62), lambda f: (x(f) + .86, Y0, .66), lambda f: 25, 2.4, rel(x, (.9, -.4, .5)), .006)
    licht("AREA", (-2.0, 1.8, 2.4), 260, (.3, .6, 1), 1, (.8, 0, .6), A["wz"])
    licht("AREA", (.6, -2.6, 1.5), 45, (1, .5, .22), 1.2, (.8, 0, .5), A["wz"])
    licht("AREA", (.5, 0, 1.10), 5, (1, .58, .26), .25, (.4, 0, .5), A["wz"], gy=.06)
if S == "G":       # Karosserie loest sich in Einzelteile, darunter das Fahrgestell
    A = auto(tr=False)
    fahre(A, lambda f: 0)
    BAUT = ("Rahmen", "Hinterachse", "Vorderachse", "Raeder", "Lenkung", "Bremse", "Elektrik")
    HOCH = {"Liege": .34, "Geruest": .74, "Karosserie": 1.02, "Tuer": 1.02, "Licht_Sensoren": 1.02}
    for o, t in A["O"].values():
        g = t["gruppe"]
        if g in BAUT:
            continue
        bb = [Vector(c) for c in o.bound_box]
        m_ = sum(bb, Vector()) / 8
        seit = .55 * m_.y if g in ("Karosserie", "Tuer") else 0
        basis = o.location.copy()
        for f in range(0, N + 2):
            q = weich((f - 4) / 17)
            taste(o, "location", basis + Vector((0, seit * q, HOCH.get(g, 1) * q)), f)
    kamera(lambda f: (.85 + 4.35 * math.cos(math.radians(-52 + 30 * f / N)), Y0 + 4.35 * math.sin(math.radians(-52 + 30 * f / N)) * .78, 1.35), lambda f: (.85, Y0, .28 + .52 * weich((f - 4) / 17)),
           lambda f: 27, 5.6, lambda f: (1.2, Y0, .4))
    licht("AREA", (3.2, Y0 - 2.4, 3.2), 330, (1, .88, .74), 1.6, (.8, Y0, .5))
    licht("AREA", (-2.5, Y0 + 2.2, 2.8), 420, (.35, .65, 1), 1.4, (.8, Y0, .5))
if S == "H":       # Abfahrt
    A = auto()
    x = lambda f: 1.0 + f * .045 + .0009 * f * f
    fahre(A, x)
    regen(-6, 10, -4, 4, 11000)
    kamera(misch((-2.9, Y0 + .55, .24), (-2.2, Y0 + .40, .30)), lambda f: (x(f) + .3, Y0 - .02, .72 + .002 * f), lambda f: 40, 2.0, lambda f: (x(f) - .3, Y0, .5))
    licht("AREA", (9, 2.0, 4), 700, (.3, .6, 1), 2.5, (3, Y0, .3))

NURAUTO = bpy.data.collections.new("NURAUTO")
def _zum_auto(o):
    while o:
        if o.name.startswith("AUTO"):
            return True
        o = o.parent
    return False
for o in bpy.data.objects:
    if o.type == "MESH" and (_zum_auto(o) or o.name.startswith("regen")):
        NURAUTO.objects.link(o)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.name not in STADTLICHT and o.data.type == "AREA":
        o.light_linking.receiver_collection = NURAUTO
for n in STADTLICHT:
    if bpy.data.objects[n].data.type == "AREA":
        bpy.data.objects[n].visible_glossy = False

# ---------------------------------------------------------------- Rendern
r = sc.render
r.resolution_x, r.resolution_y = 1080, 1920
r.resolution_percentage = int(os.environ.get("PROZENT", 100))
CY = os.environ.get("MASCHINE", "CYCLES") == "CYCLES"
r.engine = "CYCLES" if CY else "BLENDER_EEVEE"
smp = int(os.environ.get("SAMPLES", 40))
e = sc.eevee
e.taa_render_samples, e.use_raytracing = smp, True
e.ray_tracing_options.resolution_scale = "1"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "METAL"
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "METAL"
c = sc.cycles
c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "GPU", smp, True, .03
c.use_denoising, c.denoiser, c.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 6, 2, 3, 4, 16
c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive, c.use_light_tree = 3, False, False, True
r.use_persistent_data = True
r.use_motion_blur, r.motion_blur_shutter = True, .5
for o in bpy.data.objects:
    for ad in (o.animation_data, o.data.animation_data if o.data else None):
        if ad and ad.action:
            for la in ad.action.layers:
                for st in la.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"
sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "AgX", "AgX - Medium High Contrast", BEL
r.image_settings.file_format = "PNG"
import time
if MODE == "still":
    for q in argv[2:]:
        f = max(1, min(N, round(float(q) * N)))
        sc.frame_set(f)
        t0 = time.time()
        r.filepath = f"{V}/frames/k2_{S}_{f:03d}{'' if CY else '_ee'}.png"
        bpy.ops.render.render(write_still=True)
        print("DAUER", S, f, round(time.time() - t0, 1), flush=True)
else:
    ZIEL = os.environ.get("ZIEL", "k2")
    os.makedirs(f"{V}/frames/{ZIEL}{S}", exist_ok=True)
    r.use_overwrite, r.use_placeholder = False, False
    r.filepath = f"{V}/frames/{ZIEL}{S}/"
    if len(argv) > 3:
        sc.frame_start, sc.frame_end = int(argv[2]), int(argv[3])
    bpy.ops.render.render(animation=True)
