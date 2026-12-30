"""Materialien setzen, Kollisionen und Volumen pruefen, F3D/STEP/STL exportieren. Braucht OUT (Ordner)."""
import json
import os

import adsk.core
import adsk.fusion

design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
os.makedirs(OUT + "/stl", exist_ok=True)
for f in os.listdir(OUT + "/stl"):
    if f.endswith(".stl"):
        os.remove(OUT + "/stl/" + f)

bodies = [(o.component.name, b) for o in root.occurrences for b in o.bRepBodies]

# Aluminium fuer Rohre, Rest wird im Massenbudget gerechnet
alu, info = None, []
for lib in app.materialLibraries:
    for m in lib.materials:
        if "6061" in m.name and ("Alum" in m.name):
            alu = m
            break
    if alu:
        break
ALU = ("Laengs", "Quer", "Traverse", "Stuetze", "Lehnenstuetze", "Pfosten", "Schwinge", "Gabelkopf", "Eimerkonsole")
n = 0
if alu:
    for cn, b in bodies:
        if b.name.startswith(ALU):
            b.nativeObject.material = alu
            n += 1
info.append("%s auf %d Koerper" % (alu.name if alu else "kein Alu gefunden", n))

vol = {}
for cn, b in bodies:
    vol.setdefault(cn, {})[b.name] = round(b.volume, 2)

# Kollisionen (Beruehrflaechen zaehlen nicht)
col = adsk.core.ObjectCollection.create()
for _, b in bodies:
    col.add(b)
ii = design.createInterferenceInput(col)
ii.areCoincidentFacesIncluded = False
res = design.analyzeInterference(ii)
hits = [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume, 2)) for r in res]

bb = root.boundingBox
size = [round(getattr(bb.maxPoint, k) - getattr(bb.minPoint, k), 1) for k in "xyz"]

em = design.exportManager
em.execute(em.createFusionArchiveExportOptions(OUT + "/heimlieger.f3d"))
em.execute(em.createSTEPExportOptions(OUT + "/heimlieger.step"))
for cn, b in bodies:
    o = em.createSTLExportOptions(b, "%s/stl/%s__%s.stl" % (OUT, cn, b.name))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    o.sendToPrintUtility = False
    em.execute(o)
json.dump({"groesse_cm": size, "volumen_cm3": vol, "kollisionen": hits}, open(OUT + "/cad_daten.json", "w"), indent=1)
RESULT = {"material": info, "groesse": size, "kollisionen": hits, "koerper": len(bodies),
          "volumen": {k: round(sum(v.values())) for k, v in vol.items()}}
