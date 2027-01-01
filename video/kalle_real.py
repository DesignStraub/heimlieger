"""Realistischer Kalle (frei erfundene Figur) aus MPFB/MakeHuman, CC0-Daten, gepost auf der Liege."""
import math, os
import bpy
from mathutils import Matrix, Quaternion, Vector

DATA = os.path.expanduser("~/Library/Application Support/Blender/5.1/extensions/.user/blender_org/mpfb/data/")

ANZUG = "male_casualsuit03"


def upd():
    bpy.context.view_layer.update()


class Kalle:
    TU = Vector((-.807, 0, .59))   # entlang der Lehne nach oben
    TN = Vector((.59, 0, .807))    # Lehnennormale

    def __init__(self):
        bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.mpfb")
        import bl_ext.blender_org.mpfb as mp
        from bl_ext.blender_org.mpfb.services.humanservice import HumanService as H
        from bl_ext.blender_org.mpfb.services.targetservice import TargetService as TS
        vor = set(bpy.data.objects)
        m = TS.get_default_macro_info_dict()
        m.update(gender=1.0, age=.55, height=.52, proportions=.6, muscle=.5, weight=.62)
        m["race"] = {"asian": 0.0, "caucasian": 1.0, "african": 0.0}
        self.h = h = H.create_human(scale=.1, macro_detail_dict=m)
        ex = os.path.dirname(mp.__file__) + "/data/targets/expression/units/caucasian/"
        for n in ("eye-left-closure", "eye-right-closure", "mouth-open", "mouth-corner-puller", "eyebrows-left-up", "eyebrows-right-up"):
            TS.load_target(h, ex + n + ".target.gz", weight=0.0, name=n)
        self.rig = H.add_builtin_rig(h, "default")
        H.set_character_skin(DATA + "skins/young_caucasian_male/young_caucasian_male.mhmat", h, skin_type="ENHANCED_SSS")
        for typ, art in (("eyes/high-poly/high-poly", "Eyes"), ("hair/short02/short02", "Hair"), (f"clothes/{ANZUG}/{ANZUG}", "Clothes"),
                         ("clothes/shoes01/shoes01", "Clothes"), ("eyebrows/eyebrow010/eyebrow010", "Eyebrows"), ("teeth/teeth_base/teeth_base", "Teeth")):
            H.add_mhclo_asset(DATA + typ + ".mhclo", h, asset_type=art, subdiv_levels=1, material_type="MAKESKIN")
        self.objs = [o for o in bpy.data.objects if o not in vor]
        self.sk = {k.name: k for k in h.data.shape_keys.key_blocks}
        R = Matrix((Vector((0, 1, 0)), -self.TN, self.TU)).transposed()
        self.rig.matrix_world = R.to_4x4()
        upd()
        self.pb = self.rig.pose.bones
        self.liegen()
        for _ in range(2):   # Huefte auf das Polster setzen
            hp = (self.w("upperleg01.L") + self.w("upperleg01.R")) / 2
            self.rig.location += Vector((-.135, 0, .725)) - hp
            upd()

    def w(self, n):
        return self.rig.matrix_world @ self.pb[n].head

    def aim(self, n, d):
        pb = self.pb[n]
        d = (self.rig.matrix_world.to_3x3().inverted() @ Vector(d)).normalized()
        M = pb.matrix.copy()
        m3 = M.to_3x3()
        N = (m3.col[1].normalized().rotation_difference(d).to_matrix() @ m3).to_4x4()
        N.translation = M.translation
        pb.matrix = N
        upd()

    def twist(self, n, g):
        pb = self.pb[n]
        M = pb.matrix.copy()
        m3 = M.to_3x3()
        N = (Quaternion(m3.col[1].normalized(), math.radians(g)).to_matrix() @ m3).to_4x4()
        N.translation = M.translation
        pb.matrix = N
        upd()

    def bend(self, n, g):
        pb = self.pb[n]
        M = pb.matrix.copy()
        m3 = M.to_3x3()
        N = (Quaternion(m3.col[0].normalized(), math.radians(g)).to_matrix() @ m3).to_4x4()
        N.translation = M.translation
        pb.matrix = N
        upd()

    def glied(self, ns, d):
        for n in ns:
            self.aim(n, d)

    def liegen(self, schlaf=False):
        for s, y in (("L", 1), ("R", -1)):
            self.glied((f"upperleg01.{s}", f"upperleg02.{s}"), (.985, .10 * y, .115))
            self.glied((f"lowerleg01.{s}", f"lowerleg02.{s}"), (.985, .07 * y, -.115))
            self.aim(f"foot.{s}", (.30, .30 * y, .95))
            for f in range(2, 6):
                for k, a in ((1, 14), (2, 20), (3, 14)):
                    self.bend(f"finger{f}-{k}.{s}", a)
        # linker Arm auf der Armlehne, rechte Hand auf dem Bauch
        self.glied(("upperarm01.L", "upperarm02.L"), (.42, .42, -.72))
        self.glied(("lowerarm01.L", "lowerarm02.L"), (.98, .06, -.06))
        self.aim("wrist.L", (.98, .0, -.12))
        self.glied(("upperarm01.R", "upperarm02.R"), (.50, -.34, -.62))
        self.glied(("lowerarm01.R", "lowerarm02.R"), (.62, .70, .10))
        self.aim("wrist.R", (.45, .85, -.12))
        k = (-.62, -.42, .70) if schlaf else (-.30, -.06, .95)
        for n in ("neck01", "neck02", "neck03", "head"):
            self.aim(n, k)
        if schlaf:
            self.twist("head", 22)

    def key(self, n, v, f):
        self.sk[n].value = v
        self.sk[n].keyframe_insert("value", frame=f)

    def atmen(self, fr, dauer, takt=1.8):
        pb = self.pb["spine02"] if "spine02" in self.pb else self.pb["spine01"]
        t = 0
        i = 0
        while t < dauer + takt:
            pb.scale = (1 + .018 * (i % 2),) * 3
            pb.keyframe_insert("scale", frame=fr(t))
            t += takt / 2
            i += 1

    def brille(self, m_glas, m_gestell, eltern):
        """Sonnenbrille, ausgerichtet an den Augaepfeln."""
        upd()
        au = next(o for o in self.objs if "high-poly" in o.name)
        ev = au.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        co = [au.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        ym = sum(c.y for c in co) / len(co)
        l = [c for c in co if c.y > ym]
        r = [c for c in co if c.y <= ym]
        ml, mr = sum(l, Vector()) / len(l), sum(r, Vector()) / len(r)
        seit = (ml - mr).normalized()
        hoch = (self.pb["head"].matrix.to_3x3().col[1]).copy()
        hoch = (self.rig.matrix_world.to_3x3() @ hoch).normalized()
        vorn = seit.cross(hoch).normalized()
        hoch = vorn.cross(seit).normalized()
        M = Matrix((vorn, seit, hoch)).transposed().to_4x4()
        M.translation = (ml + mr) / 2
        e = bpy.data.objects.new("BRILLE", None)
        bpy.context.scene.collection.objects.link(e)
        e.matrix_world = M
        d = (ml - mr).length / 2

        def teil(pts, dicke, m, rund=.004):
            me = bpy.data.meshes.new("b")
            n = len(pts)
            me.from_pydata([p for p in pts], [], [tuple(range(n))])
            o = bpy.data.objects.new("b", me)
            bpy.context.scene.collection.objects.link(o)
            o.data.materials.append(m)
            so = o.modifiers.new("s", "SOLIDIFY")
            so.thickness = dicke
            be = o.modifiers.new("b", "BEVEL")
            be.width = dicke * .35
            be.segments = 2
            o.parent = e
            return o
        x0 = .026
        for s in (1, -1):
            c = s * d
            def ring(f):
                p = []
                for i in range(40):
                    a = 2 * math.pi * i / 40
                    y = .0235 * f * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))
                    z = .0185 * f * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) - .003
                    p.append((x0 - 6.0 * (abs(c + y) ** 2) , c + y, z + (.004 if z > 0 else 0)))
                return p
            teil(ring(1.0), .0022, m_glas)
            for q, r_ in enumerate(ring(1.06)):
                pass
            cu = bpy.data.curves.new("r", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = .0021
            sp = cu.splines.new("POLY")
            pts = ring(1.04)
            sp.points.add(len(pts) - 1)
            for q, p_ in zip(sp.points, pts):
                q.co = (*p_, 1)
            sp.use_cyclic_u = True
            o = bpy.data.objects.new("r", cu)
            bpy.context.scene.collection.objects.link(o)
            cu.materials.append(m_gestell)
            o.parent = e
            # Buegel
            cu = bpy.data.curves.new("b", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = .0021
            sp = cu.splines.new("POLY")
            y1 = s * (d + .025)
            sp.points.add(2)
            for q, p_ in zip(sp.points, ((x0 - 6 * y1 * y1, y1, .008), (-.02, s * .0755, .008), (-.095, s * .079, .000))):
                q.co = (*p_, 1)
            o = bpy.data.objects.new("bg", cu)
            bpy.context.scene.collection.objects.link(o)
            cu.materials.append(m_gestell)
            o.parent = e
        cu = bpy.data.curves.new("steg", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = .0021
        sp = cu.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co, sp.points[1].co = (x0, d - .0235, .005, 1), (x0, -d + .0235, .005, 1)
        o = bpy.data.objects.new("st", cu)
        bpy.context.scene.collection.objects.link(o)
        cu.materials.append(m_gestell)
        o.parent = e
        upd()
        mw = e.matrix_world.copy()
        e.parent = eltern
        e.matrix_parent_inverse = Matrix()
        e.matrix_basis = mw     # Liege steht beim Aufbau im Ursprung
        return e
