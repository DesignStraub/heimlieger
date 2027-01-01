"""Bilder zum Heimlieger v2.  Blender -b --factory-startup -P cad/v2/bilder.py -- <bild> [<bild> ...]
Bilder: hero offen heck chassis rontgen seite front oben schritt1 .. schritt12"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

H = Path(__file__).resolve().parent
ZIEL = H.parent.parent / "docs/images/v2"
ZIEL.mkdir(parents=True, exist_ok=True)
WAS = sys.argv[sys.argv.index("--") + 1:]
T = json.loads((H / "teile.json").read_text())
GF = json.loads((H / "daten.json").read_text())["gasfeder"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 48
sc.eevee.use_raytracing = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"


def mat(n, rgb, rough=.5, metal=0, emit=0, alpha=1, coat=0):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    for k, v in {"Base Color": (*rgb, 1), "Roughness": rough, "Metallic": metal, "Alpha": alpha, "Coat Weight": coat}.items():
        b.inputs[k].default_value = v
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


M = {"Alu": mat("Alu", (.62, .64, .66), .35, .9), "Alu_dunkel": mat("Ad", (.05, .055, .06), .45, .3), "Stahl": mat("St", (.06, .065, .07), .4, .5),
     "Guss": mat("Gu", (.3, .31, .33), .5, .8), "Schwarz": mat("Sw", (.02, .02, .022), .5), "Feder": mat("Fe", (.75, .05, .03), .35, .2),
     "Gummi": mat("Gm", (.018, .018, .02), .8), "Felge": mat("Fl", (.5, .52, .55), .3, .9), "Rot": mat("Ro", (.7, .02, .02), .4),
     "Platine": mat("Pl", (.02, .3, .1), .5), "Blau": mat("Bl", (.03, .14, .5), .4), "Holz": mat("Ho", (.62, .42, .22), .6),
     "Polster": mat("Po", (.55, .28, .14), .75), "Weiss": mat("We", (.85, .85, .83), .6), "Gurt": mat("Gt", (.5, .04, .03), .7),
     "Gelb": mat("Ge", (.85, .6, .03), .5), "Lack": mat("La", (.01, .22, .24), .28, .35, coat=.8), "Dibond_dunkel": mat("Dd", (.022, .026, .03), .35, .2, coat=.3),
     "Scheibe": mat("Gl", (.10, .15, .17), .04, 0, 0, .28), "Licht_weiss": mat("Lw", (.9, .95, 1), .3, 0, 2.5), "Licht_rot": mat("Lr", (1, .03, .02), .3, 0, 2),
     "Licht_orange": mat("Lo", (1, .35, .02), .3, 0, .6), "Sensor": mat("Se", (.015, .015, .02), .15)}
GRAU, NEU = mat("Grau", (.55, .57, .6), .7), mat("Neu", (.95, .33, .04), .45)
BLASS = mat("Blass", (.5, .6, .65), .3, 0, 0, .10)
O = {}
for t in T:
    bpy.ops.wm.stl_import(filepath=str(H / "stl" / (t["name"] + ".stl")), global_scale=.001)
    o = bpy.context.object
    o.data.materials.clear()
    o.data.materials.append(M[t["material"]])
    with bpy.context.temp_override(object=o, selected_editable_objects=[o], active_object=o, selected_objects=[o]):
        bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix()
    O[t["name"]] = (o, t)


def tueren(grad):
    for o, t in O.values():
        if t["name"].startswith("Gasfeder_"):
            s = 1 if t["name"].endswith("_L") else -1
            u, ob = (Vector((a[0], s * a[1], a[2])) / 1000 for a in GF)
            p = Matrix.Translation((0, s * .09, 1.155))
            neu = p @ Matrix.Rotation(math.radians(s * grad), 4, "X") @ p.inverted() @ ob
            d0, d1 = ob - u, neu - u
            q = d0.rotation_difference(d1).to_matrix().to_4x4()
            if "basis" not in t:
                t["basis"] = [v.co.copy() for v in o.data.vertices]
            m = Matrix.Translation(u) @ q @ Matrix.Scale(d1.length / d0.length, 4, d0.normalized()) @ Matrix.Translation(-u)
            for v, c in zip(o.data.vertices, t["basis"]):  # Objektmatrizen koennen keine Scherung
                v.co = m @ c
        elif t["gruppe"] == "Tuer" and not t["name"].startswith(("Scharnier", "Gasfederkonsole")):
            s = 1 if t["name"].endswith("_L") else -1
            p = Matrix.Translation((0, s * .09, 1.155))
            o.matrix_world = p @ Matrix.Rotation(math.radians(s * grad), 4, "X") @ p.inverted()


bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
boden = bpy.context.object
boden.data.materials.append(mat("Boden", (.42, .44, .47), .6))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.66, .70, .75, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .7


def flaeche(loc, e, groesse, ziel=(.85, 0, .5), rgb=(1, 1, 1)):
    l = bpy.data.lights.new("L", "AREA")
    l.energy, l.size, l.color = e, groesse, rgb
    o = bpy.data.objects.new("L", l)
    o.location = loc
    o.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)


flaeche((3.5, 3.5, 4.5), 260, 2.5, rgb=(1, .95, .88))
flaeche((3, -4, 3), 130, 3.5, rgb=(.8, .9, 1))
flaeche((-3.5, 1.5, 3.5), 200, 2)
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
sc.collection.objects.link(cam)
sc.camera = cam


def kamera(pos, ziel, brenn=50, ortho=None):
    cam.location = pos
    cam.rotation_euler = (Vector(ziel) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    cam.data.lens = brenn
    if ortho:
        cam.data.ortho_scale = ortho


def zeige(f=lambda t: True, farbe=None):
    for o, t in O.values():
        o.hide_render = not f(t)
        o.data.materials[0] = farbe(t) if farbe else M[t["material"]]


def rendern(name, b=1600, h=1000):
    sc.render.resolution_x, sc.render.resolution_y = b, h
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.render.filepath = str(ZIEL / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)


BAU = ("Rahmen", "Hinterachse", "Vorderachse", "Raeder", "Lenkung", "Bremse", "Elektrik")
SICHT = {2: ((-2.4, 2.0, 1.5), (.25, 0, .25)), 3: ((3.7, 1.9, 1.5), (1.5, 0, .25)), 5: ((2.5, .9, -1.1), (1.5, 0, .2)), 6: ((3.4, -2.6, 2.0), (.95, 0, .2)),
         7: ((1.6, -3.2, 2.6), (.5, 0, .3))}
for n in WAS:
    zeige()
    tueren(0)
    boden.hide_render = n == "schritt5"  # Blick von unten
    if n == "hero":
        kamera((4.9, 3.1, 1.25), (.85, 0, .5), 58)
    elif n == "offen":
        tueren(85)
        kamera((4.3, 3.9, 1.75), (.8, 0, .68), 50)
    elif n == "heck":
        kamera((-3.6, 3.3, 1.7), (.75, 0, .5), 52)
    elif n == "chassis":
        zeige(lambda t: t["gruppe"] in BAU)
        kamera((4.1, 2.9, 2.1), (.82, 0, .22), 55)
    elif n == "rontgen":
        zeige(farbe=lambda t: BLASS if t["gruppe"] in ("Karosserie", "Tuer") else M[t["material"]])
        kamera((3.9, 4.4, 2.0), (.85, 0, .5), 58)
    elif n == "seite":
        kamera((.855, 8, .6), (.855, 0, .6), ortho=2.75)
    elif n == "front":
        kamera((9, 0, .6), (0, 0, .6), ortho=2.75)
    elif n == "oben":
        kamera((.855, 0, 9), (.855, 0.0001, 0), ortho=2.75)
        cam.rotation_euler = (0, 0, 0)
    elif n.startswith("schritt"):
        k = int(n[7:])
        zeige(lambda t: t["schritt"] <= k, lambda t: NEU if t["schritt"] == k else GRAU if t["material"] != "Scheibe" else BLASS)
        if k == 11:
            tueren(85)
            SICHT[11] = ((4.6, 3.7, 2.2), (.8, 0, .68))
        kamera(*SICHT.get(k, ((4.0, 3.2, 2.2), (.85, 0, .42))), 50)
    rendern(n, 1600, 1000)
