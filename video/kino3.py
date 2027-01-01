"""Short 3: Feierabend. Einsteigen, schlafen, Ente, aussteigen.  Blender -b --factory-startup -P kino3.py -- <A..H> still .5 [..] | anim [von bis]
Strasse und Auto kommen aus kino2.py, die bewegte Figur aus figur.py."""
import bpy, math, os, random, sys, time
V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
BILDER3 = dict(A=36, B=36, C=84, D=36, E=48, F=72, G=72, H=96)      # 20 s, 12 Bilder je Schlag
q_ = open(V + "/kino2.py").read()
q_ = q_[:q_.index("\nstrasse()\nSTADTLICHT")]
q_ = q_.replace(q_[q_.index("BILDER = dict("):q_.index("N = BILDER[S]")], "BILDER = BILDER3\n")
q_ = q_.replace("for s in (1, -1):\n        b, x, k = Bau()", "for s in (1,):\n        b, x, k = Bau()")      # Haeuser nur gegenueber, damit die Sonne reinkommt
exec(compile(q_, "kino2.py", "exec"))
import figur as FG
P = FG.P
random.seed({"G": 31, "H": 31}.get(S, 17))


def asphalt():
    m, nt, b = neu("asphalt")
    k, p = rausch(nt, 170, 3), rausch(nt, .5, 5)
    nt.links.new(rampe(nt, k.outputs[0], [(.3, (.055, .055, .058)), (.72, (.17, .165, .16))]), b.inputs["Base Color"])
    nt.links.new(rampe(nt, p.outputs[0], [(.4, .55), (.6, .85)]), b.inputs["Roughness"])
    bump(nt, b, k.outputs[0], .6, .008)
    return m


strasse(-50, 50)
for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(o)
def farbe(n, c):
    MATS[n].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
for n, c in dict(p0=(.62, .36, .20), p1=(.45, .55, .60), p2=(.66, .50, .26), p3=(.55, .24, .18), bord=(.42, .41, .39), platte=(.33, .31, .29), strich=(.8, .8, .78), fdunkel=(.05, .08, .11), rahmen=(.55, .53, .50)).items():
    farbe(n, c)
b_ = MATS["platte"].node_tree.nodes["Principled BSDF"]
b_.inputs["Roughness"].default_value = .7
MATS["lkopf"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .5

# Himmel und Abendsonne
nt = w.node_tree
for l in list(nt.links):
    nt.links.remove(l)
sky, out = nt.nodes.new("ShaderNodeTexSky"), next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc, sky.sun_elevation, sky.sun_rotation = False, math.radians(24), math.radians(140)
bg.inputs[1].default_value = .16
nt.links.new(sky.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], out.inputs[0])
so = bpy.data.lights.new("SONNE", "SUN")
so.energy, so.color, so.angle = 4.2, (1, .78, .52), math.radians(1.2)
so = haenge(bpy.data.objects.new("SONNE", so))
so.rotation_euler = Vector((-.55, .72, -.42)).to_track_quat("-Z", "Y").to_euler()


def baum(x, y, h, me=[]):
    if not me:
        v, f, r = [], [], random.Random(3)
        zen = [(r.gauss(0, .55), r.gauss(0, .55), r.uniform(-.5, .9), r.uniform(.55, .95)) for _ in range(11)]
        for _ in range(9000):
            cx, cy, cz, rr = r.choice(zen)
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * rr * r.uniform(.72, 1.0)
            c = Vector((cx, cy, cz)) + d
            a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * .055
            b_ = a.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized() * .035
            k = len(v)
            v += [c - a, c + b_, c + a, c - b_]
            f.append((k, k + 1, k + 2, k + 3))
        m_, n_, b2 = neu("laub")
        n_.links.new(rampe(n_, rausch(n_, 1.6).outputs[0], [(.35, (.05, .12, .015)), (.65, (.20, .27, .03))]), b2.inputs["Base Color"])
        b2.inputs["Roughness"].default_value = .55
        o = netz("laub", v, f, m_)
        me.append(o.data)
        bpy.data.objects.remove(o)
        stoff("rinde", (.10, .065, .04), .9)
    o = haenge(bpy.data.objects.new("laub", me[0]))
    o.location, o.scale, o.rotation_euler = (x, y, h), (1.15, 1.15, 1.0), (0, 0, x)
    bpy.ops.mesh.primitive_cylinder_add(radius=.11, depth=h, vertices=14, location=(x, y, h / 2))
    st = haenge(bpy.context.object, MATS["rinde"])
    o.visible_shadow = st.visible_shadow = y > 0      # Baeume hinter der Kamera werfen keinen Schatten


for i in range(-5, 6):
    baum(i * 8.5 + 3.5, 4.5, 3.3)
    baum(i * 7.5 + 1.0, -9.8, 3.4 + .3 * (i % 2))
Y0 = -3.05
GW = .12                                         # Gehweghoehe
BEL = .55
rel = lambda x, v: (lambda f: (x(f) + v[0], Y0 + v[1], v[2]))
fest = lambda *v: (lambda f: v)


def ente(h, name):
    """Badeente, Blick nach +x, Hoehe h. Liefert Leerobjekt am Boden."""
    wz = leer(name)
    if "egelb" not in MATS:
        stoff("egelb", (1.0, .55, .012), .28, 0, .6), stoff("eorange", (1, .17, .01), .3, 0, .5), stoff("eschwarz", (.005, .005, .006), .08), stoff("eweiss", (.9, .9, .9), .3)
    mb = bpy.data.metaballs.new("ente")
    mb.resolution = mb.render_resolution = .035
    mb.threshold = .3
    for (x, y, z), (a, b_, c) in (((0, 0, .30), (.52, .40, .31)), ((-.34, 0, .44), (.24, .20, .15)), ((-.47, 0, .54), (.13, .13, .10)), ((.20, 0, .44), (.28, .27, .24)), ((.24, 0, .76), (.285, .27, .27)),
                                  ((-.04, .31, .36), (.30, .11, .17)), ((-.04, -.31, .36), (.30, .11, .17))):
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius = (x, y, z), 1.28
        e.size_x, e.size_y, e.size_z = a, b_, c
    o = haenge(bpy.data.objects.new("ente", mb))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    z0, z1 = min(v.co.z for v in me.vertices), max(v.co.z for v in me.vertices)
    vorn = max(v.co.x for v in me.vertices if v.co.z > .7)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.clear()
    o = haenge(bpy.data.objects.new("ente", me), MATS["egelb"], wz)
    def kugel(c, s, m):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, location=c)
        k = bpy.context.object
        k.scale = s
        bpy.ops.object.shade_smooth()
        haenge(k, MATS[m], wz)
    kugel((vorn + .05, 0, .745), (.15, .135, .030), "eorange")
    kugel((vorn + .03, 0, .705), (.12, .11, .026), "eorange")
    for s in (1, -1):
        kugel((vorn - .055, s * .125, .85), (.035, .035, .05), "eschwarz")
        kugel((vorn - .026, s * .132, .872), (.011, .011, .014), "eweiss")
    sk = h / (z1 - z0)
    wz.scale = (sk,) * 3
    wz["z0"], wz["vorn"] = -z0 * sk, vorn
    return wz


def watschel(e, weg, y=None):
    """weg(f) -> (x, y, yaw)"""
    for f in range(0, N + 2):
        x, yy, g = weg(f)
        x1, y1, _ = weg(f + 1)
        v = min(1, math.hypot(x1 - x, y1 - yy) * 40)
        ph = f * .78 + e.scale.x * 9
        e.rotation_mode = "XYZ"
        taste(e, "location", (x, yy, e["z0"] + .045 * e.scale.x * abs(math.sin(ph)) * v), f)
        taste(e, "rotation_euler", (.16 * math.sin(ph) * v, 0, g + .10 * math.cos(ph) * v), f)


def durchsicht(A):
    for n in A["M"]["Scheibe"].node_tree.nodes:
        if n.type == "FRESNEL":
            n.inputs[0].default_value = 1.22
        if n.type == "BSDF_TRANSPARENT":
            n.inputs[0].default_value = (.90, .94, .95, 1)


def nicken(A, g):
    for f in range(0, N + 2):
        taste(A["wz"], "rotation_euler", (0, math.radians(g(f)), 0), f)


K = None
def kalle(tasten, versatz=None, wo=(0, Y0, 0)):
    global K
    K = FG.Figur("male_elegantsuit01")
    FK = K.knoechel
    K.spiele(tasten, N, versatz or (lambda f: wo))
    for n in ("eye-left-closure", "eye-right-closure", "mouth-open", "mouth-corner-puller", "eyebrows-left-up", "eyebrows-right-up"):
        K.key(n, 0, 0)
    return K


def mimik(n, *tv):
    for f, v in tv:
        for m in (("eye-left-closure", "eye-right-closure") if n == "augen" else ("eyebrows-left-up", "eyebrows-right-up") if n == "brauen" else (n,)):
            K.key(m, v, f)


ZK, ZS = .0722, .8668                 # Knoechelhoehe, Huefte ueber Knoechel
def stehen(x, y, yaw, z=GW, breit=.11, h=-.008, **k):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return P((x, y, z + ZK + ZS + h), yaw=yaw, fuss=((x - s * breit, y + c * breit, z + ZK), (x + s * breit, y - c * breit, z + ZK)), **k)


LIEGT = P((.575, 0, .515), nick=50, kopfn=12, fuss=((1.40, .07, .47), (1.40, -.07, .47)), knie=((0, .1, 1), (0, -.1, 1)), zeh=((.40, .14, .90), (.40, -.14, .90)), hand="bauch")
SITZF = ((1.03, -.86, GW + ZK), (.81, -.86, GW + ZK))
SCHOSS = ((.24, .10, .16), (.22, -.16, .16))      # Haende auf dem Schoss: vorn laeuft die Scheibe bis an die Schulter
ENG = ((-.5, .15, -.8), (-.5, -.15, -.8))
EIN = [(0, stehen(.72, -1.02, -90, rund=8, kopfn=6)),
       (12, P((.72, -.66, .84), yaw=-90, nick=-22, rund=22, kopfn=-12, fuss=((.83, -1.0, GW + ZK), (.61, -1.0, GW + ZK)), hand="knie")),
       (20, P((.63, -.36, .60), yaw=-94, nick=-8, rund=24, kopfn=-6, fuss=((.83, -.95, GW + ZK), (.61, -.95, GW + ZK)), hand=SCHOSS, ellbogen=ENG)),
       (26, P((.58, -.31, .60), yaw=-92, nick=10, rund=24, kopfn=12, fuss=((.84, -.92, GW + ZK), (.61, -.94, GW + ZK)), hand=SCHOSS, ellbogen=ENG)),
       (36, P((.55, -.22, .58), yaw=-62, nick=42, rund=26, kopfn=18, fuss=((.95, -.56, .60), (.74, -.82, .46)), knie=((.5, -.3, .9), (.4, -.6, .8)), zeh=((.7, -.6, .3), (.5, -.8, .2)), hand=SCHOSS, ellbogen=ENG)),
       (45, P((.56, -.08, .56), yaw=-20, nick=54, rund=24, kopfn=20, fuss=((1.16, .02, .60), (1.02, -.26, .62)), knie=((.2, .1, 1), (.2, -.2, 1)), zeh=((.6, .1, .7), (.7, -.3, .6)), hand=SCHOSS, ellbogen=ENG)),
       (55, P((.58, 0, .53), nick=50, rund=6, kopfn=14, fuss=((1.39, .07, .48), (1.34, -.07, .50)), knie=((0, .1, 1), (0, -.1, 1)), zeh=((.40, .14, .90), (.40, -.14, .90)), hand=SCHOSS, ellbogen=ENG)),
       (64, LIEGT)]


def pixel(tropf, p=None):
    o = FG.brille((stoff("pxs", (.004, .004, .005), .3), stoff("pxw", (.9, .9, .92), .3)))
    for f in range(0, N + 2):
        M = K.koepfe[f] @ Matrix.Translation((0, -.186, 1.640 + tropf(f)))
        o.location, o.rotation_quaternion, _ = M.decompose()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
    return o


if S == "A":       # Feierabend: Kalle ist fertig
    haltestelle(-5.3)
    kalle([(0, stehen(0, -4.15, -14, rund=14, kopfn=12)), (9, stehen(0, -4.15, -14, rund=17, kopfn=14)), (21, stehen(0, -4.15, -14, h=-.03, rund=27, kopfn=20, nick=-4)),
           (25, stehen(0, -4.15, -14, h=-.02, rund=24, kopfn=15, nick=-4)), (36, stehen(0, -4.15, -14, h=-.025, rund=26, kopfn=18, nick=-4))], wo=(0, 0, 0))
    mimik("augen", (0, .35), (12, .5), (20, .8), (36, .8))
    mimik("mouth-open", (0, .1), (12, .1), (20, .5), (36, .4))
    kamera(lambda f: (3.3 - .5 * weich(f / 36), -5.0, 1.12), lambda f: (0, -4.12, 1.42 - .05 * weich((f - 8) / 14)), lambda f: 48 + 14 * weich((f - 20) / 5), 2.0, fest(.05, -4.15, 1.5), .006)
if S == "B":       # Bett rauscht an
    A = auto(tr=False)
    durchsicht(A)
    x = lambda f: -15 * (1 - min(1, f / 21)) ** 1.75
    fahre(A, x, Y0)
    nicken(A, lambda f: 2.6 * weich((f - 9) / 8) * (1 - weich((f - 20) / 4)) - 1.1 * math.sin(max(0, f - 23) * .7) * math.exp(-max(0, f - 23) * .28) * (f > 23))
    tueren(A, lambda f: 85 * weich((f - 22) / 14))
    kalle([(0, stehen(1.75, -1.22, -20, rund=36, kopfn=26)), (8, stehen(1.75, -1.22, -20, rund=34, kopfn=22)), (17, stehen(1.75, -1.22, -10, rund=4, kopfn=0, kopfy=62)), (36, stehen(1.75, -1.22, -5, rund=3, kopfn=-2, kopfy=66))])
    mimik("augen", (0, .7), (9, .7), (13, 0), (36, 0))
    mimik("brauen", (0, 0), (12, 0), (16, 1), (36, 1))
    mimik("mouth-open", (0, .2), (12, .2), (18, .7), (36, .5))
    kamera(misch((5.3, Y0 - 1.75, .75), (4.9, Y0 - 1.75, .80)), fest(1.2, Y0 - .55, .92), lambda f: 36, 3.5, lambda f: (1.9, Y0 - .8, .9), .006)
if S == "C":       # Einsteigen
    A = auto(tr=False)
    fahre(A, lambda f: 0, Y0)
    tueren(A, lambda f: 85)
    t0 = 7
    kalle([(0, EIN[0][1])] + [(t0 + t, p) for t, p in EIN] + [(t0 + 67, {**LIEGT, "huefte": [.575, 0, .500]}), (t0 + 71, LIEGT), (84, LIEGT)])
    mimik("augen", (0, .3), (40, .3), (68, .3), (74, 1), (84, 1))
    mimik("mouth-corner-puller", (0, 0), (60, 0), (72, 1), (84, 1))
    kamera(misch((2.25, Y0 - 3.7, 1.30), (1.75, Y0 - 3.0, 1.22)), misch((.80, Y0 - .5, .90), (.62, Y0 - .1, .80)), lambda f: 31, 5.6, lambda f: (.8, Y0 - .75 + .6 * weich((f - 10) / 30), .9), .004)
if S == "D":       # Sonnenbrille faellt ins Gesicht
    A = auto(tr=False)
    fahre(A, lambda f: 0, Y0)
    tueren(A, lambda f: 85)
    A["O"]["Gasfeder_R"][0].hide_render = A["O"]["Gasfederkonsole_R"][0].hide_render = True
    a, b_ = {**LIEGT, "haltung": [0, 50, 0, 12, -28, 14]}, {**LIEGT, "haltung": [0, 50, 0, 2, -34, 14]}
    kalle([(0, a), (16, a), (19, b_), (36, b_)])
    mimik("augen", (0, .9), (36, .9))
    mimik("mouth-corner-puller", (0, .8), (17, .8), (20, 1.3), (36, 1.3))
    pixel(lambda f: .55 * max(0, 1 - f / 16) ** .8)
    kopf = K.koepfe[20] @ Vector((0, -.1, 1.66))
    licht("AREA", kopf + Vector((1.3, -1.1, .9)), 26, (1, .86, .70), .7, kopf)
    kamera(misch(kopf + Vector((1.05, -1.02, .20)), kopf + Vector((1.0, -.98, .18))), lambda f: kopf + Vector((0, 0, .01)), lambda f: 50 + 42 * weich((f - 16) / 4), 2.8, lambda f: kopf, .003)
if S == "E":       # Fahrt: er schlaeft
    A = auto(tr=False)
    durchsicht(A)
    x = lambda f: -14 + f * 5.2 / FPS
    fahre(A, x, Y0)
    tf = []
    for f in range(0, 50, 6):
        q = (f // 6) % 2
        tf.append((f, {**LIEGT, "huefte": [.64, 0, .520 + .006 * q], "haltung": [0, 50, 0, 4 + 5 * q, -46 - 5 * q, 14]}))
    kalle(tf, lambda f: (x(f), Y0, 0))
    mimik("augen", (0, 1), (48, 1))
    mimik("mouth-open", (0, .25), (12, .9), (24, .25), (36, .9), (48, .25))
    kamera(lambda f: (x(f) + 3.2 - .3 * f / N, Y0 - 3.0, 1.30), lambda f: (x(f) + .42, Y0 - .1, .86), lambda f: 60, 2.8, rel(x, (.1, -.1, 1.0)), .007)
if S == "F":       # Enten kreuzen, Auto haelt
    A = auto(tr=False)
    durchsicht(A)
    x = lambda f: -6.5 * (1 - min(1, f / 25)) ** 1.8
    fahre(A, x, Y0)
    nicken(A, lambda f: 2.4 * weich((f - 10) / 8) * (1 - weich((f - 24) / 4)) - .9 * math.sin(max(0, f - 27) * .7) * math.exp(-max(0, f - 27) * .28) * (f > 27))
    kalle([(0, {**LIEGT, "haltung": [0, 50, 0, 6, -40, 14]}), (80, {**LIEGT, "haltung": [0, 50, 0, 6, -40, 14]})], lambda f: (x(f), Y0, 0))
    mimik("augen", (0, 1)), mimik("mouth-open", (0, .8))
    def weg(d, tempo=.052, halt=True):
        def g(f):
            h = (min(f, 40) + max(0, f - 56)) if halt else f       # Chefin bleibt stehen und schaut ins Auto
            dr = weich((f - 38) / 5) * (1 - weich((f - 54) / 5)) if halt else 0
            return 3.05 + .03 * math.sin(d * 3), Y0 + 1.95 + d - tempo * h, -math.pi / 2 + dr * .80
        return g
    watschel(ente(.74, "CHEFIN"), weg(0))
    for i in range(3):
        watschel(ente(.30 - .03 * i, f"KUEKEN{i}"), (lambda i: lambda f: (3.05 + .05 * (-1) ** i, max(weg(.85 + .42 * i, .052, False)(f)[1], weg(.62 + .36 * i)(f)[1]), -math.pi / 2))(i))
    kamera(misch((6.5, Y0 - 2.5, .55), (6.1, Y0 - 2.4, .58)), fest(2.65, Y0 + .22, .74), lambda f: 42, 5.0, fest(2.9, Y0 - .1, .6), .005)
if S == "G":       # Aussteigen
    A = auto(tr=False)
    fahre(A, lambda f: 0, Y0)
    tueren(A, lambda f: 85)
    wach = {**LIEGT, "haltung": [0, 50, 0, 20, -20, 14]}
    t1 = 66
    rueck = [(t1 - round(t * .84), p) for t, p in reversed(EIN)]
    rueck[-1] = (t1, stehen(.70, -1.02, -90, rund=-4, kopfn=-4, hand="huefte"))
    kalle([(0, LIEGT), (7, wach)] + rueck[1:])
    mimik("augen", (0, 1), (3, 1), (7, 0), (72, 0))
    mimik("brauen", (0, 0), (4, 0), (8, 1), (20, .3), (72, .3))
    mimik("mouth-corner-puller", (0, .2), (40, .4), (60, 1), (72, 1))
    kamera(misch((1.75, Y0 - 3.1, 1.12), (2.3, Y0 - 3.7, 1.28)), misch((.55, Y0 - .1, .82), (.85, Y0 - .6, .98)), lambda f: 31, 5.6, lambda f: (.7, Y0 - .1 - .7 * weich((f - 25) / 30), .9), .004)
if S == "H":       # Ausgeruht, dann klaut die Ente das Bett
    A = auto(tr=False)
    durchsicht(A)
    x = lambda f: .0042 * max(0, f - 52) ** 2
    fahre(A, x, Y0)
    nicken(A, lambda f: -1.3 * weich((f - 52) / 6) * (1 - weich((f - 80) / 14)))
    tueren(A, lambda f: 85 * (1 - weich((f - 30) / 16)))
    e = ente(.58, "CHEFIN")
    e.parent = A["wz"]
    e.location, e.rotation_euler = (.50, 0, .53), (0, math.radians(-22), math.radians(-14))
    br = FG.brille((stoff("pxs", (.004, .004, .005), .3), stoff("pxw", (.9, .9, .92), .3)))
    br.parent = e
    br.rotation_mode = "XYZ"
    br.location, br.rotation_euler, br.scale = (e["vorn"] + .020, 0, .885), (0, 0, math.pi / 2), (1.9, 1.5, 1.9)
    X, Y = 1.72, -1.35
    auf = stehen(X, Y, -84, rund=-10, kopfn=-12, hand="hoch", breit=.16)
    kalle([(0, stehen(X, Y, -84, rund=4, hand="huefte", breit=.16)), (10, auf), (34, auf), (44, stehen(X, Y, -84, hand="huefte", breit=.16)), (54, stehen(X, Y, -80, hand="huefte", breit=.16, kopfy=10)),
           (62, stehen(X, Y, -72, kopfy=66, breit=.16)), (72, stehen(X, Y, -55, kopfy=62, breit=.16)), (84, stehen(X, Y, -30, rund=10, kopfy=25, kopfn=6, breit=.16)), (98, stehen(X, Y, -25, rund=14, kopfy=22, kopfn=8, breit=.16))])
    mimik("mouth-corner-puller", (0, 1), (54, 1), (62, 0), (96, 0))
    mimik("mouth-open", (0, .2), (10, .6), (34, .3), (56, .1), (64, .9), (96, .7))
    mimik("brauen", (0, .3), (56, .3), (64, 1), (96, 1))
    kamera(misch((1.5, Y0 - 5.2, 1.05), (1.75, Y0 - 5.4, 1.10)), misch((1.12, Y0 - .4, 1.08), (1.45, Y0 - .4, 1.10)), lambda f: 40, 5.6, fest(1.3, Y0 - .9, 1), .004)

# ---------------------------------------------------------------- Pruefen: PRUEF=von,bis,schritt zaehlt Durchdringungen Figur/Auto statt zu rendern
if os.environ.get("PRUEF"):
    from mathutils.bvhtree import BVHTree
    def baum(o, dg):
        e = o.evaluated_get(dg); me = e.to_mesh(); W_ = e.matrix_world
        t = BVHTree.FromPolygons([W_ @ v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
        c = [W_ @ f.center for f in me.polygons]
        e.to_mesh_clear(); return t, c
    leute = [o for o in K.rig.children_recursive if o.type == "MESH" and not o.hide_render]
    autot = [(n, o) for n, v in A["O"].items() for o in (v if isinstance(v, (list, tuple)) else [v]) if getattr(o, "type", "") == "MESH" and not o.hide_render]
    for f in range(*map(int, os.environ["PRUEF"].split(","))):
        bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); z = {}
        L_ = [baum(o, dg) for o in leute]
        for n, o in autot:
            t, _ = baum(o, dg)
            tr = [c[i] for b, c in L_ for i in {i for i, _j in b.overlap(t)}]
            if tr:
                q = sum(tr, Vector()) / len(tr) if "Vector" in globals() else tr[0]
                z[n] = (len(tr), round(q.x, 2), round(q.y - Y0, 2), round(q.z, 2))
        print("PRUEF", f, z, flush=True)
    sys.exit()

# ---------------------------------------------------------------- Rendern
q_ = open(V + "/kino2.py").read()
q_ = q_[q_.index("r = sc.render\n"):].replace("frames/k2_", "frames/k3_").replace('"ZIEL", "k2"', '"ZIEL", "k3"')
q_ = q_.replace('"AgX - Medium High Contrast"', '"AgX - Punchy"')
exec(compile(q_, "kino2.py", "exec"))
