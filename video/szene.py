"""HEIMLIEGER-Short: baut und rendert eine Szene in Blender 5.x.

Blender -b --factory-startup -P szene.py -- <szene 1..8> [still F | anim]
Liest video/timing.json (Dauer und Einsaetze der Sprecherzeilen, aus ton.py) und cad/stl/.
"""
import bpy, json, math, os, random, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:]
S = int(argv[0])
MODE = argv[1] if len(argv) > 1 else "still"
FPS = 24
T = json.load(open(HERE + "/timing.json"))
SC = T["szenen"][str(S)]
DUR = SC["dauer"]
N = round(DUR * FPS)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
COL = sc.collection


# ------------------------------------------------------------------ Material
MATS = {}


def mat(name, rgb, rough=.6, metal=0, emit=0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*rgb, 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m


def emit_socket(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]


def cobble(name, rgb, scale):
    m = mat(name, rgb, .75)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = scale
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[c * .35 for c in rgb], 1)
    r.color_ramp.elements[1].color = (*rgb, 1)
    r.color_ramp.elements[1].position = .12
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = .5
    bp.inputs["Distance"].default_value = .02
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    nt.links.new(v.outputs["Distance"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(r.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ Grundkoerper
def link(o, m=None, parent=None):
    if o.name not in COL.objects:
        COL.objects.link(o)
    if m:
        o.data.materials.clear()
        o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    COL.objects.link(o)
    o.parent = parent
    return o


def mesh(name, verts, faces, m, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    return link(o, m, parent)


def box(name, size, loc, m, parent=None, bevel=0):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, v, f, m, parent, loc)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 3
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def ball(name, r, loc, m, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=r)
    o = bpy.context.object
    o.name = name
    o.location = loc
    o.scale = scale
    return smooth(link(o, m, parent))


def cyl(name, r, h, loc, m, parent=None, r2=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = bpy.context.object
    o.name = name
    o.location = loc
    o.rotation_euler = rot
    link(o, m, parent)
    b = o.modifiers.new("b", "BEVEL")
    b.width = min(r, h) * .12
    b.segments = 2
    return smooth(o)


def capsule(name, r, l, m, parent, r2=None):
    """Glied von (0,0,0) nach (0,0,-l)."""
    cyl(name, r2 or r, l, (0, 0, -l / 2), m, parent, r)
    ball(name + "_a", r, (0, 0, 0), m, parent)
    ball(name + "_b", r2 or r, (0, 0, -l), m, parent)


def text(s, size, loc, m, rot=(math.pi / 2, 0, 0), parent=None, font="Arial Black.ttf", depth=.02):
    cu = bpy.data.curves.new(s, "FONT")
    cu.body = s
    cu.size = size
    cu.extrude = depth
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/" + font, check_existing=True)
    o = bpy.data.objects.new(s, cu)
    o.location = loc
    o.rotation_euler = rot
    COL.objects.link(o)
    cu.materials.append(m)
    o.parent = parent
    return o


def light(kind, loc, energy, rgb=(1, 1, 1), size=.3, rot=None, parent=None, spot=None):
    l = bpy.data.lights.new("L", kind)
    l.energy = energy
    l.color = rgb
    if kind == "AREA":
        l.size = size
    elif kind == "SUN":
        l.angle = .05
    else:
        l.shadow_soft_size = size
    if spot:
        l.spot_size = spot
        l.spot_blend = .6
    o = bpy.data.objects.new("L", l)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    COL.objects.link(o)
    o.parent = parent
    return o


def key(o, path, val, f, idx=-1):
    if idx >= 0:
        getattr(o, path)[idx] = val
    else:
        setattr(o, path, val)
    o.keyframe_insert(path, index=idx, frame=f)


def fr(t):
    return 1 + t * FPS


# ------------------------------------------------------------------ Farben
M_ALU = mat("alu", (.62, .65, .68), .3, .9)
M_DARK = mat("dunkel", (.03, .035, .045), .5)
M_TYRE = mat("reifen", (.02, .02, .022), .8)
M_POL = mat("polster", (.95, .32, .06), .75)
M_KIS = mat("kissen", (.95, .9, .8), .8)
M_HOLZ = mat("holz", (.42, .22, .09), .5)
M_LED = mat("led", (.1, .85, 1), .3, 0, 6)
M_HEAD = mat("scheinwerfer", (1, .95, .8), .3, 0, 12)
M_TAIL = mat("ruecklicht", (1, .03, .02), .3, 0, 6)
M_RED = mat("notaus", (.9, .02, .02), .35)
M_YEL = mat("eimer", (.98, .75, .05), .5)
M_LACK = mat("lack", (.03, .30, .30), .25, .3)
M_GLAS = mat("glas_auto", (.55, .8, .9), .05)
for n_ in M_GLAS.node_tree.nodes:
    if n_.type == "BSDF_PRINCIPLED":
        n_.inputs["Alpha"].default_value = .22
M_GLAS.surface_render_method = "BLENDED"
SKIN = mat("haut", (.86, .55, .4), .6)
SKIN2 = mat("haut2", (.36, .2, .12), .6)
WHITE = mat("weiss", (.9, .9, .88), .6)
BLACK = mat("schwarz", (.015, .015, .015), .3)


# ------------------------------------------------------------------ Liege aus dem CAD
def cadmat(n):
    for k, m in (("Reifen", M_TYRE), ("Polster", M_POL), ("Kopfkissen", M_KIS), ("Schale", M_HOLZ), ("Lehne_", M_HOLZ),
                 ("Statusleiste", M_LED), ("Ruecklicht", M_TAIL), ("Notaus_Pilz", M_RED),
                 ("Notaus_Sockel", M_YEL), ("Notfalleimer", M_YEL), ("Eimerboden", M_YEL), ("Akku", M_DARK), ("Rechner", M_DARK),
                 ("Lidar", M_DARK), ("Tuerglas", M_GLAS), ("Bugscheibe", M_GLAS), ("Lichtband", M_LED), ("Scheinwerferring", M_DARK), ("Heck", M_LACK), ("Dachholm", M_LACK), ("Bughaube", M_LACK), ("Tuerrahmen", M_LACK), ("Schuerze", M_LACK), ("Kamera", M_DARK), ("Radar", M_DARK), ("Stoss", M_DARK), ("Lenkmotor", M_DARK),
                 ("Getraenke", M_DARK), ("Scheinwerfer", M_HEAD)):
        if n.startswith(k):
            return m
    return M_ALU


AUGEN = True


def tueren(L, pts, flattern=0):
    """pts: [(t, Grad)]; 0 = zu, 88 = offen. flattern: Grad Wackeln bei offener Fahrt."""
    for d, sg in L["tuer"].values():
        for t, g in pts:
            key(d, "rotation_euler", sg * math.radians(g), fr(t), 0)
        if flattern:
            for i in range(int(DUR * 3) + 2):
                key(d, "rotation_euler", sg * math.radians(pts[0][1] + flattern * (1 if i % 2 else -1)), fr(i / 3), 0)


def liege():
    root = empty("LIEGE")
    body = empty("LIEGE_AUFBAU", parent=root)
    d = ROOT + "/cad/stl/"
    objs = []
    for f in sorted(os.listdir(d)):
        bpy.ops.wm.stl_import(filepath=d + f)
        o = bpy.context.object
        o.name = f[:-4].split("__")[1]
        objs.append((f.split("__")[0], o))
    # Einheit aus dem bekannten Reifendurchmesser (320 mm) bestimmen
    r = next(o for c, o in objs if o.name.startswith("Reifen_VL"))
    k = .32 / r.dimensions.z
    steer, spin = {}, {}
    for tag, sx, sy in (("VL", 1, 1), ("VR", 1, -1), ("HL", -1, 1), ("HR", -1, -1)):
        steer[tag] = empty("LENK_" + tag, (sx * .68, sy * .36, .16), root)
        spin[tag] = empty("ROLL_" + tag, (0, 0, 0), steer[tag])
    # Scharnierachsen der Fluegeltueren aus der Tuergeometrie: Oberkante innen, vorn und hinten
    tuer = {}
    for n, sg in (("links", 1), ("rechts", -1)):
        o = next(o for c, o in objs if o.name == "Tuerrahmen_" + n)
        vs = [v.co * k for v in o.data.vertices]
        inn = [v for v in vs if abs(v.y) < .096]
        xa, xb = min(v.x for v in inn), max(v.x for v in inn)
        za = max(v.z for v in inn if v.x < xa + .01)
        zb = max(v.z for v in inn if v.x > xb - .01)
        a, b = Vector((xa, sg * .09, za)), Vector((xb, sg * .09, zb))
        e = empty("SCHARNIER_" + n, a, body)
        e.rotation_euler = (0, -math.atan2(b.z - a.z, b.x - a.x), 0)
        dreh = empty("TUER_" + n, (0, 0, 0), e)
        tuer[n] = (dreh, sg)
    bpy.context.view_layer.update()
    for c, o in objs:
        tag = o.name[-2:]
        o.data.transform(Matrix.Scale(k, 4))
        link(o, cadmat(o.name))
        if c.startswith("Rad_") or o.name.startswith(("Schwinge", "Gabelkopf")):
            p = spin[tag] if c.startswith("Rad_") else steer[tag]
            o.data.transform(Matrix.Translation(-steer[tag].location))
            o.parent = p
        elif c.startswith("Tuer_"):
            dreh = tuer[c[5:]][0]
            o.data.transform((body.matrix_world.inverted() @ dreh.matrix_world).inverted())
            o.parent = dreh
        else:
            o.parent = body
        for pl in o.data.polygons:
            pl.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(35))
    # Comic-Gesicht: die Scheinwerfer sind die Augen
    eyes = []
    if AUGEN:
        for sg in (1, -1):
            eyes.append(ball("AUGE", .064, (1.05, sg * .14, .53), M_LED, body, (.35, 1, 1)))
    # Bierflasche/Becher im Halter (alkoholfrei fuer die Liege, nicht fuer Kalle)
    return {"root": root, "body": body, "steer": steer, "spin": spin, "eyes": eyes, "tuer": tuer}


def drive(L, pts, wobble=.004):
    """pts: [(t, x, y, gierwinkel)] -> Fahrt mit drehenden Raedern."""
    for t, x, y, a in pts:
        key(L["root"], "location", (x, y, 0), fr(t))
        key(L["root"], "rotation_euler", (0, 0, a), fr(t))
    ev = L["root"]
    dist, last = 0, None
    for f in range(1, N + 1):
        sc.frame_set(f)
        p = ev.matrix_world.translation.copy()
        h = ev.matrix_world.to_3x3() @ Vector((1, 0, 0))
        if last is not None:
            dist += (p - last).dot(h)
            sp = (p - last).length * FPS
        else:
            sp = 0
        last = p
        for s in L["spin"].values():
            key(s, "rotation_euler", dist / .16, f, 1)
        q = min(1, sp)
        key(L["body"], "location", q * wobble * (math.sin(f * 1.7) + .6 * math.sin(f * 2.9)), f, 2)


# ------------------------------------------------------------------ Figuren
def figur(name, shirt, hose, haut=SKIN, haar=(.12, .06, .03), brille=False, sandalen=False, frisur=1):
    ms, mh = mat("s_" + name, shirt, .8), mat("h_" + name, hose, .8)
    hr = mat("haar_" + name, haar, .7)
    j = {}
    j["root"] = empty(name)
    j["hip"] = empty(name + "_hip", (0, 0, .88), j["root"])
    j["chest"] = empty(name + "_chest", (0, 0, 0), j["hip"])
    ball("becken", .155, (0, 0, .02), mh, j["hip"], (.85, 1.1, .8))
    ball("bauch", .19, (.035, 0, .19), ms, j["chest"], (.95, 1.02, 1.0))
    ball("brust", .185, (0, 0, .38), ms, j["chest"], (.8, 1.12, .85))
    cyl("hals", .055, .12, (0, 0, .55), haut, j["chest"])
    j["head"] = empty(name + "_head", (0, 0, .60), j["chest"])
    ball("kopf", .165, (0, 0, .14), haut, j["head"], (.95, .92, 1.08))
    ball("nase", .035, (.165, 0, .12), haut, j["head"])
    for s in (1, -1):
        ball("ohr", .04, (0, s * .155, .13), haut, j["head"], (.6, .5, 1))
        e = ball("auge", .036, (.135, s * .058, .17), WHITE, j["head"])
        ball("pupille", .017, (.160, s * .055, .17), BLACK, j["head"], (.6, 1, 1))
        j.setdefault("augen", []).append(e)
        # Lider: von oben her schliessend
        l = ball("lid", .043, (.134, s * .058, .206), haut, j["head"], (1.02, 1.02, .01))
        j.setdefault("lider", []).append(l)
    if frisur:
        ball("haar", .176, (-.028, 0, .175), hr, j["head"], (.94, .96, .98))
        ball("tolle", .06, (.09, 0, .30), hr, j["head"], (1.2, 1.6, .7))
    j["mund"] = ball("mund", .042, (.148, 0, .055), mat("mund", (.25, .02, .03), .5), j["head"], (.4, 1.1, .18))
    if brille:
        g = empty("brille", (0, 0, 0), j["head"])
        for s in (1, -1):
            ball("glas", .05, (.158, s * .062, .172), BLACK, g, (.3, 1.05, .8))
            box("buegel", (.17, .01, .012), (.075, s * .152, .18), BLACK, g)
        box("steg", (.012, .05, .012), (.172, 0, .182), BLACK, g)
        j["brille"] = g
    for s, n in ((1, "L"), (-1, "R")):
        a = j["arm" + n] = empty("arm" + n, (0, s * .215, .46), j["chest"])
        capsule("oa", .062, .25, ms, a, .052)
        b = j["ua" + n] = empty("ua" + n, (0, 0, -.25), a)
        capsule("ua", .046, .23, haut, b, .038)
        ball("hand", .055, (0, 0, -.27), haut, b, (.8, .7, 1.1))
        a = j["bein" + n] = empty("bein" + n, (0, s * .095, -.02), j["hip"])
        capsule("os", .088, .40, mh, a, .068)
        b = j["us" + n] = empty("us" + n, (0, 0, -.40), a)
        capsule("us", .058, .38, haut if sandalen else mh, b, .045)
        if sandalen:
            cyl("socke", .056, .22, (0, 0, -.29), WHITE, b)
        fu = j["fuss" + n] = empty("fuss" + n, (0, 0, -.40), b)
        ball("fuss", .062, (.055, 0, -.015), WHITE if sandalen else BLACK, fu, (2.0, .95, .75))
        if sandalen:
            box("sohle", (.27, .11, .03), (.05, 0, -.058), mat("sandale", (.02, .06, .3), .5), fu, bevel=.012)
            box("riemen", (.09, .125, .05), (.075, 0, .012), mat("sandale", (.02, .06, .3), .5), fu, bevel=.015)
    return j


LIEGEN = {"hip": (0, -.94, 0), "chest": (0, 0, 0), "head": (0, .42, 0), "beinL": (0, -.74, .04), "beinR": (0, -.74, -.04),
          "usL": (0, .25, 0), "usR": (0, .25, 0), "fussL": (0, .0, .15), "fussR": (0, 0, -.15),
          "armL": (.12, .15, 0), "armR": (-.12, .15, 0), "uaL": (0, -.75, 0), "uaR": (0, -.75, 0)}
KEYS = list(LIEGEN)


def pose(j, p, f):
    for k, r in p.items():
        key(j[k], "rotation_euler", r, f)


def hinlegen(j, L):
    j["root"].parent = L["body"]
    j["hip"].location = (-.10, 0, .745)
    pose(j, LIEGEN, 1)


def lid(j, v, f):
    for l in j["lider"]:
        l.location.z = .176 + (1 - v) * .03
        key(l, "scale", (1.06, 1.06, max(.01, v * 1.0)), f)
        l.keyframe_insert("location", frame=f)


def sprechen(j=None, eyes=None):
    """Mund (Kalle) und Augen (KI) folgen der Lautstaerkehuellkurve."""
    for z in SC["zeilen"]:
        if z["rolle"] == "Kalle" and j:   # vor dem ersten Laut geschlossen
            key(j["mund"], "scale", (.4, 1.1, .18), round(fr(z["start"])) - 1)
        for i, e in enumerate(z["huelle"]):
            f = round(fr(z["start"])) + i
            if z["rolle"] == "Kalle" and j:
                key(j["mund"], "scale", (.5, 1.1 - .3 * e, .18 + 1.25 * e), f)
            if z["rolle"] == "KI" and eyes:
                for a in eyes:
                    key(a, "scale", (.35, 1 + .15 * e, .55 + .75 * e), f)
        f = round(fr(z["start"])) + len(z["huelle"])
        if z["rolle"] == "Kalle" and j:
            key(j["mund"], "scale", (.4, 1.1, .18), f)


def t_line(i):
    return SC["zeilen"][i]["start"]


# ------------------------------------------------------------------ Kulissen
WARM = mat("fenster", (1, .55, .16), .4, 0, 1.3)
COLD = mat("fenster_dunkel", (.03, .05, .09), .15)
PUTZ = [mat("putz%d" % i, c, .9) for i, c in enumerate(((.82, .76, .62), (.75, .52, .36), (.72, .74, .68), (.8, .66, .42), (.62, .45, .42)))]
BALKEN = mat("balken", (.10, .045, .02), .8)
DACH = mat("dach", (.33, .09, .05), .85)


def haus(x, side, w=5, h=5.4, i=0, tuer=True):
    """Fachwerkhaus; Front zeigt zur Strasse (y=0). side +1 = links."""
    e = empty("haus", (x, side * 4.6, 0))
    if side > 0:
        e.rotation_euler.z = 0
    else:
        e.rotation_euler.z = math.pi
    p = PUTZ[i % len(PUTZ)]
    box("wand", (w, 5, h), (0, 2.5, h / 2), p, e)
    gh = w * .62
    mesh("giebel", [(-w / 2, 0, h), (w / 2, 0, h), (0, 0, h + gh), (-w / 2, 5, h), (w / 2, 5, h), (0, 5, h + gh)],
         [(0, 1, 2), (3, 5, 4)], p, e)
    q, o = w / 2 + .3, .3
    k = gh / (w / 2)
    for s in (1, -1):
        mesh("dach", [(s * q, -o, h - .3 * k), (0, -o, h + gh + .02), (0, 5, h + gh + .02), (s * q, 5, h - .3 * k),
                      (s * q, -o, h - .3 * k + .16), (0, -o, h + gh + .2), (0, 5, h + gh + .2), (s * q, 5, h - .3 * k + .16)],
             [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], DACH, e)

    def b(ax, az, bx, bz, t=.16):
        l = math.hypot(bx - ax, bz - az)
        o_ = box("balken", (l, .08, t), ((ax + bx) / 2, -.03, (az + bz) / 2), BALKEN, e)
        o_.rotation_euler.y = -math.atan2(bz - az, bx - ax)

    for z in (2.6, h - .08):
        b(-w / 2, z, w / 2, z, .2)
    for x_ in (-w / 2 + .08, -w / 6, w / 6, w / 2 - .08):
        b(x_, 2.6, x_, h)
    b(-w / 2 + .1, 2.7, -w / 6, h - .2)
    b(w / 2 - .1, 2.7, w / 6, h - .2)
    b(-w / 4, h, 0, h + gh * .95)
    b(w / 4, h, 0, h + gh * .95)
    b(-w / 4, h + gh * .42, w / 4, h + gh * .42)
    for z, xs in ((3.9, (-w / 3 + .02, 0, w / 3 - .02)), (1.45, (-w / 3, w / 3) if tuer else (-w / 3, 0, w / 3)), (h + gh * .22, (0,))):
        for x_ in xs:
            an = random.random() < .5
            box("rahmen", (.92, .1, 1.12), (x_, -.05, z), WHITE, e)
            box("glas", (.76, .1, .96), (x_, -.075, z), WARM if an else COLD, e)
            box("sprosse", (.05, .1, .96), (x_, -.09, z), WHITE, e)
            if z == 3.9:
                box("blumen", (.95, .22, .16), (x_, -.18, z - .66), mat("kasten", (.3, .12, .05)), e)
                for q_ in range(5):
                    ball("blume", .09, (x_ - .36 + q_ * .18, -.2, z - .55), mat("bl%d" % (q_ % 2), ((.8, .05, .1), (.9, .3, .5))[q_ % 2]), e)
    if tuer:
        box("tuer", (1.05, .1, 2.15), (0, -.04, 1.08), mat("tuer%d" % (i % 3), ((.05, .16, .1), (.3, .05, .04), (.05, .1, .25))[i % 3]), e, .02)
        ball("knauf", .05, (.38, -.13, 1.05), mat("messing", (.8, .55, .15), .3, 1), e)
    return e


def laterne(x, y, hell=True):
    e = empty("laterne", (x, y, 0))
    cyl("mast", .045, 3.1, (0, 0, 1.55), M_DARK, e)
    cyl("fuss", .11, .3, (0, 0, .15), M_DARK, e)
    cyl("kopf", .11, .36, (0, 0, 3.25), mat("lampe", (1, .72, .35), .4, 0, 9), e, .17)
    cyl("hut", .22, .16, (0, 0, 3.51), M_DARK, e, .02)
    if hell:
        light("POINT", (0, -.35 if y > 0 else .35, 3.1), 130, (1, .66, .32), .2, parent=e)


def strasse(x0=-14, x1=46, radweg=True):
    mesh("pflaster", [(x0, -5, 0), (x1, -5, 0), (x1, 5, 0), (x0, 5, 0)], [(0, 1, 2, 3)], cobble("pflaster", (.24, .22, .21), 5.5))
    if radweg:
        mesh("radweg", [(x0, -1.05, .004), (x1, -1.05, .004), (x1, 1.05, .004), (x0, 1.05, .004)], [(0, 1, 2, 3)], mat("radweg", (.34, .07, .05), .8))
        for y in (1.05, -1.05):
            mesh("linie", [(x0, y - .05, .008), (x1, y - .05, .008), (x1, y + .05, .008), (x0, y + .05, .008)], [(0, 1, 2, 3)], WHITE)


def stadt(x0=-14, x1=46, hell=2):
    strasse(x0, x1)
    i, x = 0, x0 + 2.5
    while x < x1:
        w = (5, 4.4, 5.6)[i % 3]
        haus(x + w / 2, 1, w, 5.2 + .5 * (i % 3), i)
        haus(x + w / 2 - .8, -1, w, 5.6 - .4 * (i % 3), i + 2)
        x += w + .02
        i += 1
    for k, x in enumerate(range(int(x0) + 4, int(x1), 7)):
        if S == 5 and k % 2 and abs(x - 12.6) < 4:
            continue
        laterne(x, 3.2 if k % 2 else -3.2)
    verschmelzen()


def verschmelzen():
    """Alle unbewegten Netze zu einem Objekt zusammenfassen: deutlich schnelleres Rendern."""
    def bewegt(o):
        while o:
            if o.animation_data or o.constraints or o.name.startswith("LIEGE"):
                return True
            o = o.parent
        return False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    neu, alt = [], []
    for o in [o for o in COL.objects if o.type == "MESH" and not bewegt(o)]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        n = bpy.data.objects.new("statisch", me)
        neu.append(n)
        alt.append(o)
    for o in alt:
        bpy.data.objects.remove(o)
    for n in neu:
        COL.objects.link(n)
        n.select_set(True)
    if len(neu) > 1:
        bpy.context.view_layer.objects.active = neu[0]
        with bpy.context.temp_override(active_object=neu[0], selected_editable_objects=neu, selected_objects=neu):
            bpy.ops.object.join()
    print("verschmolzen:", len(neu))


def welt(rgb, st=1):
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value = (*rgb, 1)
    b.inputs[1].default_value = st


CAM = bpy.data.cameras.new("CAM")
cam = bpy.data.objects.new("CAM", CAM)
COL.objects.link(cam)
sc.camera = cam
ziel = empty("ZIEL")
con = cam.constraints.new("TRACK_TO")
con.target = ziel
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
CAM.lens = 32
CAM.sensor_fit = "VERTICAL"
CAM.sensor_height = 36


def kamera(pts, parent=None):
    """[(t, kamera, ziel, brennweite)], wahlweise an ein Objekt gehaengt (nur Position)."""
    if parent:
        for o in (cam, ziel):
            c = o.constraints.new("COPY_LOCATION")
            c.target = parent
            c.use_offset = True
        cam.constraints.move(1, 0)
    for t, c, z, l in pts:
        key(cam, "location", c, fr(t))
        key(ziel, "location", z, fr(t))
        CAM.lens = l
        CAM.keyframe_insert("lens", frame=fr(t))


NACHT = (.018, .028, .075)
ABEND = (.20, .13, .22)

# ================================================================== Szenen
KALLE = dict(shirt=(.62, .05, .08), hose=(.12, .3, .55), sandalen=True)

if S == 1:  # Abfahrt in der Abendstimmung
    welt(ABEND, 1.0)
    light("SUN", (0, 0, 9), 1.6, (1, .55, .35), rot=(math.radians(58), 0, math.radians(-70)))
    stadt(-14, 40)
    L = liege()
    K = figur("Kalle", brille=True, **KALLE)
    hinlegen(K, L)
    # Arme hinter den Kopf
    P = dict(armL=(.5, -2.75, 0), armR=(-.5, -2.75, 0), uaL=(.9, -1.9, 0), uaR=(-.9, -1.9, 0), usL=(0, .25, 0), beinL=(0, -.74, .05), beinR=(0, -.74, -.05))
    pose(K, P, 1)
    for i in range(int(DUR * 2) + 1):
        key(K["fussR"], "rotation_euler", (0, .25 * (i % 2), -.1), fr(i * .5))
    drive(L, [(0, 0, 0, 0), (DUR, DUR * 1.9, 0, 0)])
    kamera([(0, (3.1, -1.5, 1.15), (.1, 0, .78), 34), (DUR * .55, (2.6, -2.5, 1.5), (0, 0, .85), 34), (DUR, (2.1, -3.2, 1.7), (0, 0, .95), 34)], L["root"])
    sprechen(K, L["eyes"])

if S == 2:  # Technikschau
    welt((.012, .03, .07), 1)
    mesh("boden", [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], mat("studio", (.02, .05, .11), .28))
    g = mat("raster", (.08, .35, .6), .5, 0, .8)
    for i in range(-12, 13):
        box("g", (24, .008, .002), (0, i * .5, .002), g)
        box("g", (.008, 24, .002), (i * .5, 0, .002), g)
    light("AREA", (2.5, -3, 4), 190, (1, .95, .9), 2.5, rot=(math.radians(42), 0, math.radians(40)))
    light("AREA", (-3, 3, 3), 170, (.3, .6, 1), 2, rot=(math.radians(-50), 0, math.radians(40)))
    L = liege()
    cyl("becher", .034, .13, (.12, -.36, .775), mat("becherm", (.9, .55, .08), .2), L["body"])
    cyl("schaum", .036, .03, (.12, -.36, .85), WHITE, L["body"])
    # Lenkmodule drehen auf Querfahrt, dann seitlich rollen
    for tag, s in L["steer"].items():
        for t, a in ((0, 0), (.3, 0), (.9, math.pi / 2 * .999), (1.9, math.pi / 2 * .999), (2.4, 0)):
            key(s, "rotation_euler", (0, 0, a), fr(t))
    drive(L, [(0, 0, 0, 0)], 0)
    for t, y in ((0, 0), (.9, 0), (1.9, .35), (2.4, .35)):
        key(L["root"], "location", (0, y, 0), fr(t))
    A = SC["marken"]   # Kamerafahrt folgt den Woertern
    c1, c2, c3, c4 = A
    kamera([(0, (3.0, -2.6, .9), (.1, 0, .5), 34), (c1 - .15, (3.0, -2.5, .8), (.1, .1, .5), 34),
            (c2 - .25, (.9, -1.5, 1.85), (-.83, .30, 1.50), 34), (c3 - .35, (.75, -1.2, 1.85), (-.83, .33, 1.50), 34),
            (c3, (1.1, 1.75, 1.35), (.12, .68, .72), 34), (c4 - .5, (1.0, 1.65, 1.3), (.13, .70, .72), 34),
            (c4 + .1, (1.35, -1.55, 1.25), (.1, 0, .80), 40), (DUR, (.95, -1.15, 1.08), (.11, -.02, .80), 46)])
    sprechen(None, L["eyes"])

if S in (3, 4):  # Party vor dem Club
    welt(NACHT, 1)
    strasse(-12, 14, False)
    for k, x in enumerate((-9.2, 7.4)):
        haus(x, 1, 5.4, 5.6, k)
    # Club: offene Front mit Tanzflaeche
    wand = mat("clubwand", (.05, .035, .07), .8)
    box("decke", (11, 6, .3), (-.9, 7.6, 3.6), wand)
    box("sturz", (11.2, .3, 1.7), (-.9, 4.6, 4.35), wand)
    box("rueck", (11, .2, 3.6), (-.9, 10.4, 1.8), mat("rueckwand", (.10, .04, .16), .6))
    for x in (-6.3, 4.5):
        box("seite", (.35, 6, 5.2), (x, 7.5, 2.6), wand)
    fl = [mat("fl%d" % i, c, .3, 0, 1.5) for i, c in enumerate(((1, .05, .5), (.05, .5, 1), (1, .7, .05), (.2, 1, .3)))]
    fliesen = []
    for ix in range(10):
        for iy in range(5):
            box("fliese", (1.02, 1.02, .06), (-5.6 + ix * 1.06, 5.4 + iy * 1.06, .03), fl[(ix * 2 + iy * 3) % 4])
    for i, m in enumerate(fl):
        for b in range(int(DUR * 2.1) + 2):
            s = emit_socket(m)
            s.default_value = .9 if (b + i) % 4 in (0, 1) else .08
            s.keyframe_insert("default_value", frame=fr(b * 60 / 126))
    text("ZUM LETZTEN", .62, (-.9, 4.4, 4.75), mat("neon1", (1, .08, .5), .3, 0, 2.6))
    text("TROPFEN", .85, (-.9, 4.4, 4.0), mat("neon2", (.03, .6, 1), .3, 0, 2.6))
    kugel = ball("disco", .32, (-.9, 6.4, 3.0), mat("spiegel", (.7, .75, .95), .2, .6, .35))
    kugel.data.polygons.foreach_set("use_smooth", [False] * len(kugel.data.polygons))
    for i, c in enumerate(((1, .1, .6), (.15, .5, 1), (1, .75, .1))):
        o = light("SPOT", (-4 + i * 3, 5.2, 3.35), 420, c, .1, spot=math.radians(50))
        for b in range(int(DUR) + 2):
            key(o, "rotation_euler", (math.radians(-18 + 36 * ((b + i) % 2)), math.radians(28 - 56 * ((b + i) % 2)), 0), fr(b))
    light("AREA", (-.9, 4.2, 3.2), 420, (1, .25, .7), 4, rot=(math.radians(-38), 0, 0))
    laterne(4.9, 2.6)
    laterne(-7.2, 2.6)
    light("AREA", (1.5, -6, 5), 160, (.55, .65, 1), 4, rot=(math.radians(52), 0, 0))
    # Tanzende
    D = [((.8, .1, .15), (.08, .08, .1), SKIN), ((.1, .6, .45), (.5, .4, .3), SKIN2), ((.5, .15, .75), (.05, .05, .2), SKIN),
         ((.9, .9, .85), (.35, .05, .08), SKIN2), ((.95, .4, .1), (.1, .2, .1), SKIN)]
    H = [(.05, .03, .02), (.02, .015, .01), (.65, .4, .12), (.02, .015, .01), (.4, .1, .03)]
    for i, (a, b, h) in enumerate(D):
        d = figur("T%d" % i, a, b, h, H[i])
        d["root"].location = (-4.5 + i * 1.75, 6.0 + (i % 2) * 1.0, .06)
        d["root"].rotation_euler.z = -math.pi / 2 + random.uniform(-.5, .5)
        for k in range(int(DUR * 2.1) + 2):
            f = fr(k * 60 / 126)
            u = 1 if (k + i) % 2 else -1
            key(d["hip"], "location", (0, .07 * u, .84 + .03 * (k % 2)), f)
            pose(d, {"hip": (.09 * u, 0, .2 * u), "chest": (-.16 * u, .08, 0), "head": (.12 * u, .12 * (k % 2), 0),
                     "armL": (.35 + .3 * (u > 0), -2.6 + .5 * u, 0), "armR": (-.35 - .3 * (u < 0), -2.6 - .5 * u, 0),
                     "uaL": (0, -.6 - .3 * u, 0), "uaR": (0, -.6 + .3 * u, 0),
                     "beinL": (0, -.25 if u > 0 else 0, 0), "usL": (0, .45 if u > 0 else .1, 0),
                     "beinR": (0, -.25 if u < 0 else 0, 0), "usR": (0, .45 if u < 0 else .1, 0)}, f)
    L = liege()
    K = figur("Kalle", brille=(S == 3), **KALLE)
    if S == 3:
        drive(L, [(0, .3, 1.7, 0), (DUR, .3, 1.7, 0)])
        tueren(L, [(0, 88), (.9, 88), (1.7, 88)])
        # Kalle marschiert mit erhobenen Armen in den Club
        for k in range(int(DUR * 3.2) + 2):
            t = k / 3.2
            f = fr(t)
            u = 1 if k % 2 else -1
            key(K["root"], "location", (-1.3 - .12 * t, 2.7 + .55 * t, 0), f)
            key(K["hip"], "location", (0, 0, .87 + .03 * (k % 2)), f)
            pose(K, {"root": (0, 0, math.pi / 2 + .1), "beinL": (0, -.5 * u, 0), "beinR": (0, .5 * u, 0), "usL": (0, .5 if u < 0 else .1, 0),
                     "usR": (0, .5 if u > 0 else .1, 0), "armL": (.5, -2.7 + .3 * u, 0), "armR": (-.5, -2.7 - .3 * u, 0), "chest": (.08 * u, 0, 0),
                     "uaL": (0, -.3, 0), "uaR": (0, -.3, 0)}, f)
        kamera([(0, (4.3, -3.6, 1.45), (.0, 2.2, 1.55), 30), (DUR, (3.2, -2.5, 1.35), (-.3, 2.2, 1.45), 30)])
        # Augen der Liege schauen ihm nach: Aufbau nickt kurz
        for t, a in ((0, 0), (DUR - 1.2, 0), (DUR - .8, .025), (DUR - .4, 0)):
            key(L["body"], "rotation_euler", (0, a, 0), fr(t))
        sprechen(None, L["eyes"])
    else:
        drive(L, [(0, .3, .9, 0), (DUR, .3, .9, 0)])
        tueren(L, [(0, 88), (DUR, 88)])
        fall = t_line(0) + .35                  # Kipppunkt
        land = fall + .55
        # Torkeln: Schlangenlinie aus dem Club
        st = 9
        for k in range(st + 1):
            t = fall * k / st
            f = fr(t)
            u = 1 if k % 2 else -1
            q = k / st
            key(K["root"], "location", (.9 * (1 - q) + .22 * q + .38 * math.sin(q * 7), 4.6 - 2.95 * q, 0), f)
            pose(K, {"root": (.13 * u, 0, -math.pi / 2 + .5 * math.sin(q * 7)), "hip": (0, .1, 0), "chest": (.22 * u, .18, 0), "head": (-.3 * u, .1, 0),
                     "beinL": (.05, -.5 * u, 0), "beinR": (-.05, .5 * u, 0), "usL": (0, .6 if u < 0 else .1, 0), "usR": (0, .6 if u > 0 else .1, 0),
                     "armL": (.9 + .4 * u, .2, 0), "armR": (-.9 + .4 * u, -.2, 0), "uaL": (0, -.5, 0), "uaR": (0, -.5, 0), "fussL": (0, 0, 0), "fussR": (0, 0, 0)}, f)
            key(K["hip"], "location", (0, 0, .85), f)
        # Fallen in die Liegeposition
        key(K["root"], "location", (.25, 1.25, .28), fr(fall + .28))
        key(K["root"], "rotation_euler", (0, 0, -.7), fr(fall + .28))
        key(K["root"], "location", (.3, .9, 0), fr(land))
        key(K["root"], "rotation_euler", (0, 0, 0), fr(land))
        key(K["hip"], "location", (-.10, 0, .745), fr(land))
        LP = dict(LIEGEN)
        LP.update(armL=(1.15, .2, 0), armR=(-1.25, .1, 0), uaL=(0, -.15, 0), uaR=(0, -.2, 0), head=(.25, .3, 0), beinR=(-.28, -.72, 0))
        pose(K, LP, fr(land))
        # Federn beim Aufprall
        for dt, z in ((-.02, 0), (.08, -.055), (.2, .02), (.32, -.01), (.45, 0)):
            key(L["body"], "location", z, fr(land + dt), 2)
            key(K["root"], "location", z, fr(land + dt), 2)
        for t in (0, land - .1, land + .3, DUR):
            lid(K, .45 if t < land else .75, fr(t))
        z = t_line(0)
        kamera([(0, (3.0, -2.9, 1.5), (.35, 2.4, 1.2), 30), (land, (2.7, -2.3, 1.45), (.2, .95, .95), 32),
                (t_line(1) - .1, (2.5, -1.7, 1.5), (-.1, .9, 1.0), 34), (DUR, (2.2, -.9, 1.6), (-.4, .9, 1.2), 36)])
        sprechen(K, L["eyes"])

if S in (5, 6):  # Heimfahrt
    welt(NACHT, 1)
    light("SUN", (0, 0, 9), .5, (.45, .55, 1), rot=(math.radians(35), 0, math.radians(30)))
    L = liege()
    for s in (1, -1):
        light("SPOT", (1.09, s * .14, .53), 260, (1, .93, .78), .05, rot=(0, math.radians(-76), 0), parent=L["body"], spot=math.radians(62))
    K = figur("Kalle", **KALLE)
    hinlegen(K, L)
    LP = dict(armL=(1.0, .2, 0), armR=(-.12, .15, 0), uaL=(0, -.3, 0), beinR=(-.24, -.72, 0), head=(.15, .4, 0))
    pose(K, LP, 1)
    if S == 5:
        stadt(-14, 40)
        # Doenerbude links am Weg
        X = 12.6
        e = empty("bude", (X, 2.75, 0))
        rot_ = mat("bude", (.75, .04, .03), .5)
        box("theke", (2.7, .8, 1.05), (0, 0, .53), rot_, e, .03)
        box("platte", (2.9, 1.0, .07), (0, -.02, 1.09), WHITE, e, .02)
        box("ruecken", (2.7, .1, 2.6), (0, 1.35, 1.3), mat("budeinnen", (.85, .65, .35), .7), e)
        box("dachb", (3.0, 2.2, .12), (0, .5, 2.65), rot_, e, .03)
        for s in (1, -1):
            cyl("pf", .04, 2.6, (s * 1.35, -.35, 1.3), WHITE, e)
        for i in range(8):
            o = box("markise", (.375, .7, .04), (-1.31 + i * .375, -.85, 2.5), WHITE if i % 2 else rot_, e)
            o.rotation_euler.x = .45
        box("schild", (2.7, .1, .85), (0, -.5, 3.12), M_DARK, e, .02)
        text("DÖNER", .6, (0, -.6, 3.12), mat("neon3", (1, .22, .02), .3, 0, 2.8), parent=e)
        sp = cyl("spiess", .13, .85, (.75, .35, 1.65), mat("fleisch", (.45, .17, .06), .5), e, .26)
        key(sp, "rotation_euler", (0, 0, 0), 1)
        key(sp, "rotation_euler", (0, 0, 9), N)
        box("grill", (.5, .06, .9), (.75, .72, 1.65), mat("glut", (1, .2, .02), .5, 0, 7), e)
        light("POINT", (0, -.1, 2.35), 90, (1, .8, .55), .3, parent=e)
        V = figur("Verkauf", (.9, .9, .9), (.1, .1, .1), SKIN, (.03, .02, .015))
        V["root"].location = (X - .35, 3.45, .1)
        V["root"].rotation_euler.z = -math.pi / 2
        d = empty("doener")
        mesh("brot", [(0, 0, 0)] + [(.13 * math.cos(a), 0, .13 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
             + [(0, .07, 0)] + [(.13 * math.cos(a), .07, .13 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]],
             [tuple(range(0, 12)), tuple(range(23, 11, -1))] + [(i, i + 12, (i + 1) % 12 + 12, (i + 1) % 12) for i in range(12)],
             mat("brot", (.8, .55, .25), .8), d)
        for i in range(6):
            ball("salat", .03, (-.1 + i * .04, .035, .02 - .02), mat("sal%d" % (i % 3), ((.2, .6, .1), (.85, .08, .05), (.5, .1, .4))[i % 3]), d, (1, 1.3, .8))
        a0, a1 = t_line(0), t_line(1)
        halt = DUR - 1.7
        ab = a1 + .7
        drive(L, [(0, 3.0, 0, 0), (ab, 3.0 + 1.9 * ab, 0, 0), ((ab + halt) / 2 + .1, 10.6, .6, .28), (halt, 12.5, 1.35, 0), (DUR, 12.5, 1.35, 0)])
        tueren(L, [(0, 92)], 6)
        # linker Arm (Budenseite) schiesst hoch und greift spaeter zu
        for t, r_, u in ((0, (.12, .15, 0), (0, -.75, 0)), (a0 - .1, (.12, .15, 0), (0, -.75, 0)), (a0 + .12, (.15, -1.9, 0), (0, -.05, 0)),
                        (halt - .3, (.15, -1.8, 0), (0, -.1, 0)), (halt + .25, (1.55, -.35, 0), (0, 0, 0)), (halt + .75, (1.55, -.35, 0), (0, 0, 0)),
                        (halt + 1.2, (.7, -1.0, 0), (.3, -1.1, 0)), (DUR, (.7, -1.0, 0), (.3, -1.1, 0))):
            pose(K, {"armL": r_, "uaL": u}, fr(t))
        pose(K, {"armR": (-1.0, .2, 0), "uaR": (0, -.3, 0)}, 1)
        for t, v in ((0, .75), (a0 - .05, .75), (a0 + .08, 0), (DUR, .15)):
            lid(K, v, fr(t))
        pose(V, {"armR": (0, -1.2, 0), "armL": (.1, -.5, 0), "uaL": (0, -.9, 0)}, fr(halt - .2))
        pose(V, {"armR": (0, -1.55, 0)}, fr(halt + .3))
        # Doener wandert vom Verkaeufer zu Kalle
        key(d, "location", (X - .55, 2.7, 1.42), 1)
        key(d, "location", (X - .55, 2.7, 1.42), fr(halt + .3))
        for f in range(round(fr(halt + .65)), N + 1):   # ab hier klebt der Doener an der Hand
            sc.frame_set(f)
            key(d, "location", K["uaL"].matrix_world @ Vector((.03, .03, -.33)), f)
        kamera([(0, (5.6, -1.6, 1.35), (2.9, 0, .95), 34), (a0 + .5, (6.6, -1.5, 1.35), (3.0 + 1.9 * a0, .0, 1.0), 36),
                (ab, (3.2 + 1.9 * ab + 2.4, -2.2, 1.6), (3.1 + 1.9 * ab, 0, 1.0), 32),
                (halt, (14.7, -2.6, 1.75), (12.5, 1.7, 1.35), 30), (DUR, (14.4, -2.1, 1.7), (12.3, 1.7, 1.35), 32)])
        sprechen(K, L["eyes"])
    else:
        # Radweg durch den Park
        mesh("wiese", [(-20, -14, -.01), (50, -14, -.01), (50, 14, -.01), (-20, 14, -.01)], [(0, 1, 2, 3)], mat("wiese", (.035, .09, .03), .95))
        mesh("radweg", [(-20, -1.3, .004), (50, -1.3, .004), (50, 1.3, .004), (-20, 1.3, .004)], [(0, 1, 2, 3)], mat("asphalt", (.10, .10, .11), .8))
        for i in range(24):
            box("strich", (1.2, .09, .004), (-18 + i * 2.8, 0, .008), WHITE)
        for i in range(26):
            x, y = -12 + i * 2.1, (3.2 + random.random() * 4) * (1 if i % 2 else -1)
            h = random.uniform(1.5, 2.2)
            cyl("stamm", .13, h, (x, y, h / 2), BALKEN, None, .09)
            for q in range(4):
                ball("laub", random.uniform(.6, .95), (x + random.uniform(-.5, .5), y + random.uniform(-.5, .5), h + .5 + q * .35),
                     mat("laub%d" % (q % 3), ((.03, .12, .04), (.05, .17, .05), (.09, .16, .03))[q % 3], .9))
        for k, x in enumerate(range(-10, 40, 6)):
            laterne(x, 1.9)
        mond = ball("mond", 1.6, (-17, 9, 11), mat("mondm", (1, .88, .6), .5, 0, 1.1))
        # Igel quert, die Liege bremst
        ig = empty("igel", (8.4, -2.4, 0))
        ball("igelk", .13, (0, 0, .11), mat("igelm", (.16, .09, .05), .9), ig, (.95, 1.3, .85))
        ball("igeln", .07, (0, .16, .08), mat("igelg", (.6, .4, .25), .8), ig, (.8, 1.3, .8))
        ball("igels", .02, (0, .255, .09), BLACK, ig)
        for i in range(70):
            a, b_ = random.uniform(0, math.pi), random.uniform(-1.2, .9)
            o = cyl("st", .012, .11, (0, 0, 0), mat("stachel", (.35, .25, .15), .8), ig, .001)
            n = Vector((math.cos(a) * math.cos(b_), math.sin(b_), math.sin(a) * math.cos(b_) + .1)).normalized()
            o.location = Vector((n.x * .125, n.y * .16 - .02, .11 + n.z * .11))
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = n.to_track_quat("Z", "Y")
        stop = t_line(0) - .1
        los = t_line(1) + 2.0
        key(ig, "location", (4.15, -1.6, 0), 1)
        key(ig, "location", (4.15, 1.9, 0), fr(los + .3))
        drive(L, [(0, -1.4, 0, 0), (stop * .55, .6, 0, 0), (stop, 1.75, 0, 0), (los, 1.75, 0, 0), (DUR, 3.0, 0, 0)])
        for t, a in ((0, 0), (stop - .35, .0), (stop - .05, .035), (stop + .2, -.012), (stop + .4, 0)):
            key(L["body"], "rotation_euler", (0, a, 0), fr(t))
        tueren(L, [(0, 92)], 6)
        # Doener auf dem Bauch
        d = empty("doener", (.02, 0, 1.0), L["body"])
        ball("brot", .13, (0, 0, 0), mat("brot", (.8, .55, .25), .8), d, (1, .55, .7))
        ball("salat", .1, (.0, 0, .06), mat("sal0", (.2, .6, .1)), d, (1, .5, .5))
        a0 = t_line(0)
        pose(K, dict(armL=(.05, -.35, .2), uaL=(.3, -1.5, 0), armR=(-.1, .1, 0)), 1)
        for t, r, u in ((0, (-.1, .1, 0), (0, -.7, 0)), (a0 - .1, (-.1, .1, 0), (0, -.7, 0)), (a0 + .25, (-.5, -1.7, 0), (0, -.5, 0)), (a0 + 1.6, (-.5, -1.6, 0), (0, -.5, 0)), (a0 + 2.1, (-1.2, .1, 0), (0, -.1, 0))):
            pose(K, {"armR": r, "uaR": u}, fr(t))
        gr = [mat("gruen%d" % i, (.86 - .3 * i, .55 + .02 * i, .4 - .1 * i)) for i in range(2)]
        for t, v in ((0, .55), (a0, .45), (a0 + 1.5, .5), (a0 + 1.9, .1), (DUR, .3)):
            lid(K, v, fr(t))
        for t, r in ((0, (.15, .4, 0)), (a0 + 1.6, (.1, .35, 0)), (a0 + 2.2, (-.55, .5, -.6)), (DUR, (-.55, .5, -.6))):
            pose(K, {"head": r}, fr(t))
        z1 = SC["zeilen"][0]["ende"]
        kamera([(0, (6.6, -2.2, .95), (1.6, 0, .85), 30), (stop, (6.2, -2.1, .75), (3.0, -.1, .72), 30), (z1 - .25, (6.0, -2.0, .8), (2.9, -.05, .8), 31),
                (t_line(1) + .1, (4.2, -2.4, 1.2), (1.55, 0, .98), 32), (los, (4.1, -2.5, 1.2), (1.55, 0, .98), 32), (DUR, (5.4, -2.7, 1.2), (2.75, 0, .98), 32)])
        sprechen(K, L["eyes"])

if S == 7:  # Zuhause: Wohnzimmer
    welt((.02, .025, .05), 1)
    mesh("dielen", [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [(0, 1, 2, 3)], mat("dielen", (.32, .17, .08), .45))
    for i in range(-16, 17):
        box("fuge", (10, .012, .002), (0, i * .3, .001), BALKEN)
    tap = mat("tapete", (.10, .24, .25), .9)
    box("w1", (10, .1, 3), (0, 2.6, 1.5), tap)
    box("w2", (.1, 10, 3), (-3.2, 0, 1.5), tap)
    box("leiste", (10, .03, .12), (0, 2.54, .06), WHITE)
    mesh("teppich", [(1.7 * math.cos(a * math.pi / 24), 1.3 * math.sin(a * math.pi / 24), .008) for a in range(48)], [tuple(range(48))], mat("teppich", (.55, .12, .1), 1))
    box("fr", (1.5, .08, 1.5), (1.0, 2.53, 1.7), WHITE)
    box("fg", (1.36, .08, 1.36), (1.0, 2.51, 1.7), mat("nachtfenster", (.05, .09, .22), .2, 0, .8))
    box("fs", (.05, .1, 1.36), (1.0, 2.49, 1.7), WHITE)
    ball("mond", .16, (1.33, 2.46, 2.1), mat("mondm", (1, .88, .6), .5, 0, 1.1), None, (1, .1, 1))
    box("bild", (.95, .05, .7), (-1.3, 2.53, 1.75), mat("messing", (.8, .55, .15), .3, 1), None, .02)
    box("bildi", (.8, .05, .55), (-1.3, 2.515, 1.75), WHITE)
    text("HOME\nSWEET\nLIEGE", .13, (-1.3, 2.48, 1.75), BLACK, depth=.003)
    cyl("lampef", .16, .04, (-2.3, 1.7, .02), M_DARK)
    cyl("lampes", .02, 1.6, (-2.3, 1.7, .8), M_DARK)
    cyl("lampek", .28, .34, (-2.3, 1.7, 1.7), mat("schirm", (1, .6, .25), .8, 0, 1.2), None, .17)
    light("POINT", (-2.3, 1.7, 1.4), 170, (1, .68, .38), .2)
    light("AREA", (2.5, -2.5, 2.8), 190, (.7, .75, 1), 2, rot=(math.radians(40), 0, math.radians(45)))
    box("bettk", (2.0, .1, 1.0), (2.9, 1.9, .5), M_HOLZ)
    cyl("topf", .17, .3, (-2.6, .2, .15), mat("terra", (.55, .22, .1), .8), None, .22)
    for i in range(9):
        a = i * .7
        o = ball("blatt", .3, (-2.6 + .16 * math.cos(a), .2 + .16 * math.sin(a), .62 + .06 * (i % 3)), mat("pflanze", (.05, .28, .09), .6), None, (.12, .35, 1))
        o.rotation_euler = (.55 * math.sin(a + math.pi), .55 * math.cos(a), a)
    L = liege()
    K = figur("Kalle", **KALLE)
    hinlegen(K, L)
    pose(K, dict(armL=(1.1, .25, 0), uaL=(0, -.1, 0), armR=(.0, -.45, -.2), uaR=(-.3, -1.35, 0), beinR=(-.25, -.72, 0), head=(-.3, .3, 0)), 1)
    lid(K, 1, 1)
    drive(L, [(0, -1.3, 0, 0), (1.0, 0, 0, 0), (DUR, 0, 0, 0)])
    # Schnarchen: Brust und Mund im Takt; danach dimmen die Augen
    for k in range(int(DUR / .9) + 2):
        f = fr(k * .9)
        u = k % 2
        key(K["chest"], "scale", (1 + .06 * u, 1 + .03 * u, 1), f)
        key(K["mund"], "scale", (.5, .9, .3 + .9 * u), f)
    # Decke faehrt die Liege nicht aus - aber das Licht geht aus
    for i in range(5):
        z = text("Z", .13 + .05 * i, (0, 0, 0), mat("zzz", (.75, .9, 1), .4, 0, 2.5), rot=(math.pi / 2, 0, .75), depth=.01)
        t0 = 1.2 + i * .75
        key(z, "scale", (0, 0, 0), 1)
        key(z, "scale", (0, 0, 0), fr(t0))
        key(z, "scale", (1, 1, 1), fr(t0 + .3))
        key(z, "location", (-.42, .05, 1.35), fr(t0))
        key(z, "location", (-.05 + .12 * math.sin(i * 2), .1, 2.35), fr(t0 + 2.2))
        key(z, "scale", (0, 0, 0), fr(t0 + 2.4))
    kamera([(0, (2.9, -2.9, 1.65), (-.1, .1, 1.0), 30), (DUR, (2.0, -2.0, 1.55), (-.25, .1, 1.08), 32)])
    sprechen(None, L["eyes"])

if S == 8:  # Abspann
    welt((.012, .02, .05), 1)
    mesh("boden", [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], mat("studio", (.03, .04, .08), .22))
    light("AREA", (2.0, -3.2, 3.6), 420, (1, .9, .8), 2.5, rot=(math.radians(42), 0, math.radians(40)))
    light("AREA", (-2, 3.2, 3), 110, (.35, .6, 1), 3, rot=(math.radians(-48), 0, math.radians(25)))
    L = liege()
    for t, a in ((0, -.95), (DUR, -.35)):
        key(L["root"], "rotation_euler", (0, 0, a), fr(t))
    kamera([(0, (0, -4.3, 1.45), (0, 0, 1.0), 34), (DUR, (0, -3.9, 1.35), (0, 0, 1.0), 34)])
    sprechen(None, L["eyes"])

# ------------------------------------------------------------------ Render
if S != 2:
    verschmelzen()
r = sc.render
r.resolution_x, r.resolution_y = 1080, 1920
r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", 48))
try:
    sc.eevee.use_raytracing = False
    sc.eevee.use_shadows = True
except AttributeError:
    pass
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = SC.get("belichtung", .35)
r.use_motion_blur = False
r.image_settings.file_format = "PNG"
if MODE == "still":
    r.resolution_percentage = 40
    for q in argv[2:]:
        f = max(1, min(N, round(float(q) * N)))
        sc.frame_set(f)
        r.filepath = f"{HERE}/frames/still_s{S}_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    os.makedirs(f"{HERE}/frames/s{S}", exist_ok=True)
    r.use_overwrite = False
    r.filepath = f"{HERE}/frames/s{S}/"
    bpy.ops.render.render(animation=True)
if "speichern" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=f"{HERE}/szene{S}.blend")
