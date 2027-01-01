"""Bewegliche Figur fuer Short 3: Posen aus Huefte, Fuss- und Handzielen, dazwischen weich ueberblendet.
Blickrichtung bei yaw 0 ist +x, links ist +y."""
import math, os, sys
import bpy
from mathutils import Matrix, Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kalle_real as kr

KOERPER = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))    # Ruhelage schaut nach -y; liefert (vorn, links, oben)
HAND = dict(haengen=((.06, .25, -.10), (.06, -.25, -.10)), bauch=((.19, .05, .17), (.19, -.05, .20)), hoch=((.10, .42, 1.02), (.10, -.42, 1.02)),
            knie=((.42, .20, .10), (.42, -.20, .10)), stuetz=((.02, .34, .02), (.02, -.34, .02)), neben=((.34, .33, .06), (.34, -.33, .06)), huefte=((.05, .26, .12), (.05, -.26, .12)))


def kurve(tasten, f):
    """Weiche Kurve durch (Bild, Werte) ohne Ueberschwingen (PCHIP)."""
    if f <= tasten[0][0]:
        return list(tasten[0][1])
    if f >= tasten[-1][0]:
        return list(tasten[-1][1])
    i = max(k for k in range(len(tasten) - 1) if tasten[k][0] <= f)
    out = []
    for c in range(len(tasten[0][1])):
        d = [(tasten[k + 1][1][c] - tasten[k][1][c]) / (tasten[k + 1][0] - tasten[k][0]) for k in range(len(tasten) - 1)]
        def m(k):
            if k == 0 or k == len(tasten) - 1 or d[k - 1] * d[k] <= 0:
                return 0.
            return 2 * d[k - 1] * d[k] / (d[k - 1] + d[k])
        h = tasten[i + 1][0] - tasten[i][0]
        t = (f - tasten[i][0]) / h
        a, b = tasten[i][1][c], tasten[i + 1][1][c]
        out.append((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * h * m(i) + (-2 * t ** 3 + 3 * t * t) * b + (t ** 3 - t * t) * h * m(i + 1))
    return out


def knick(a, z, l1, l2, hin):
    """Zweigelenk: Richtung oberes und unteres Glied von a nach z, Gelenk zeigt nach hin."""
    d = z - a
    L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .999)
    n = d.normalized()
    q = hin - n * hin.dot(n)
    q = q.normalized() if q.length > 1e-5 else Vector((0, 0, 1))
    c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    k = a + n * (l1 * c) + q * (l1 * math.sqrt(max(0, 1 - c * c)))
    return (k - a).normalized(), (a + n * L - k).normalized()


class Figur(kr.Kalle):
    def liegen(self, schlaf=False):
        pass

    def __init__(self, anzug="male_elegantsuit01"):
        kr.ANZUG = anzug
        super().__init__()
        self.rig.matrix_world = Matrix()
        self.rig.rotation_mode = "QUATERNION"
        self.B = [b for b in self.rig.data.bones]
        self.R = {b.name: b.matrix_local.copy() for b in self.B}
        self.hm = (self.R["upperleg01.L"].translation + self.R["upperleg01.R"].translation) / 2
        L = lambda a, b: (self.R[a].translation - self.R[b].translation).length
        self.ob, self.un = L("upperleg01.L", "lowerleg01.L"), L("lowerleg01.L", "foot.L")
        self.oa, self.ua = L("upperarm01.L", "lowerarm01.L"), L("lowerarm01.L", "wrist.L")
        self.stand = self.hm.z - self.R["foot.L"].translation.z
        self.knoechel = self.R["foot.L"].translation.z
        for pb in self.pb:
            pb.rotation_mode = "QUATERNION"
        self.koepfe = {}

    def pose(self, p):
        """p: dict mit Listen. Liefert Weltmatrix des Gestells und lokale Drehungen."""
        yaw, nick, rund, kopfn, kopfy, auf = p["haltung"]           # Grad: Blickrichtung, Becken zurueck, Ruecken rund, Kopf vor, Kopf links, Fingerbeugung
        K = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(-nick), 3, "Y")     # Koerper -> Welt
        W = K @ KOERPER
        ro = W.to_4x4()
        ro.translation = Vector(p["huefte"]) - W @ self.hm
        inv = W.inverted()
        M, bas = {}, {}
        quer = Vector((1, 0, 0))                                    # Querachse im Gestell, + = nach vorn beugen (siehe unten)
        ziel = {}
        ohr = {}

        def setz(n, rot):
            m = M[n]
            t = m.translation.copy()
            m = (rot.to_matrix() @ m.to_3x3()).to_4x4()
            m.translation = t
            M[n] = m
        for b in self.B:
            n = b.name
            rel = self.R[b.parent.name].inverted() @ self.R[n] if b.parent else self.R[n]
            vor = (M[b.parent.name] if b.parent else Matrix()) @ rel
            M[n] = vor.copy()
            s = n[-1] if n.endswith((".L", ".R")) else ""
            i = 0 if s == "L" else 1
            if n.startswith("spine"):
                setz(n, Quaternion(quer, math.radians(rund / 5)))
            elif n in ("neck01", "neck02", "neck03", "head"):
                setz(n, Quaternion(quer, math.radians(kopfn / 4)))
                setz(n, Quaternion((M["spine01"].to_3x3() @ self.R["spine01"].to_3x3().inverted()) @ Vector((0, 0, 1)), math.radians(kopfy / 4)))
            elif n.startswith("upperleg01"):
                a = ro @ M[n].translation
                ziel["bein" + s] = knick(a, Vector(p["fuss"][3 * i:3 * i + 3]), self.ob, self.un, Vector(p["knie"][3 * i:3 * i + 3]))
            elif n.startswith("clavicle"):
                h = p["hand"][3 * i + 2]
                setz(n, Quaternion((0, 1, 0), math.radians((-1 if s == "L" else 1) * 22 * max(0, min(1, (h - .5) / .5)))))
            elif n.startswith("upperarm01"):
                # Handziel in Koerperachsen ab Huefte, folgt dem Oberkoerper
                T = M["spine01"].to_3x3() @ self.R["spine01"].to_3x3().inverted()
                v = Vector(p["hand"][3 * i:3 * i + 3])
                r = lambda q: Vector((q[1], -q[0], q[2]))
                brust0, brust = self.R["spine01"].translation, M["spine01"].translation
                z = brust + T @ (self.hm + r(v) - brust0)
                ziel["arm" + s] = knick(M[n].translation, z, self.oa, self.ua, T @ r(Vector(p["ellbogen"][3 * i:3 * i + 3])))
            d = None
            if n.startswith("upperleg"):
                d = inv @ ziel["bein" + s][0]
            elif n.startswith("lowerleg"):
                d = inv @ ziel["bein" + s][1]
            elif n.startswith("foot"):
                q = Vector(p["zeh"][3 * i:3 * i + 3]).normalized()
                r0 = self.R[n].to_3x3().col[1]
                neig = math.atan2(-r0.z, math.hypot(r0.x, r0.y))     # Fussknochen faellt zur Zehe hin ab
                d = inv @ (q * math.cos(neig) + (Vector((0, 0, -1)) if abs(q.z) < .5 else (K @ Vector((1, 0, 0)))) * math.sin(neig))
            elif n.startswith("upperarm"):
                d = ziel["arm" + s][0]
            elif n.startswith("lowerarm"):
                d = ziel["arm" + s][1]
            elif n.startswith("wrist"):
                d = ziel["arm" + s][1]
            if d is not None:
                setz(n, M[n].to_3x3().col[1].normalized().rotation_difference(d.normalized()))
            if n.startswith("finger") and not n.startswith("finger1"):
                x = M[n].to_3x3().col[0].normalized()
                setz(n, Quaternion(x, math.radians(auf)))
            bas[n] = (vor.inverted() @ M[n]).to_quaternion()
        self.M = M
        self.W = ro
        return ro, bas

    def spiele(self, tasten, N, versatz=None):
        """tasten: [(Bild, pose)]; versatz(f): Mitfahren im Auto."""
        ks = ("huefte", "haltung", "fuss", "knie", "zeh", "hand", "ellbogen")
        alt = {}
        for f in range(0, N + 2):
            p = {k: kurve([(t, q[k]) for t, q in tasten], f) for k in ks}
            ro, bas = self.pose(p)
            if versatz:
                ro = Matrix.Translation(versatz(f)) @ ro
            self.koepfe[f] = ro @ self.M["head"] @ self.R["head"].inverted()
            l, q, _ = ro.decompose()
            if "rig" in alt and alt["rig"].dot(q) < 0:
                q.negate()
            alt["rig"] = q
            self.rig.location, self.rig.rotation_quaternion = l, q
            self.rig.keyframe_insert("location", frame=f)
            self.rig.keyframe_insert("rotation_quaternion", frame=f)
            for n, q in bas.items():
                if abs(q.w) > .999999 and n not in alt:
                    continue
                if n in alt and alt[n].dot(q) < 0:
                    q.negate()
                alt[n] = q
                self.pb[n].rotation_quaternion = q
                self.pb[n].keyframe_insert("rotation_quaternion", frame=f)


def P(huefte, yaw=0, nick=0, rund=0, kopfn=0, kopfy=0, fuss=None, knie=None, zeh=None, hand="haengen", ellbogen=None, finger=14):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    w = lambda v: (c * v[0] - s * v[1], s * v[0] + c * v[1], v[2])
    h = HAND[hand] if isinstance(hand, str) else hand
    fl = lambda a: [x for q in a for x in q]
    return dict(huefte=list(huefte), haltung=[yaw, nick, rund, kopfn, kopfy, finger], fuss=fl(fuss), knie=fl(knie or (w((1, .12, 0)), w((1, -.12, 0)))),
                zeh=fl(zeh or (w((1, .22, 0)), w((1, -.22, 0)))), hand=fl(h), ellbogen=fl(ellbogen or ((-.8, .6, -.2), (-.8, -.6, -.2))))


def brille(ziel_mat):
    """Pixel-Sonnenbrille aus Wuerfeln, in Ruhekoordinaten des Kopfes vor den Augen."""
    zeilen = ["################", ".######..######.", ".##o###..##o###.", "..#o##....#o##..", "...##......##..."]
    v, f, mi = [], [], []
    g = .0125
    def q(x0, x1, y0, y1, z0, z1, m):
        k = len(v)
        v.extend([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        f.extend(tuple(k + j for j in t) for t in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
        mi.extend([m] * 6)
    for r, z in enumerate(zeilen):
        for c, t in enumerate(z):
            if t != ".":
                q((c - 8) * g, (c - 7) * g, -.012, 0, -(r + 1) * g, -r * g, 1 if t == "o" else 0)
    for s in (-1, 1):
        q(min(s * .100, s * .0875), max(s * .100, s * .0875), 0, .12, -g, 0, 0)
    me = bpy.data.meshes.new("pixelbrille")
    me.from_pydata(v, [], f)
    for m in ziel_mat:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new("pixelbrille", me)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    return o
