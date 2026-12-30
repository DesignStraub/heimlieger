"""Rendert Seiten-, Front- und Draufsicht plus Perspektive aus den STL-Dateien (docs/images)."""
import bpy, math, os, sys
sys.argv = ["x", "--", "8", "still"]
H = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(H + "/szene.py").read().split("# ================================================================== Szenen")[0].replace("os.path.abspath(__file__)", repr(H + "/szene.py")), "szene", "exec"))
welt((.8, .83, .86), .9)
light("SUN", (0, 0, 5), 2.2, rot=(math.radians(35), math.radians(15), 0))
AUGEN = False
L = liege()
M_HEAD.node_tree.nodes[0]
emit_socket(M_HEAD).default_value = .6
for n in ("AUGE",): pass
r = sc.render; r.engine = "BLENDER_EEVEE"; r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"
r.film_transparent = True
CAM.type = "ORTHO"; CAM.sensor_fit = "HORIZONTAL"; con.up_axis = "UP_Y"
O = H + "/../docs/images/"
for n, c, z, w, x, y in (("seite", (.02, -8, .8), (.02, 0, .8), 2.4, 1440, 1080), ("front", (8, -.03, .8), (0, -.03, .8), 1.1, 660, 1080), ("oben", (.02, -.031, 8), (.02, -.03, 0), 2.4, 1440, 720)):
    cam.location, ziel.location, CAM.ortho_scale = c, z, w
    r.resolution_x, r.resolution_y = x, y; r.filepath = O + "roh_" + n + ".png"; bpy.ops.render.render(write_still=True)
for d_, sg in L["tuer"].values():
    d_.rotation_euler.x = sg * math.radians(90)
cam.location, ziel.location, CAM.ortho_scale = (8, 0, .95), (0, 0, .95), 2.2
r.resolution_x, r.resolution_y = 1320, 1200; r.filepath = O + "roh_offen.png"; bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update()
for q in (False, True):
    p = [o.matrix_world @ v.co for o in COL.objects if o.type == "MESH" and (q or not o.name.startswith("Tuer")) for v in o.data.vertices]
    print("MASSE", "offen" if q else "zu", [(round(min(v[i] for v in p), 3), round(max(v[i] for v in p), 3)) for i in range(3)])
CAM.type = "PERSP"; CAM.lens = 50; cam.location, ziel.location = (3.9, -3.3, 1.9), (.05, 0, .85)
r.resolution_x, r.resolution_y = 1600, 1200; r.filepath = O + "roh_persp.png"; bpy.ops.render.render(write_still=True)
