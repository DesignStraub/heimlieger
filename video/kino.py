"""Realistische Kinobilder (Cycles). Blender -b --factory-startup -P kino.py -- <1|2|7|8|9> still F... | anim [VON BIS]
Nutzt Kulissen, Liege und Helfer aus szene.py und die Figur aus kalle_real.py."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
_q = open(H + "/szene.py").read().split("# ================================================================== Szenen")[0]
exec(compile(_q.replace("os.path.abspath(__file__)", repr(H + "/szene.py")), "szene", "exec"))
from kalle_real import Kalle
AUGEN = False
WELT = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/studiolights/world/")


# ------------------------------------------------------------------ Materialien
def neu(name):
    m = MATS.get(name) or bpy.data.materials.new(name)
    MATS[name] = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], o.inputs[0])
    return m, nt, b


def rausch(nt, scale, detail=6, art="ShaderNodeTexNoise"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new(art)
    n.inputs["Scale"].default_value = scale
    if "Detail" in n.inputs:
        n.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    return n


def rampe(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for q, (p, c) in zip(e, stops):
        q.position = p
        q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]


def bump(nt, b, src, st, dist, vor=None):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value = st
    n.inputs["Distance"].default_value = dist
    nt.links.new(src, n.inputs["Height"])
    if vor:
        nt.links.new(vor.outputs[0], n.inputs["Normal"])
    nt.links.new(n.outputs[0], b.inputs["Normal"])
    return n


def flaeche(name, c1, c2, scale, rough, b_st=.3, b_d=.004):
    m, nt, b = neu(name)
    n = rausch(nt, scale, 10)
    nt.links.new(rampe(nt, n.outputs[0], [(.3, c1), (.7, c2)]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    n2 = rausch(nt, scale * 14, 8)
    bump(nt, b, n2.outputs[0], b_st, b_d)
    return m


def lack(name, farbe, metall=.55):
    m, nt, b = neu(name)
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Metallic"].default_value = metall
    b.inputs["Roughness"].default_value = .32
    b.inputs["Coat Weight"].default_value = 1
    b.inputs["Coat Roughness"].default_value = .03
    n = rausch(nt, 900, 2, "ShaderNodeTexVoronoi")      # Metallicflitter
    bump(nt, b, n.outputs[0], .06, .0005)
    return m


def leuchte(name, rgb, st):
    m, nt, b = neu(name)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = st
    return m


def glas(name, rgb, alpha=.12, rauh=.0):
    """Duenne getoente Scheibe: durchsichtig plus Spiegelung nach Fresnel."""
    m = MATS.get(name) or bpy.data.materials.new(name)
    MATS[name] = m
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mi = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    t, g, f = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeFresnel")
    t.inputs[0].default_value = (*rgb, 1)
    g.inputs["Roughness"].default_value = rauh
    f.inputs[0].default_value = 1.32
    nt.links.new(f.outputs[0], mi.inputs[0])
    nt.links.new(t.outputs[0], mi.inputs[1])
    nt.links.new(g.outputs[0], mi.inputs[2])
    nt.links.new(mi.outputs[0], o.inputs[0])
    return m


def pflaster_nass():
    m, nt, b = neu("pflaster")
    v = rausch(nt, 9, 0, "ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Randomness"].default_value = .55
    z = rausch(nt, 9, 0, "ShaderNodeTexVoronoi")
    z.inputs["Randomness"].default_value = .55
    form = rampe(nt, v.outputs[0], [(0, 0.0), (.10, .75), (.35, 1.0)])
    fug = rampe(nt, v.outputs[0], [(.02, 0.0), (.07, 1.0)])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(z.outputs["Color"], sep.inputs[0])
    stein = rampe(nt, sep.outputs[0], [(0, (.035, .034, .036)), (.5, (.07, .064, .06)), (1, (.11, .095, .085))])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(fug, mx.inputs["Factor"])
    mx.inputs[6].default_value = (.012, .011, .010, 1)
    nt.links.new(stein, mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    p = rausch(nt, .55, 5)                              # Pfuetzen
    nt.links.new(rampe(nt, p.outputs[0], [(.42, .30), (.56, .05)]), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = .5
    b.inputs["Coat Roughness"].default_value = .04
    f = rausch(nt, 120, 8)
    b1 = bump(nt, b, f.outputs[0], .25, .002)
    b2 = bump(nt, b, form, 1.0, .012, b1)
    return m


def real_liege():
    L = liege()
    lack("lack", (.012, .085, .08))
    glas("glas_auto", (.72, .84, .84))
    for n, a in (("alu", .28), ("dunkel", .4)):
        pass
    m, nt, b = neu("alu")
    b.inputs["Base Color"].default_value = (.55, .57, .6, 1)
    b.inputs["Metallic"].default_value = 1
    b.inputs["Roughness"].default_value = .3
    flaeche("dunkel", (.012, .012, .014), (.025, .025, .028), 60, .45, .2, .001)
    flaeche("reifen", (.010, .010, .011), (.022, .021, .021), 30, .75, .5, .002)
    # Leder: Voronoi-Narbung
    m, nt, b = neu("polster")
    n = rausch(nt, 5, 6)
    nt.links.new(rampe(nt, n.outputs[0], [(.3, (.32, .085, .018)), (.7, (.46, .135, .03))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .42
    v = rausch(nt, 260, 0, "ShaderNodeTexVoronoi")
    bump(nt, b, v.outputs[0], .25, .0012)
    flaeche("kissen", (.55, .52, .47), (.7, .67, .6), 8, .85, .4, .002)
    m, nt, b = neu("holz")
    w = rausch(nt, 5, 6, "ShaderNodeTexWave")
    w.bands_direction = "Y"
    w.inputs["Distortion"].default_value = 5
    nt.links.new(rampe(nt, w.outputs[0], [(.2, (.10, .042, .016)), (.8, (.20, .09, .035))]), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .35
    b.inputs["Coat Weight"].default_value = .4
    leuchte("led", (.15, .8, 1), 4)
    leuchte("scheinwerfer", (1, .93, .8), 14)
    leuchte("ruecklicht", (1, .02, .01), 6)
    lack("notaus", (.6, .008, .008), 0)
    lack("eimer", (.75, .42, .02), 0)
    # Naehte am Polster
    # Innenlicht: warmer Streifen unter dem Dachholm
    li = light("AREA", (-.25, 0, 1.36), 3, (1, .62, .32), .5, rot=(0, math.radians(14), 0), parent=L["body"])
    li.data.shape = "RECTANGLE"
    li.data.size_y = .06
    L["innen"] = li
    k = light("AREA", (-2.4, 1.2, 2.3), 55, (.5, .72, 1), 1.0, parent=L["body"])
    k.rotation_euler = (Vector((0, 0, .9)) - k.location).to_track_quat("-Z", "Y").to_euler()
    k.data.volume_factor = 0
    L["kante"] = k
    # Radlicht: flacher Streifer von der Seite
    q = light("AREA", (1.2, -2.6, .7), 16, (.8, .88, 1), .8, parent=L["body"])
    q.rotation_euler = (Vector((.1, 0, .35)) - q.location).to_track_quat("-Z", "Y").to_euler()
    q.data.volume_factor = 0
    # Gesichtslicht aus dem Bug
    g = light("AREA", (.55, .22, 1.02), 2.0, (1, .78, .58), .25, parent=L["body"])
    g.rotation_euler = (Vector((-.7, 0, 1.2)) - g.location).to_track_quat("-Z", "Y").to_euler()
    for sg in (1, -1):
        light("SPOT", (1.10, sg * .14, .53), 90, (1, .92, .78), .04, rot=(0, math.radians(-80), 0), parent=L["body"], spot=math.radians(44)).data.energy = 45
    return L


def bier(L):
    e = empty("bier", (.12, -.36, .705), L["body"])

    def dreh(name, prof, m):
        n = 48
        v, f = [], []
        for r_, z in prof:
            v += [(r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        for k in range(len(prof) - 1):
            f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
        f += [tuple(range(n - 1, -1, -1)), tuple((len(prof) - 1) * n + i for i in range(n))]
        return smooth(mesh(name, v, f, m, e))
    m, nt, b = neu("bierm")
    b.inputs["Base Color"].default_value = (.55, .20, .012, 1)
    b.inputs["Roughness"].default_value = .12
    lw = nt.nodes.new("ShaderNodeLayerWeight")       # Rand dunkel, Mitte leuchtend
    lw.inputs[0].default_value = .35
    nt.links.new(rampe(nt, lw.outputs["Facing"], [(0, (1, .50, .05)), (.45, (.85, .30, .015)), (1, (.22, .05, .002))]), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .62
    dreh("bierfl", [(.029, .006), (.0318, .05), (.0355, .138)], m)
    glas("glasm", (.97, .98, .97))
    dreh("glas", [(.030, 0), (.033, .05), (.0375, .165)], MATS["glasm"])
    m = flaeche("schaumm", (.80, .74, .62), (.95, .92, .85), 90, .75, .9, .003)
    dreh("schaumk", [(.0357, .139), (.0365, .155), (.0372, .167)] + [(.0372 * math.cos(q * math.pi / 24), .167 + .017 * math.sin(q * math.pi / 24)) for q in range(1, 12)], m)
    rng = random.Random(4)                            # aufsteigende Kohlensaeure
    for i in range(70):
        a, z = rng.uniform(0, 6.28), rng.uniform(.03, .135)
        r_ = .0296 + (z / .138) * .0060
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=rng.uniform(.0003, .0008))
        o = bpy.context.object
        o.location = (r_ * math.cos(a), r_ * math.sin(a), z)
        smooth(link(o, m, e))
    m, nt, b = neu("tropfen")
    b.inputs["Base Color"].default_value = (.75, .5, .25, 1)
    b.inputs["Roughness"].default_value = .03
    b.inputs["Coat Weight"].default_value = 1
    for i in range(260):       # Kondenstropfen
        a, z = random.uniform(0, 6.28), random.uniform(.02, .155)
        r_ = .0305 + (z / .165) * .0068
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=random.uniform(.0005, .0014))
        o = bpy.context.object
        o.location = (r_ * math.cos(a), r_ * math.sin(a), z)
        smooth(link(o, m, e))


def altstadt():
    """Fachwerkgasse mit realistischen Oberflaechen, Lichterkette und Nebel."""
    strasse(-26, 34, False)
    i, x = 0, -26
    while x < 34:
        w = (5, 4.4, 5.6)[i % 3]
        haus(x + w / 2, 1, w, 5.2 + .5 * (i % 3), i)
        haus(x + w / 2 - .8, -1, w, 5.6 - .4 * (i % 3), i + 2)
        x += w + .02
        i += 1
    for k, x in enumerate(range(-22, 34, 7)):
        laterne(x, 3.3 if k % 2 else -3.3)
    for x in range(-24, 34, 5):          # Lichterketten quer ueber die Gasse
        for q in range(13):
            t = q / 12
            ball("birne", .045, (x + .6 * t, -4.4 + 8.8 * t, 4.6 - 1.1 * math.sin(math.pi * t)), mat("birne", (1, .6, .25), .4, 0, 12))
    for o in COL.objects:
        if o.type == "LIGHT":
            o.data.energy = 55
    verschmelzen()
    pflaster_nass()
    for i in range(5):
        c = PUTZ[i].node_tree.nodes[0]
    for i, c in enumerate(((.42, .36, .27), (.36, .22, .14), (.34, .35, .31), (.40, .30, .17), (.28, .19, .17))):
        flaeche("putz%d" % i, tuple(q * .75 for q in c), c, 1.6, .9, .7, .012)
    flaeche("balken", (.02, .011, .007), (.05, .027, .015), 4, .8, .8, .01)
    flaeche("dach", (.05, .018, .012), (.11, .04, .026), 3, .8, .9, .03)
    m, nt, b = neu("fenster")
    b.inputs["Base Color"].default_value = (.02, .02, .02, 1)
    n = rausch(nt, 1.3, 3)
    nt.links.new(rampe(nt, n.outputs[0], [(.3, (.9, .34, .08)), (.7, (1, .62, .26))]), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .8
    b.inputs["Roughness"].default_value = .1
    glas_ = neu("fenster_dunkel")[2]
    glas_.inputs["Base Color"].default_value = (.01, .013, .02, 1)
    glas_.inputs["Roughness"].default_value = .06
    leuchte("lampe", (1, .55, .2), 7)


def nebel(dichte, x0=-28, x1=34):
    m = bpy.data.materials.new("nebel")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, v = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value = dichte
    v.inputs["Anisotropy"].default_value = .55
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    b = box("NEBEL", (x1 - x0, 9.0, 7), ((x0 + x1) / 2, 0, 3.4), m)
    b.keyframe_insert("location", frame=1)     # nicht mit verschmelzen
    return b


def hdri(name, st, dreh=0, tint=None):
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    t, mp, tc = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexCoord")
    t.image = bpy.data.images.load(WELT + name + ".exr")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(dreh))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = st


SCHNITTE = []


def einstellung(t0, t1, a, b, blende=2.0, fokus=None, folge=None):
    """Eine Kameraeinstellung von t0 bis t1; a, b = (kamera, ziel, brennweite). folge(t) -> Versatz."""
    f0, f1 = round(fr(t0)), max(round(fr(t0)) + 1, round(fr(t1)) - 1)
    SCHNITTE.append(f0)
    for f in range(f0, f1 + 1):
        q = (f - f0) / max(1, f1 - f0)
        q = q * q * (3 - 2 * q) * .5 + q * .5
        off = folge((f - 1) / FPS) if folge else Vector()
        wx = Vector((math.sin(f * .21) + .5 * math.sin(f * .47), math.cos(f * .17), math.sin(f * .29))) * .0025   # Handkamera
        c = Vector(a[0]).lerp(Vector(b[0]), q) + off
        z = Vector(a[1]).lerp(Vector(b[1]), q) + off
        cam.location = c + wx
        ziel.location = z
        CAM.lens = a[2] + (b[2] - a[2]) * q
        fo = Vector(fokus) + off if fokus else z
        CAM.dof.focus_distance = max(.05, (fo - cam.location).dot((z - cam.location).normalized()))
        CAM.dof.aperture_fstop = blende
        cam.keyframe_insert("location", frame=f)
        ziel.keyframe_insert("location", frame=f)
        CAM.keyframe_insert("lens", frame=f)
        CAM.dof.keyframe_insert("focus_distance", frame=f)
        CAM.dof.keyframe_insert("aperture_fstop", frame=f)


CAM.dof.use_dof = True
CAM.clip_start = .02
Z = SC["zeilen"]


def x_von(L):
    dat = {}

    def f(t):
        k = round(fr(t))
        if k not in dat:
            sc.frame_set(k)
            dat[k] = L["root"].matrix_world.translation.copy()
        return dat[k]
    return f


def ki_licht(L):
    """Lichtband und Scheinwerfer pulsieren mit der KI-Stimme."""
    for n, base in (("led", 4), ("scheinwerfer", 14)):
        e = emit_socket(MATS[n])
        e.default_value = base
        e.keyframe_insert("default_value", frame=1)
        for z in Z:
            if z["rolle"] == "KI":
                for i, h in enumerate(z["huelle"]):
                    e.default_value = base * (.55 + 1.5 * h)
                    e.keyframe_insert("default_value", frame=round(fr(z["start"])) + i)
                e.default_value = base
                e.keyframe_insert("default_value", frame=round(fr(z["start"])) + len(z["huelle"]) + 2)


def nacht():
    hdri("night", .05)
    altstadt()
    light("AREA", (6, 4, 9), 260, (.45, .6, 1), 4, rot=(math.radians(-25), math.radians(35), 0))


BEL = 0.6
if S == 1:
    nacht()
    nebel(.012)
    L = real_liege()
    c = Z[1]["start"] - .35
    K = Kalle()
    m_, nt_, b_ = neu("brglas")
    b_.inputs["Base Color"].default_value = (.004, .004, .005, 1)
    b_.inputs["Roughness"].default_value = .04
    K.brille(m_, lack("gestell", (.01, .01, .01), 0), L["body"])
    for o in K.objs:
        if o.parent is None:
            o.parent = L["body"]
    drive(L, [(0, -10.5, 0, 0), (c, -3.2, 0, 0), (DUR, .4, 0, 0)], .0015)
    pos = x_von(L)
    for i, h in enumerate(Z[1]["huelle"]):
        K.key("mouth-open", .05 + .55 * h, round(fr(Z[1]["start"])) + i)
    K.key("mouth-open", 0, round(fr(Z[1]["start"])) - 1)
    K.key("mouth-open", 0, round(fr(Z[1]["ende"])) + 2)
    K.key("mouth-corner-puller", .55, 1)
    einstellung(0, c, ((.6, -1.15, .34), (-6.0, -.1, 1.05), 40), ((.2, -1.3, .38), (-3.3, 0, .95), 44), 1.8, None)
    f_ = lambda t: pos(t)
    einstellung(c, DUR, ((.30, -.16, 1.13), (-.74, .0, 1.19), 44), ((.24, -.14, 1.13), (-.74, .0, 1.19), 47), 5.0, (-.62, 0, 1.2), f_)
    L["innen"].data.energy = 3

if S == 2:
    nacht()
    nebel(.012)
    L = real_liege()
    bier(L)
    m = SC["marken"] + [DUR]
    L["root"].location = (0, 0, 0)
    for tag, s in L["steer"].items():
        for t, a in ((0, 0), (.35, 0), (1.3, math.pi / 2)):
            key(s, "rotation_euler", (0, 0, a), fr(t))
        key(s, "rotation_euler", (0, 0, math.pi / 2), fr(m[2] - .3))
        key(s, "rotation_euler", (0, 0, 0), fr(m[2] - .2))
    t2, t3 = m[2] - .12, m[4] - .45
    tueren(L, [(0, 0), (t2 + .12, 0), (t2 + 1.05, 90), (DUR, 90)])
    # umlaufender Lichtpunkt am Lidar
    ld = empty("ld", (-.5, 0, 1.575), L["body"])
    for q in range(3):
        a = q * 2 * math.pi / 3
        box("ldp", (.004, .03, .05), (.0525 * math.cos(a), .0525 * math.sin(a), 0), leuchte("lidarled", (1, .02, .01), 2.5), ld).rotation_euler.z = a
    for f, a in ((1, 0), (N, DUR * 5)):
        key(ld, "rotation_euler", a, f, 2)
    for o in (ld,):
        ac = o.animation_data.action
    ki_licht(L)
    light("AREA", (-2.6, 1.6, 1.6), 120, (.5, .75, 1), 1.2, rot=(math.radians(-70), math.radians(-50), 0))
    light("AREA", (1.6, -2.4, 1.3), 24, (1, .75, .5), .8, rot=(math.radians(65), 0, math.radians(35)))
    einstellung(0, m[1] - .1, ((1.75, -1.35, .20), (.70, -.40, .20), 55), ((1.60, -1.42, .24), (.70, -.40, .20), 60), 2.8, (.68, -.40, .2))
    einstellung(m[1] - .1, t2, ((.28, -.62, 1.62), (-.48, 0, 1.56), 80), ((.24, -.70, 1.64), (-.48, 0, 1.56), 80), 2.8, (-.46, -.04, 1.57))
    einstellung(t2, t3, ((3.5, -1.5, .55), (.05, 0, 1.0), 40), ((3.1, -1.25, .60), (.05, 0, 1.0), 40), 2.8, (.3, -.2, .9))
    einstellung(t3, DUR, ((.70, -.92, .95), (.10, -.33, .82), 70), ((.56, -.80, .92), (.12, -.35, .815), 82), 2.8, (.13, -.375, .82))

if S == 9:
    nacht()
    nebel(.012)
    L = real_liege()
    K = Kalle()
    for o in K.objs:
        if o.parent is None:
            o.parent = L["body"]
    K.key("eye-left-closure", .55, 1)
    K.key("eye-right-closure", .55, 1)
    K.key("mouth-corner-puller", .8, 1)
    drive(L, [(0, -9, 0, 0), (DUR, 1.2, 0, 0)], .002)
    pos = x_von(L)
    c = 1.7
    einstellung(0, c, ((1.5, -2.9, .55), (.05, 0, .92), 42), ((.7, -3.0, .60), (0, 0, .92), 42), 2.0, (0, -.3, .95), pos)
    q0 = pos(c).copy()
    einstellung(c, DUR, ((-4.6, .55, .30), (1.0, 0, .85), 40), ((-4.6, .55, .30), (3.0, 0, .85), 44), 2.0, None, lambda t: Vector((q0.x + 2.2, 0, 0)))
    L["innen"].data.energy = 3.5
    BEL = 1.4

if S == 7:
    hdri("sunrise", .55, 60)
    altstadt()
    emit_socket(MATS["fenster"]).default_value = .5
    nebel(.008)
    L = real_liege()
    K = Kalle()
    K.liegen(True)
    for o in K.objs:
        if o.parent is None:
            o.parent = L["body"]
    for n in ("eye-left-closure", "eye-right-closure"):
        K.key(n, 1.0, 1)
    k = 0
    while k * .9 < DUR + 1:
        K.key("mouth-open", .18 + .32 * (k % 2), fr(k * .9))
        k += 1
    K.atmen(fr, DUR)
    drive(L, [(0, -1.8, 0, 0), (1.0, 0, 0, 0), (DUR, 0, 0, 0)], .001)
    a = Z[0]["ende"] + .25
    b = Z[1]["start"] - .35
    zu = Z[1]["ende"] + .15
    tueren(L, [(0, 0), (1.1, 0), (2.1, 90), (zu, 90), (zu + 1.0, 0), (DUR, 0)])
    ki_licht(L)
    light("SUN", (0, 0, 9), 1.6, (1, .62, .36), rot=(math.radians(60), 0, math.radians(75)))
    light("AREA", (1.5, -3, 2.2), 45, (1, .8, .62), 2, rot=(math.radians(60), 0, math.radians(25)))
    einstellung(0, a, ((3.4, -2.7, .85), (.12, 0, .95), 35), ((2.9, -2.55, .95), (.10, 0, .98), 35), 2.4, (0, -.2, .9))
    einstellung(a, b, ((.25, -.85, 1.32), (-.70, 0, 1.16), 62), ((.18, -.82, 1.32), (-.70, 0, 1.16), 66), 2.4, (-.64, -.05, 1.18))
    einstellung(b, DUR, ((3.1, -1.9, .75), (.10, 0, .95), 36), ((3.4, -2.0, .75), (.10, 0, .95), 36), 2.4, (.2, -.2, .9))

if S == 8:
    hdri("studio", .05, 120)
    m, nt, b = neu("studio")
    n = rausch(nt, 1.1, 6)
    b.inputs["Base Color"].default_value = (.012, .013, .016, 1)
    nt.links.new(rampe(nt, n.outputs[0], [(.4, .22), (.6, .05)]), b.inputs["Roughness"])
    mesh("boden", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], MATS["studio"])
    L = real_liege()
    bier(L)
    L["root"].rotation_euler.z = math.radians(-52)
    tueren(L, [(0, 0), (.5, 0), (2.0, 90), (DUR, 90)])
    ki_licht(L)
    for x, e, c, w in ((-1.6, 260, (1, .45, .18), .25), (1.6, 260, (.3, .65, 1), .25)):
        q = light("AREA", (x * 1.6, 2.2, 2.6), e, c, w, rot=(math.radians(-55), math.radians(-35 if x < 0 else 35), 0))
        q.data.shape = "RECTANGLE"
        q.data.size_y = 3
    q = light("AREA", (0, -.4, 3.6), 130, (1, .96, .9), .35)
    q.data.shape = "RECTANGLE"
    q.data.size_y = 3.2
    light("AREA", (.5, -4, 1.6), 40, (1, .9, .8), 2, rot=(math.radians(75), 0, 0))
    einstellung(0, DUR, ((.5, -4.5, .62), (0, 0, .92), 40), ((-.25, -4.2, .72), (0, 0, .92), 40), 4.0, (.25, -.6, .8))
    BEL = 1.0

# ------------------------------------------------------------------ Render
r = sc.render
r.resolution_x, r.resolution_y = 1080, 1920
r.engine = "CYCLES" if os.environ.get("MASCHINE", "EEVEE") == "CYCLES" else "BLENDER_EEVEE"
ee = sc.eevee
ee.taa_render_samples = int(os.environ.get("SAMPLES", 64))
ee.use_raytracing = True
ee.ray_tracing_options.resolution_scale = os.environ.get("RT", "2")
ee.ray_tracing_options.use_denoise = True
ee.volumetric_tile_size = "8"
ee.volumetric_samples = 64
ee.use_volumetric_shadows = True
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "METAL"
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "METAL"
cy = sc.cycles
cy.device = "GPU"
cy.samples = int(os.environ.get("SAMPLES", 64))
cy.use_adaptive_sampling = True
cy.adaptive_threshold = .04
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.denoising_use_gpu = True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 8, 2, 3, 8, 0, 12
cy.sample_clamp_indirect = 4
cy.caustics_reflective = cy.caustics_refractive = False
cy.use_light_tree = True
r.use_persistent_data = True
r.use_motion_blur = True
r.motion_blur_shutter = .4
r.motion_blur_position = "START"
# Am Ende jeder Einstellung haelt die Kamera, sonst verwischt der Schnitt
enden = {f - 1 for f in SCHNITTE}
for o in (cam, ziel, CAM):
    ad = o.animation_data
    if ad and ad.action:
        for la in ad.action.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "CONSTANT" if round(kp.co.x) in enden else "LINEAR"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = BEL
r.image_settings.file_format = "PNG"
# Fahrbewegungen linear, damit Raeder und Kamera nicht zittern
if MODE == "still":
    r.resolution_percentage = int(os.environ.get("PROZENT", 50))
    import time
    for q in argv[2:]:
        f = max(1, min(N, round(float(q) * N)))
        sc.frame_set(f)
        t0 = time.time()
        r.filepath = f"{HERE}/frames/kino_s{S}_{f:04d}{os.environ.get('MASCHINE', '')}.png"
        bpy.ops.render.render(write_still=True)
        print("DAUER", r.engine, S, f, round(time.time() - t0, 1))
else:
    os.makedirs(f"{HERE}/frames/s{S}", exist_ok=True)
    r.use_overwrite = False
    r.filepath = f"{HERE}/frames/s{S}/"
    if len(argv) > 3:
        sc.frame_start, sc.frame_end = int(argv[2]), int(argv[3])
    bpy.ops.render.render(animation=True)
