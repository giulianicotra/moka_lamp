# -*- coding: utf-8 -*-
"""Export STL orientati per la stampa + analisi sbalzi, a partire da moka_lamp.FCStd.
freecad.cmd -c "exec(open('/home/giulia/cad/moka_lamp/scripts/export_stl.py').read())"
"""
import os
import FreeCAD as App
import Part, MeshPart
V = App.Vector
OUT_DIR = os.environ.get("MOKA_DIR", "/home/giulia/cad/moka_lamp")   # cartella del repo
STL_DIR = os.path.join(OUT_DIR, 'stl'); os.makedirs(STL_DIR, exist_ok=True)
doc = App.openDocument(os.path.join(OUT_DIR, 'moka_lamp.FCStd'))

def R(axis, deg): return App.Rotation(V(*axis), deg)
# nome orientamento = quale faccia del pezzo (nel suo sistema locale) va sul piatto
ORIENT = {'-Z sul piatto': R((1, 0, 0), 0), '+Z sul piatto': R((1, 0, 0), 180),
          '+Y sul piatto': R((1, 0, 0), 90), '-Y sul piatto': R((1, 0, 0), -90),
          '+X sul piatto': R((0, 1, 0), -90), '-X sul piatto': R((0, 1, 0), 90)}

def analyse(shape):
    pts, tris = shape.tessellate(0.2)
    zmin = shape.BoundBox.ZMin
    flat = ang = 0.0
    for (i, j, k) in tris:
        a, b, c = pts[i], pts[j], pts[k]
        n = (b - a).cross(c - a); area = n.Length / 2
        if area < 1e-9: continue
        n.normalize()
        if min(a.z, b.z, c.z) <= zmin + 0.3: continue
        if n.z < -0.985: flat += area           # soffitti orizzontali (ponti)
        elif n.z < -0.72: ang += area           # sbalzi inclinati oltre 44 gradi
    return flat, ang

lines = ['== ORIENTAMENTO DI STAMPA (ponti = soffitti orizzontali; sbalzi = facce oltre 44 gradi), mm2']
for o in doc.Objects:
    if o.TypeId != 'Part::Feature' or o.Name.startswith('RIF_'):
        continue
    loc = o.Shape.copy(); loc.Placement = App.Placement()
    loc = loc.copy()
    best = None
    for on, r in ORIENT.items():
        s = loc.copy(); s.transformShape(App.Placement(V(), r).toMatrix())
        flat, ang = analyse(s)
        b = s.BoundBox
        fits = sorted([b.XLength, b.YLength])[1] <= 220 and b.ZLength <= 250
        score = ang * 3 + flat + (0 if fits else 1e9) + 0.05 * b.ZLength
        if best is None or score < best[0]:
            best = (score, on, flat, ang, s)
    _, on, flat, ang, s = best
    s.translate(V(-s.BoundBox.Center.x, -s.BoundBox.Center.y, -s.BoundBox.ZMin))
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.15).write(os.path.join(STL_DIR, o.Name + '.stl'))
    b = s.BoundBox
    lines.append('  %-24s %-14s ponti %5.0f  sbalzi %5.0f  %4.0fx%-4.0fx%4.0f' % (o.Name, on, flat, ang, b.XLength, b.YLength, b.ZLength))
txt = '\n'.join(lines); print(txt)
open(os.path.join(OUT_DIR, 'report_stampa.txt'), 'w').write(txt + '\n')
