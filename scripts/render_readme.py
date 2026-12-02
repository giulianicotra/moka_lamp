# -*- coding: utf-8 -*-
"""Immagini dell'assieme per il README (matplotlib, senza GUI).
freecad.cmd -c "exec(open('/home/giulia/cad/moka_lamp/scripts/render_readme.py').read())"
"""
import os
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import FreeCAD as App

OUT_DIR = os.environ.get("MOKA_DIR", "/home/giulia/cad/moka_lamp")
doc = App.openDocument(os.path.join(OUT_DIR, 'moka_lamp.FCStd'))
ORANGE = (0.9, 0.5, 0.2)
COL = {'Base_Plinto': (0.6, 0.61, 0.63), 'Base_Coperchio': (0.6, 0.61, 0.63), 'Base_Caldaia': (0.78, 0.79, 0.8),
       'Base_SupportoJ1': (0.3, 0.31, 0.34), 'J1_StaffaServo': (0.2, 0.21, 0.24), 'J1_PiattoRotante': (0.9, 0.9, 0.92),
       'J2_GuanciaAnteriore': (0.3, 0.31, 0.34), 'Link1_Anteriore': (0.42, 0.43, 0.47), 'Link2_Anteriore': (0.42, 0.43, 0.47),
       'Polso_Anteriore': (0.25, 0.26, 0.29), 'Testa_Moka': (0.82, 0.83, 0.85), 'Testa_Coperchio': (0.7, 0.71, 0.74),
       'RIF_Lampadina': (1, 1, 0.6), 'RIF_AnelloLED': (0.1, 0.5, 0.15)}
for n in ('J1_AnelloRitenuta', 'J2_GuanciaPosteriore', 'Link1_Posteriore', 'Link2_Posteriore', 'Link2_TappoJ4',
          'Polso_Coperchio', 'Testa_GuanciaPosteriore'):
    COL[n] = ORANGE
for j in range(1, 6):
    COL['RIF_Servo_J%d' % j] = (0.08, 0.08, 0.08)
    COL['RIF_FlangiaMotrice_J%d' % j] = (0.9, 0.1, 0.1)
    COL['RIF_FlangiaFolle_J%d' % j] = (0.1, 0.35, 0.95)

def mesh(names, tol=0.4):
    tris, cols = [], []
    for n in names:
        o = doc.getObject(n)
        pts, fac = o.Shape.tessellate(tol)
        P = np.array([[p.x, p.y, p.z] for p in pts])
        if len(fac) == 0:
            continue
        T = P[np.array(fac)]
        tris.append(T); cols += [COL[n]] * len(T)
    return np.concatenate(tris), np.array(cols)

def render(names, fname, elev, azim, title, size=(8, 9)):
    T, C = mesh(names)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = view + np.array([0.3, -0.4, 0.8]); light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.abs(n @ light)
    fc = np.clip(C * shade[:, None], 0, 1)
    fig = plt.figure(figsize=size, dpi=130)
    ax = fig.add_subplot(projection='3d', computed_zorder=False)
    pc = Poly3DCollection(T, facecolors=fc, edgecolors='none', linewidths=0)
    ax.add_collection3d(pc)
    mn, mx = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    c, r = (mn + mx) / 2, (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    ax.set_title(title, fontsize=12)
    fig.subplots_adjust(0, 0, 1, 0.96)
    path = os.path.join(OUT_DIR, 'docs', fname)
    fig.savefig(path, facecolor='white')
    img = plt.imread(path)                       # ritaglio dei margini bianchi
    m = np.where((img[:, :, :3] < 0.97).any(2))
    y0, y1, x0, x1 = max(m[0].min() - 20, 0), m[0].max() + 20, max(m[1].min() - 20, 0), m[1].max() + 20
    plt.imsave(path, img[y0:y1, x0:x1])
    plt.close(fig)
    print('scritto', fname, len(T), 'triangoli')

parts = [n for n in COL if doc.getObject(n) is not None]
render(parts, 'assieme_iso.png', 20, -60, 'Assieme nella posa di lavoro')
render(parts, 'assieme_lato.png', 5, -90, 'Vista laterale (piano del braccio)')
