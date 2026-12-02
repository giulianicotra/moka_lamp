# -*- coding: utf-8 -*-
"""
Moka Lamp v2 - generatore parametrico dell'assieme (FreeCAD, Part/CSG) + verifiche.
Esecuzione:
  freecad.cmd -c "exec(open('/home/giulia/cad/moka_lamp/scripts/build_moka_lamp.py').read())"
Produce /home/giulia/cad/moka_lamp/moka_lamp.FCStd e report_verifiche.txt

Convenzioni: Z in alto, piano del braccio = XZ, assi J2/J3/J5 paralleli a Y.
Frame "C" del servo STS3215 (dallo STEP): origine sull'asse dell'albero, a meta' tra le flange;
albero = +Y_C (flangia motrice su +Y), corpo verso +X_C, larghezza lungo Z_C.

Architettura v2 (montabile):
- J2, J3: servo nel link FIGLIO (alloggio alla base del link); il genitore ha una forcella
  con guancia anteriore integrata e guancia posteriore removibile. I mozzi delle guance
  entrano nei fori dell'alloggio (cuscinetto a strisciamento in PLA) e si avvitano alle flange.
- J5: servo nel polso (genitore); la testa ha guancia anteriore integrata + posteriore removibile.
- J4: servo assiale in un tubo con tappo frontale removibile; il polso gira nel foro del tappo.
- Ogni alloggio: parte anteriore (pareti + faccia lato flangia) + coperchio posteriore removibile
  con finestra connettori. Servo inserito dal retro, fissato con viti M2 nei suoi fori.
- Connettori sulla faccia posteriore del servo: spine dentro un condotto cavi chiuso sul retro dei link.
"""
import math, os
import FreeCAD as App
import Part

V = App.Vector
OUT_DIR = os.environ.get("MOKA_DIR", "/home/giulia/cad/moka_lamp")   # cartella del repo
SERVO_STEP = os.path.join(OUT_DIR, "ref", "ST3215.step")

# ------------------------------------------------------------------ PARAMETRI
P = dict(
    # posa di visualizzazione (gradi)
    q1=0.0, q2=15.0, q3=60.0, q4=0.0, q5=80.0,
    # base
    plinth_af=150.0, plinth_h=30.0, cover_t=3.0, wall=2.4, plinth_top_t=3.0,
    boiler_af_bot=96.0, boiler_af_top=84.0, boiler_h=65.0, boiler_lip_t=3.0, boiler_lip_hole=64.0,
    # ralla J1 in PLA
    tt_d=88.0, tt_t=4.0, skirt_od=63.5, skirt_id=54.0, ring_od=74.0, ring_t=3.0, axial_play=0.4,
    boss_d=28.0, horn_gap=0.5,
    # braccio
    l1=110.0, l2=110.0, j2_above_tt=23.5,
    cheek_t=4.0, cheek_gap=0.5, cheek_r=14.0,
    bore_r=10.6, hub_r=10.4,
    # testa moka
    head_collar_z=31.0, pot_af_bot=54.0, pot_af_top=66.0, pot_h=55.0, pot_wall=1.6, lid_t=2.0,
    ring_led_od=40.0, ring_led_id=25.0, bulb_d=15.0, bulb_l=35.0, bulb_out=18.0,
    # masse
    pla_rho=1.24e-3, fill=0.6,
)

# quote STS3215 nel frame C (misurate sullo STEP)
S = dict(x0=-10.1, x1=35.1, zr=12.39,
         y_margin=14.2,          # faccia anteriore (bordi con fori M2)
         y_strip=16.9, strip_z=7.0,   # nervatura centrale rialzata
         y_horn_f=18.9, y_horn_r=-18.35, y_rear=-16.3,
         horn_r=9.6, horn_hole_r=7.0,
         conn_x=(19.5, 29.4), conn_z=8.9, conn_y=-18.2,   # cornice connettori (faccia posteriore)
         m2_front=[(8.3, 10.2), (8.3, -10.2), (29.0, 10.2), (29.0, -10.2)],
         m2_rear=[(8.3, 10.2), (8.3, -10.2), (32.8, 10.2), (32.8, -10.2)],
         mass=55.0)

# alloggio servo (frame C)
HX0, HX1, HZ = -14.6, 39.35, 16.4     # ingombro esterno
WF, WR = 20.4, -21.9                  # facce esterne anteriore / posteriore
Y_SPLIT = -16.55                      # piano tra parte anteriore e coperchio posteriore
Y_CAP = 14.45                         # piano del tappo frontale (solo J4)
CORNERS = [(-12.3, 14.5), (-12.3, -14.5), (37.25, 14.5), (37.25, -14.5)]   # viti M2.5 coperchio

PIL3 = 1.25   # foro pilota vite autofilettante M3 (d2.5)
PIL25 = 1.05  # foro pilota vite autofilettante M2.5 (d2.1)

doc = App.newDocument("moka_lamp")

# ------------------------------------------------------------------ helper
def rot(axis, deg):
    return App.Rotation(V(*axis), deg)

def pl(x=0, y=0, z=0, r=None):
    return App.Placement(V(x, y, z), r if r is not None else App.Rotation())

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl_y(r, y0, y1, x=0, z=0):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))

def cyl_z(r, z0, z1, x=0, y=0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))

def xf(shape, plc):
    s = shape.copy()
    s.transformShape(plc.toMatrix())
    return s

def octagon_wire(af, z):
    R = af / 2.0 / math.cos(math.radians(22.5))
    pts = [V(R * math.cos(math.radians(22.5 + 45 * i)), R * math.sin(math.radians(22.5 + 45 * i)), z) for i in range(8)]
    return Part.makePolygon(pts + [pts[0]])

def oct_frustum(af0, af1, z0, z1):
    return Part.makeLoft([octagon_wire(af0, z0), octagon_wire(af1, z1)], True, True)

def stadium_xz(p0, p1, r, y0, y1):
    (xa, za), (xb, zb) = p0, p1
    L = math.hypot(xb - xa, zb - za)
    ang = math.degrees(math.atan2(xb - xa, zb - za))
    b = box(-r, r, y0, y1, 0, L)
    b = xf(b, App.Placement(V(xa, 0, za), rot((0, 1, 0), ang)))
    return cyl_y(r, y0, y1, xa, za).fuse([cyl_y(r, y0, y1, xb, zb), b]).removeSplitter()

def fuse_all(shapes):
    s = shapes[0]
    if len(shapes) > 1:
        s = s.fuse(shapes[1:])
    return s.removeSplitter()

def horn_screws_y(y0, y1, x=0, z=0, recess_y=None, recess_dir=1):
    """4 fori M3 su d14 + centrale, asse Y; recesso per la testa della vite centrale della flangia."""
    hs = [cyl_y(1.7, y0, y1, x + S['horn_hole_r'] * math.cos(a), z + S['horn_hole_r'] * math.sin(a))
          for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
    hs.append(cyl_y(1.7, y0, y1, x, z))
    if recess_y is not None:
        ya, yb = (recess_y, recess_y + 1.6) if recess_dir > 0 else (recess_y - 1.6, recess_y)
        hs.append(cyl_y(3.3, ya, yb, x, z))
    return hs

# ------------------------------------------------------------------ servo (frame C)
SERVO = Part.read(SERVO_STEP)
SERVO.transformShape(App.Matrix(1, 0, 0, 25.5, 0, 1, 0, 9.3, 0, 0, 1, 0, 0, 0, 0, 1))   # -> frame C

def servo_env(with_plugs=True):
    """Inviluppo reale (senza giochi) del servo per le verifiche di interferenza."""
    parts_ = [box(S['x0'], S['x1'], S['y_rear'], S['y_margin'], -S['zr'], S['zr']),
              box(S['x0'], S['x1'], S['y_margin'] - 0.01, S['y_strip'], -S['strip_z'], S['strip_z']),
              cyl_y(S['horn_r'], 14.4, S['y_horn_f']).cut([cyl_y(1.25, 14, 19.5, S['horn_hole_r'] * math.cos(a), S['horn_hole_r'] * math.sin(a)) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]),
              cyl_y(S['horn_r'], S['y_horn_r'], S['y_rear'] + 0.01),
              box(S['conn_x'][0], S['conn_x'][1], S['conn_y'], S['y_rear'] + 0.01, -S['conn_z'], S['conn_z'])]
    if with_plugs:   # due spine 3 poli inserite (ingombro stimato) + uscita cavi
        parts_.append(box(19.8, 29.1, -28.0, S['conn_y'] + 0.01, -8.6, 8.6))
    return fuse_all(parts_)

def servo_pocket():
    return fuse_all([box(-10.35, 35.35, Y_SPLIT, Y_CAP, -12.65, 12.65),
                     box(-10.35, 35.35, 14.0, 17.2, -7.3, 7.3),
                     cyl_y(10.0, 14.0, 19.3),
                     cyl_y(10.0, -19.3, Y_SPLIT + 0.5),
                     box(19.2, 29.7, -18.7, Y_SPLIT + 0.5, -9.2, 9.2)])

def housing_solid(cover_screws=True, cap_screws=False):
    """Alloggio completo (parte anteriore + coperchio) nel frame C."""
    outer = box(HX0, HX1, WR, WF, -HZ, HZ)
    cuts = [servo_pocket(),
            cyl_y(P['bore_r'], 14.0, WF + 1),                 # foro cuscinetto anteriore
            cyl_y(P['bore_r'], WR - 1, Y_SPLIT + 0.5),        # foro cuscinetto posteriore
            box(18.5, 30.5, WR - 1, Y_SPLIT + 0.5, -10, 10)]  # finestra connettori
    for (x, z) in S['m2_front']:      # viti M2 servo -> parete anteriore (testa svasata a filo)
        cuts += [cyl_y(1.2, 13.0, WF + 1, x, z), cyl_y(2.2, WF - 2.0, WF + 1, x, z)]
    for (x, z) in S['m2_rear']:       # viti M2 servo -> coperchio posteriore
        cuts += [cyl_y(1.2, WR - 1, Y_SPLIT + 1, x, z), cyl_y(2.2, WR - 1, WR + 2.0, x, z)]
    for (x, z) in CORNERS:
        if cover_screws:              # M2.5 autofilettanti coperchio -> pareti
            cuts += [cyl_y(PIL25, Y_SPLIT - 0.5, Y_SPLIT + 10, x, z), cyl_y(1.4, WR - 1, Y_SPLIT, x, z),
                     cyl_y(2.3, WR - 1, WR + 2.0, x, z)]
        if cap_screws:                # M2.5 autofilettanti tappo -> pareti
            cuts += [cyl_y(PIL25, Y_CAP - 10, Y_CAP + 0.5, x, z), cyl_y(1.4, Y_CAP, WF + 1, x, z),
                     cyl_y(2.3, WF - 2.0, WF + 1, x, z)]
    return outer.cut(cuts)

def half(shape, y0, y1):
    return shape.common(box(-500, 500, y0, y1, -500, 500))

def cheek_hubs(front=True, x=0, z=0):
    """Mozzi delle guance (frame del giunto, asse Y): entrano nei fori dell'alloggio."""
    if front:
        return cyl_y(P['hub_r'], S['y_horn_f'], WF + P['cheek_gap'], x, z)
    return cyl_y(P['hub_r'], WR - P['cheek_gap'], S['y_horn_r'], x, z)

YF0, YF1 = WF + P['cheek_gap'], WF + P['cheek_gap'] + P['cheek_t']        # guancia anteriore
YR1, YR0 = WR - P['cheek_gap'], WR - P['cheek_gap'] - P['cheek_t']        # guancia posteriore (YR0 < YR1)

# ------------------------------------------------------------------ cinematica
z_plinth_top = P['plinth_h']
z_boiler_top = z_plinth_top + P['boiler_h']
z_tt_top = z_boiler_top + P['tt_t']
zJ2 = z_tt_top + P['j2_above_tt']
d_wrist_plate = 2.0 + 4.0
dJ5 = d_wrist_plate + HZ
hJ4 = P['l2'] - dJ5

def frames(qq):
    F = {}
    F['B'] = App.Placement()
    F['T'] = App.Placement(V(0, 0, 0), rot((0, 0, 1), qq['q1']))
    F['L1'] = F['T'].multiply(pl(0, 0, zJ2)).multiply(pl(r=rot((0, 1, 0), qq['q2'])))
    F['L2'] = F['L1'].multiply(pl(0, 0, P['l1'])).multiply(pl(r=rot((0, 1, 0), qq['q3'])))
    F['W'] = F['L2'].multiply(pl(0, 0, hJ4)).multiply(pl(r=rot((0, 0, 1), qq['q4'])))
    F['H'] = F['W'].multiply(pl(0, 0, dJ5)).multiply(pl(r=rot((0, 1, 0), qq['q5'])))
    return F

q = {k: P[k] for k in ('q1', 'q2', 'q3', 'q4', 'q5')}
F = frames(q)

R_SC = rot((0, 1, 0), -90)                                   # servo nel figlio: corpo lungo +Z del link
R_Y180 = rot((0, 1, 0), 180)                                 # corpo verso -X
R_X90 = rot((1, 0, 0), 90)                                   # albero verso +Z
R_J4 = rot((0, 0, 1), 180).multiply(rot((1, 0, 0), 90))      # albero +Z, corpo -X

zh1 = z_boiler_top - P['boiler_lip_t'] - 3.0 - P['horn_gap']    # faccia flangia J1
SERVO_PL = {
    'J1': ('B', pl(0, 0, zh1 - S['y_horn_f'], R_X90)),
    'J2': ('L1', pl(0, 0, 0, R_SC)),
    'J3': ('L2', pl(0, 0, 0, R_SC)),
    'J4': ('L2', pl(0, 0, hJ4 - S['y_horn_f'], R_J4)),
    'J5': ('W', pl(0, 0, dJ5, R_Y180)),
}

parts = {}      # nome -> dict(frame, shape, color, group, fill)
def add(name, frame, shape, color, group, thin=False, ref=False, mass=None):
    parts[name] = dict(frame=frame, shape=shape, color=color, group=group, thin=thin, ref=ref, mass=mass)

ALU, ALU2, DARK, DARK2 = (0.78, 0.79, 0.8), (0.6, 0.61, 0.63), (0.3, 0.31, 0.34), (0.2, 0.21, 0.24)

# ------------------------------------------------------------------ BASE (frame B)
t = P['wall']
rb = P['plinth_af'] / 2 - 10
tab_pts = [(41 * math.cos(math.radians(a)), 41 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
cr_tabs = [(8.0, 18.6), (8.0, -18.6)]                      # viti supporto J1 (da sotto)
pl_outer = oct_frustum(P['plinth_af'], P['plinth_af'], P['cover_t'], P['plinth_h'])
pl_inner = oct_frustum(P['plinth_af'] - 2 * t, P['plinth_af'] - 2 * t, P['cover_t'] - 1, P['plinth_h'] - P['plinth_top_t'])
plinth = pl_outer.cut(pl_inner)
bosses = [cyl_z(4, P['cover_t'], z_plinth_top - 1, rb * math.cos(math.radians(a + 22.5)), rb * math.sin(math.radians(a + 22.5))) for a in (0, 90, 180, 270)]
plinth = plinth.fuse(bosses)
pc = [cyl_z(PIL3, P['cover_t'] - 1, z_plinth_top - 4, rb * math.cos(math.radians(a + 22.5)), rb * math.sin(math.radians(a + 22.5))) for a in (0, 90, 180, 270)]
pc += [cyl_z(8, z_plinth_top - 5, z_plinth_top + 1, -25, 0),                         # cavi dalla ralla
       box(18, 31, -10.5, 10.5, z_plinth_top - 5, z_plinth_top + 1),                 # spine servo J1
       Part.makeCylinder(4.0, 10, V(-P['plinth_af'] / 2 - 2, 30, 14), V(1, 0, 0)),   # jack 12 V
       box(P['plinth_af'] / 2 - 4, P['plinth_af'] / 2 + 2, 30, 42, 8, 15)]           # USB-C ESP32
pc += [cyl_z(1.7, z_plinth_top - 5, z_plinth_top + 1, x, y) for (x, y) in tab_pts + cr_tabs]
plinth = plinth.cut(pc)
add('Base_Plinto', 'B', plinth.removeSplitter(), ALU2, 'Base', thin=True)

cover = oct_frustum(P['plinth_af'] - 2 * t - 0.4, P['plinth_af'] - 2 * t - 0.4, 0, P['cover_t'])
cover = cover.cut([cyl_z(1.7, -1, 4, rb * math.cos(math.radians(a + 22.5)), rb * math.sin(math.radians(a + 22.5))) for a in (0, 90, 180, 270)])
add('Base_Coperchio', 'B', cover, (0.45, 0.46, 0.48), 'Base', thin=True)

b_out = oct_frustum(P['boiler_af_bot'], P['boiler_af_top'], z_plinth_top, z_boiler_top)
b_in = oct_frustum(P['boiler_af_bot'] - 2 * t, P['boiler_af_top'] - 2 * t, z_plinth_top - 1, z_boiler_top - P['boiler_lip_t'])
boiler = b_out.cut(b_in).cut(cyl_z(P['boiler_lip_hole'] / 2, z_boiler_top - 5, z_boiler_top + 1))
vz = z_plinth_top + 25
vR = (P['boiler_af_bot'] + P['boiler_af_top']) / 4 - 1
boiler = boiler.fuse([Part.makeCylinder(5, 6, V(0, -vR, vz), V(0, -1, 0)), Part.makeCylinder(3, 4, V(0, -vR - 6, vz), V(0, -1, 0))])
for a in (45, 135, 225, 315):     # linguette con inserti M3 per fissaggio al plinto (viti da sotto)
    prof = Part.makePolygon([V(35.5, -5, z_plinth_top), V(47.0, -5, z_plinth_top), V(47.0, -5, z_plinth_top + 19.5),
                             V(35.5, -5, z_plinth_top + 8), V(35.5, -5, z_plinth_top)])
    tb = Part.Face(prof).extrude(V(0, 10, 0))       # rampa a 45 gradi verso la parete
    tb.rotate(V(0, 0, 0), V(0, 0, 1), a)
    boiler = boiler.fuse(tb.common(b_out))
boiler = boiler.cut([cyl_z(PIL3, z_plinth_top - 1, z_plinth_top + 7, x, y) for (x, y) in tab_pts])
add('Base_Caldaia', 'B', boiler.removeSplitter(), ALU, 'Base', thin=True)

# supporto servo J1: pareti attorno al corpo (aperto sopra e sotto) + staffa superiore
j1 = SERVO_PL['J1'][1]
z_rear = j1.Base.z + S['y_rear']           # faccia posteriore del servo (in basso)
z_marg = j1.Base.z + S['y_margin']         # bordi anteriori (in alto)
cw = 3.0
cr_o = box(-10.35 - cw, 35.35 + cw, -12.65 - cw, 12.65 + cw, z_plinth_top, z_marg)
cradle = cr_o.cut(box(-10.35, 35.35, -12.65, 12.65, z_plinth_top - 1, z_marg + 1))
for (x, y) in cr_tabs:
    ya, yb = (15.6, 21.5) if y > 0 else (-21.5, -15.6)
    cradle = cradle.fuse(box(x - 6, x + 6, ya, yb, z_plinth_top, z_plinth_top + 7))
cradle = cradle.cut([cyl_z(PIL3, z_plinth_top - 1, z_plinth_top + 6, x, y) for (x, y) in cr_tabs])
cr_pts = [(-11.85, 14.15), (-11.85, -14.15), (36.85, 14.15), (36.85, -14.15)]
cradle = cradle.cut([cyl_z(PIL25, z_marg - 10, z_marg + 1, x, y) for (x, y) in cr_pts])
add('Base_SupportoJ1', 'B', cradle.removeSplitter(), DARK, 'Base')

bracket = box(-10.35 - cw, 35.35 + cw, -12.65 - cw, 12.65 + cw, z_marg, z_marg + 3.0)
bracket = bracket.cut([box(-10.6, 35.6, -7.6, 7.6, z_marg - 1, z_marg + 4), cyl_z(10.2, z_marg - 1, z_marg + 4)]
                      + [cyl_z(1.4, z_marg - 1, z_marg + 4, x, y) for (x, y) in cr_pts]
                      + [cyl_z(1.2, z_marg - 1, z_marg + 4, x, -zc) for (x, zc) in S['m2_front']]
                      + [cyl_z(2.2, z_marg + 1.5, z_marg + 4, x, -zc) for (x, zc) in S['m2_front']])
add('J1_StaffaServo', 'B', bracket.removeSplitter(), DARK2, 'Base')

# ------------------------------------------------------------------ RALLA J1 (frame T)
z_lip_bot = z_boiler_top - P['boiler_lip_t']
foot_pts = [(8, 30), (-8, 30), (8, -30), (-8, -30)]
tt = cyl_z(P['tt_d'] / 2, z_boiler_top, z_tt_top)
skirt = cyl_z(P['skirt_od'] / 2, z_lip_bot - P['axial_play'], z_boiler_top + 0.01).cut(cyl_z(P['skirt_id'] / 2, z_lip_bot - 1, z_boiler_top))
boss_bot = zh1 + P['horn_gap']
boss = cyl_z(P['boss_d'] / 2, boss_bot, z_boiler_top + 0.01)
pins = [cyl_z(1.15, boss_bot - 2, boss_bot + 0.01, x, y) for (x, y) in ((7, 0), (-7, 0), (0, 7), (0, -7))]   # 4 perni nei fori flangia
turntable = tt.fuse([skirt, boss] + pins)
slot = fuse_all([cyl_z(4.5, z_lip_bot - 5, z_tt_top + 1, 20.5 * math.cos(math.radians(a)), 20.5 * math.sin(math.radians(a))) for a in range(200, 255, 5)])
r_scr = (P['skirt_od'] + P['skirt_id']) / 4
turntable = turntable.cut([slot] + [cyl_z(1.1, z_lip_bot - 2, z_lip_bot + 8, r_scr * math.cos(math.radians(a)), r_scr * math.sin(math.radians(a))) for a in (0, 120, 240)]
                          + [cyl_z(PIL3, z_tt_top - 7, z_tt_top + 1, x, y) for (x, y) in foot_pts])
add('J1_PiattoRotante', 'T', turntable.removeSplitter(), (0.9, 0.9, 0.92), 'Ralla J1')

ring = cyl_z(P['ring_od'] / 2, z_lip_bot - P['axial_play'] - P['ring_t'], z_lip_bot - P['axial_play']).cut(cyl_z(P['skirt_id'] / 2, z_lip_bot - 10, z_lip_bot + 1))
ring = ring.cut([cyl_z(1.4, z_lip_bot - 10, z_lip_bot + 1, r_scr * math.cos(math.radians(a)), r_scr * math.sin(math.radians(a))) for a in (0, 120, 240)])
add('J1_AnelloRitenuta', 'T', ring, (0.9, 0.5, 0.2), 'Ralla J1', thin=True)

# ------------------------------------------------------------------ GIOGO J2: due guance sul piatto (frame T)
def yoke_cheek(front):
    y0, y1 = (YF0, YF1) if front else (YR0, YR1)
    fy0, fy1 = (YF0, YF1 + 10) if front else (YR0 - 10, YR1)
    zb = z_tt_top + P['cheek_r'] + 0.5
    s = fuse_all([stadium_xz((0, zJ2), (0, zb), P['cheek_r'], y0, y1),
                  box(-P['cheek_r'], P['cheek_r'], y0, y1, z_tt_top, zb),
                  box(-P['cheek_r'], P['cheek_r'], fy0, fy1, z_tt_top, z_tt_top + 4),
                  cheek_hubs(front, 0, zJ2)])
    ya, yb = (S['y_horn_f'] - 1, y1 + 1) if front else (y0 - 1, S['y_horn_r'] + 1)
    cuts = horn_screws_y(ya, yb, 0, zJ2, recess_y=(S['y_horn_f'] if front else S['y_horn_r']), recess_dir=(1 if front else -1))
    cuts += [cyl_z(1.7, z_tt_top - 1, z_tt_top + 5, x, y) for (x, y) in foot_pts if (y > 0) == front]
    return s.cut(cuts).removeSplitter()

add('J2_GuanciaAnteriore', 'T', yoke_cheek(True), DARK, 'Braccio')
add('J2_GuanciaPosteriore', 'T', yoke_cheek(False), DARK, 'Braccio')

# ------------------------------------------------------------------ LINK (servo nel figlio)
def child_link(L, top_kind):
    """Link con alloggio servo alla base (frame del giunto di base) e, in cima,
    - 'fork': forcella per il giunto successivo a quota L (guancia ant. integrata, post. nella parte posteriore)
    Restituisce (parte_anteriore, parte_posteriore)."""
    H = xf(housing_solid(), pl(0, 0, 0, R_SC))             # x[-16.4,16.4], z[-14.6,39.35]
    zbt = L - 23.0                                          # sommita' trave (libera la rotazione del figlio)
    zc0 = L - 45.0                                          # base delle guance
    front = [H,
             box(-HZ, HZ, WR, YF0, HX1 - 0.4, zbt),         # trave
             stadium_xz((0, L), (0, zc0), P['cheek_r'], YF0 - 0.1, YF1),
             cheek_hubs(True, 0, L)]
    rear = [stadium_xz((0, L), (0, zc0), P['cheek_r'], YR0, YR1),
            box(-HZ, HZ, YR1 - 0.01, WR + 0.01, zc0, zbt),
            cheek_hubs(False, 0, L),
            box(-HZ, HZ, WR - 2.5, WR + 0.01, HX1 - 0.4, zbt),    # piastra posteriore
            box(-12, 12, -30.0, WR + 0.01, 15.0, zc0 - 2)]          # condotto cavi
    whole_f = fuse_all(front)
    whole_r = fuse_all(rear)
    cav = [box(-9.5, 9.5, -28.0, WR + 0.02, 17.0, zc0 - 4),          # cavita' condotto
           box(-9.5, 20.0, -28.0, WR + 0.02, zc0 - 12, zc0 - 4),      # uscita alta (lato +X)
           box(-20.0, 9.5, -28.0, WR + 0.02, 17.0, 24.0)]            # uscita bassa (lato -X)
    # viti parte posteriore -> trave (M3 con inserti)
    scr = [(HZ - 2.4, 55.0), (-(HZ - 2.4), 55.0), (HZ - 2.4, L - 35.0), (-(HZ - 2.4), L - 35.0)]
    f_cut = cav + [cyl_y(PIL3, WR - 0.1, WR + 6.0, x, z) for (x, z) in scr]
    r_cut = cav + [cyl_y(1.7, -40, WR + 0.1, x, z) for (x, z) in scr]
    r_cut += horn_screws_y(YR0 - 1, S['y_horn_r'] + 1, 0, L, recess_y=S['y_horn_r'], recess_dir=-1)
    f_cut += horn_screws_y(S['y_horn_f'] - 1, YF1 + 1, 0, L, recess_y=S['y_horn_f'], recess_dir=1)
    # coperchio dell'alloggio alla base -> parte posteriore
    cover_zone = box(-HZ - 0.1, HZ + 0.1, WR - 0.1, Y_SPLIT, HX0 - 0.1, HX1 + 0.1)
    fr = whole_f.cut(cover_zone).cut(f_cut).removeSplitter()
    rr = whole_r.fuse(whole_f.common(cover_zone)).cut(r_cut).cut(fr).removeSplitter()
    return fr, rr

l1_f, l1_r = child_link(P['l1'], 'fork')
add('Link1_Anteriore', 'L1', l1_f, (0.42, 0.43, 0.47), 'Braccio')
add('Link1_Posteriore', 'L1', l1_r, (0.36, 0.37, 0.41), 'Braccio')

# ---- LINK 2: alloggio J3 alla base + tubo J4 in cima (frame L2)
H3 = xf(housing_solid(), pl(0, 0, 0, R_SC))
H4 = xf(housing_solid(cover_screws=False, cap_screws=True), pl(0, 0, hJ4 - S['y_horn_f'], R_J4))
z_t0 = hJ4 - S['y_horn_f'] + WR          # fondo del tubo J4
z_cap = hJ4 - S['y_horn_f'] + Y_CAP      # piano del tappo
tube = half(H4, -500, 500).common(box(-500, 500, -500, 500, -500, z_cap))
cap4 = H4.common(box(-500, 500, -500, 500, z_cap, 500))
l2_front = [H3, tube,
            box(-HX1, HZ, WR, WF, HX1 - 0.4, z_t0 + 0.5),          # trave
            box(-HX1, -HZ + 0.01, WR, WF, 30.0, HX1),              # mento sotto il tubo (spine J4)
            box(-HX1, -HX0, WR, -HZ + 0.01, z_t0, z_cap)]          # parete tubo ispessita lato -Y
l2_rear = [box(-HX1, 12.0, -30.0, WR + 0.01, 29.5, 39.0),           # condotto: raccordo verso spine J4
           box(-12.0, 12.0, -30.0, WR + 0.01, 15.0, 30.0),          # condotto: zona spine J3
           box(-16.0, 16.0, -30.0, WR + 0.01, 39.0, z_cap - 4)]     # condotto lungo il tubo (cavi dal polso)
whole_f = fuse_all(l2_front)
whole_r = fuse_all(l2_rear)
cav2 = [box(-9.5, 9.5, -28.0, WR + 0.02, 17.0, 37.0),
        box(-30.5, 9.5, -28.0, WR + 0.02, 31.5, 37.0),
        box(-30.5, -18.5, -28.0, -10.0, 31.5, 37.0),                 # verso la cavita' spine J4
        box(-30.5, -18.5, -10.0, 10.0, 31.5, z_t0 + 1),              # cavita' spine J4 sotto il tubo
        box(-9.5, 9.5, -28.0, WR + 0.02, 35.0, z_cap + 2)]           # condotto alto, aperto in cima
scr2 = [(-36.5, 34.0), (13.5, hJ4 - 18.0), (-13.5, hJ4 - 18.0)]
fcut2 = cav2 + [cyl_y(PIL3, WR - 0.1, WR + 5.0, x, z) for (x, z) in scr2]
rcut2 = cav2 + [cyl_y(1.7, -40, WR + 0.1, x, z) for (x, z) in scr2]
cover_zone = box(-HZ - 0.1, HZ + 0.1, WR - 0.1, Y_SPLIT, HX0 - 0.1, HX1 + 0.1)
l2_f = whole_f.cut(cover_zone).cut(fcut2).removeSplitter()
l2_r = whole_r.fuse(whole_f.common(cover_zone)).cut(rcut2).cut(l2_f).removeSplitter()
add('Link2_Anteriore', 'L2', l2_f, (0.42, 0.43, 0.47), 'Braccio')
add('Link2_Posteriore', 'L2', l2_r, (0.36, 0.37, 0.41), 'Braccio')
add('Link2_TappoJ4', 'L2', cap4.removeSplitter(), DARK2, 'Braccio')

# ------------------------------------------------------------------ POLSO (frame W: origine faccia flangia J4)
H5 = xf(housing_solid(), pl(0, 0, dJ5, R_Y180))
hub4 = cyl_z(P['hub_r'], 0, 2.0)
plate4 = cyl_z(18.0, 2.0, d_wrist_plate + 0.01)
w_front = fuse_all([H5.cut(box(-500, 500, -500, Y_SPLIT, -500, 500)), hub4, plate4])
hp = [(S['horn_hole_r'] * math.cos(a), S['horn_hole_r'] * math.sin(a)) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)] + [(0, 0)]
w_front = w_front.cut([cyl_z(1.7, -1, d_wrist_plate + 4.5, x, y) for (x, y) in hp]
                      + [cyl_z(3.3, -0.1, 1.6)]
                      + [cyl_z(3.2, dJ5 + 10, dJ5 + HZ + 1, x, y) for (x, y) in hp])     # accessi cacciavite
add('Polso_Anteriore', 'W', w_front.removeSplitter(), DARK2, 'Braccio')
add('Polso_Coperchio', 'W', H5.common(box(-500, 500, -500, Y_SPLIT, -500, 500)).removeSplitter(), DARK, 'Braccio')

# ------------------------------------------------------------------ TESTA MOKA (frame H: origine J5, luce lungo +Z)
zc = P['head_collar_z']
def head_cheek(front):
    y0, y1 = (YF0 - 0.1, YF1) if front else (YR0, YR1)
    return fuse_all([stadium_xz((0, 0), (0, zc - 13), 13.0, y0, y1), box(-13, 13, y0, y1, zc - 13, zc), cheek_hubs(front)])
collar = cyl_z(27.5, zc, zc + 6)
z_pot0, z_pot1 = zc + 6, zc + 6 + P['pot_h']
pot_o = oct_frustum(P['pot_af_bot'], P['pot_af_top'], z_pot0, z_pot1)
pot_i = oct_frustum(P['pot_af_bot'] - 2 * P['pot_wall'], P['pot_af_top'] - 2 * P['pot_wall'], z_pot0 + 1.6, z_pot1 + 1)
pot = pot_o.cut(pot_i)
Rt, Rb = P['pot_af_top'] / 2, P['pot_af_bot'] / 2
spout = Part.Face(Part.makePolygon([V(Rt - 3, 0, z_pot1), V(Rt + 11, 0, z_pot1), V(Rt - 6, 0, z_pot1 - 24), V(Rt - 3, 0, z_pot1)])).extrude(V(0, 12, 0))
spout.translate(V(0, -6, 0)); spout = spout.cut(pot_i)
hpts = [V(-Rt + 2, 0, z_pot1 - 6), V(-Rt - 16, 0, z_pot1 - 4), V(-Rt - 20, 0, z_pot1 - 12), V(-Rb - 16, 0, z_pot0 + 14),
        V(-Rb - 10, 0, z_pot0 + 8), V(-Rb - 9, 0, z_pot0 + 12), V(-Rb - 13, 0, z_pot0 + 16), V(-Rt - 14, 0, z_pot1 - 11),
        V(-Rt - 11, 0, z_pot1 - 9), V(-Rt + 2, 0, z_pot1 - 12), V(-Rt + 2, 0, z_pot1 - 6)]
handle = Part.Face(Part.makePolygon(hpts)).extrude(V(0, 10, 0)); handle.translate(V(0, -5, 0)); handle = handle.cut(pot_i)
rc_pts = [(8.0, (YR0 + YR1) / 2), (-8.0, (YR0 + YR1) / 2)]       # viti guancia posteriore (da dentro il bricco)
head = fuse_all([pot, collar, spout, handle, head_cheek(True)])
head = head.cut(horn_screws_y(S['y_horn_f'] - 1, YF1 + 1, 0, 0, recess_y=S['y_horn_f'], recess_dir=1)
                + [cyl_z(4, zc - 2, z_pot0 + 3, 9, 0)]                                     # passaggio fili lampada
                + [cyl_z(1.4, zc - 0.5, z_pot0 + 2, x, y) for (x, y) in rc_pts])
add('Testa_Moka', 'H', head.removeSplitter(), (0.82, 0.83, 0.85), 'Testa', thin=True)
rcheek = head_cheek(False).cut(horn_screws_y(YR0 - 1, S['y_horn_r'] + 1, 0, 0, recess_y=S['y_horn_r'], recess_dir=-1)
                               + [cyl_z(PIL25, zc - 9, zc + 0.5, x, y) for (x, y) in rc_pts])
add('Testa_GuanciaPosteriore', 'H', rcheek.removeSplitter(), (0.82, 0.83, 0.85), 'Testa')

lid = oct_frustum(P['pot_af_top'] - 2 * P['pot_wall'] - 1.2, P['pot_af_top'] - 2 * P['pot_wall'] - 1.2, z_pot1 - P['lid_t'], z_pot1)
lid = lid.fuse([oct_frustum(P['pot_af_top'] + 1, P['pot_af_top'] + 1, z_pot1, z_pot1 + 1.2), cyl_z(P['bulb_d'] / 2 + 2, z_pot1 - 18, z_pot1)])
r_in, r_out = P['ring_led_id'] / 2 + 0.5, P['ring_led_od'] / 2 + 1.0
win = cyl_z(r_out, z_pot1 - 5, z_pot1 + 2).cut(cyl_z(r_in, z_pot1 - 6, z_pot1 + 3))
for a in (45, 135, 225, 315):
    sp = box(r_in - 1, r_out + 1, -1.5, 1.5, z_pot1 - 6, z_pot1 + 3); sp.rotate(V(0, 0, 0), V(0, 0, 1), a); win = win.cut(sp)
lid = lid.cut([win, cyl_z(P['bulb_d'] / 2 + 0.2, z_pot1 - 19, z_pot1 + 2)])
add('Testa_Coperchio', 'H', lid.removeSplitter(), (0.7, 0.71, 0.74), 'Testa', thin=True)

led = cyl_z(P['ring_led_od'] / 2, z_pot1 - P['lid_t'] - 3.2, z_pot1 - P['lid_t'] - 0.2).cut(cyl_z(P['ring_led_id'] / 2, z_pot1 - 10, z_pot1 + 1))
add('RIF_AnelloLED', 'H', led, (0.1, 0.5, 0.15), 'Riferimenti', ref=True, mass=5.0)
bulb = cyl_z(P['bulb_d'] / 2, z_pot1 + P['bulb_out'] - P['bulb_l'], z_pot1 + P['bulb_out'] - P['bulb_d'] / 2).fuse(
    Part.makeSphere(P['bulb_d'] / 2, V(0, 0, z_pot1 + P['bulb_out'] - P['bulb_d'] / 2)))
add('RIF_Lampadina', 'H', bulb, (1.0, 1.0, 0.6), 'Riferimenti', ref=True, mass=8.0)

z_e = P['cover_t'] + 3
for nm, (cx, cy, dx, dy, dz) in {
        'RIF_DriverServo': (-28, 28, 42, 33, 8), 'RIF_ESP32C6': (25, 40, 25, 20.5, 4), 'RIF_DCDC': (25, -40, 25, 20.5, 6),
        'RIF_Breadboard1': (48, 0, 23, 33, 9), 'RIF_Breadboard2': (-28, -30, 33, 23, 9)}.items():
    add(nm, 'B', box(cx - dx / 2, cx + dx / 2, cy - dy / 2, cy + dy / 2, z_e, z_e + dz), (0.1, 0.35, 0.6), 'Riferimenti', ref=True, mass=0.0)

for j, (fr, plc) in SERVO_PL.items():
    add('RIF_Servo_' + j, fr, xf(Part.makeCompound(SERVO.Solids[:6]), plc), (0.05, 0.05, 0.05), 'Riferimenti', ref=True, mass=S['mass'])
    add('RIF_FlangiaMotrice_' + j, fr, xf(SERVO.Solids[6], plc), (0.85, 0.1, 0.1), 'Riferimenti', ref=True, mass=0.0)
    add('RIF_FlangiaFolle_' + j, fr, xf(SERVO.Solids[7], plc), (0.1, 0.3, 0.9), 'Riferimenti', ref=True, mass=0.0)
    add('RIF_Spine_' + j, fr, xf(box(19.8, 29.1, -28.0, S['conn_y'], -8.6, 8.6), plc), (0.95, 0.95, 0.9), 'Riferimenti', ref=True, mass=2.0)

# ------------------------------------------------------------------ documento
groups = {}
for gname in ('Base', 'Ralla J1', 'Braccio', 'Testa', 'Riferimenti'):
    groups[gname] = doc.addObject('App::DocumentObjectGroup', gname.replace(' ', '_'))
    groups[gname].Label = gname
for name, d in parts.items():
    o = doc.addObject('Part::Feature', name)
    o.Shape = d['shape']
    o.Placement = F[d['frame']].multiply(d['shape'].Placement)   # il Placement dell'oggetto sostituisce quello della forma
    groups[d['group']].addObject(o)
    o.addProperty('App::PropertyString', 'Frame', 'Moka').Frame = d['frame']
    o.addProperty('App::PropertyColor', 'Colore', 'Moka').Colore = d['color']
sh = doc.addObject('Spreadsheet::Sheet', 'Parametri')
for i, (k, v) in enumerate(sorted(P.items()), start=1):
    sh.set('A%d' % i, k); sh.set('B%d' % i, str(v))
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, 'moka_lamp.FCStd'))

# ================================================================== VERIFICHE
R = []
def log(s=''):
    print(s); R.append(s)

# --- validita' solidi e volume di stampa
log('== SOLIDI E VOLUME DI STAMPA (piatto 220x220x250)')
for n, d in parts.items():
    if d['ref']:
        continue
    s = d['shape']; b = s.BoundBox
    dims = sorted([b.XLength, b.YLength, b.ZLength])
    ok_bed = dims[0] <= 220 and dims[1] <= 220 and dims[2] <= 250
    log('  %-24s valido=%s solidi=%d  ingombro %.0fx%.0fx%.0f %s' % (n, s.isValid(), len(s.Solids), dims[2], dims[1], dims[0], '' if ok_bed else '  << NON ENTRA'))

# --- allineamento flange
log('== ALLINEAMENTO FLANGE (distanza radiale centro flangia - asse giunto)')
for j, (fr, plc) in SERVO_PL.items():
    s_ = xf(SERVO, F[fr].multiply(plc))
    hc = s_.Solids[6].CenterOfMass
    o_ = F[fr].multiply(plc).Base; ax_ = F[fr].multiply(plc).Rotation.multVec(V(0, 1, 0))
    d_ = hc - o_
    log('  %s: %.3f mm' % (j, (d_ - ax_ * d_.dot(ax_)).Length))

log('== CONTROLLO SUL DOCUMENTO SALVATO (oggetti FreeCAD, non forme interne)')
bad = 0
for n, d in parts.items():
    ref = xf(d['shape'], F[d['frame']]).BoundBox
    got = doc.getObject(n).Shape.BoundBox
    err = max(abs(ref.XMin - got.XMin), abs(ref.YMin - got.YMin), abs(ref.ZMin - got.ZMin), abs(ref.XMax - got.XMax), abs(ref.YMax - got.YMax), abs(ref.ZMax - got.ZMax))
    if err > 0.01:
        bad += 1; log('  %s spostato di %.2f mm!' % (n, err))
for j, (fr, plc) in SERVO_PL.items():
    o = doc.getObject('RIF_FlangiaMotrice_' + j)
    hc = o.Shape.CenterOfMass
    ax = F[fr].multiply(plc)
    d_ = hc - ax.Base; a_ = ax.Rotation.multVec(V(0, 1, 0))
    r_ = (d_ - a_ * d_.dot(a_)).Length
    if r_ > 0.01:
        bad += 1
    log('  servo %s nel documento: distanza flangia-asse %.3f mm' % (j, r_))
log('  oggetti fuori posto: %d' % bad)

# --- interferenze in piu' pose
def world_shapes(qq, use_env=True):
    FF = frames(qq)
    out = {}
    for n, d in parts.items():
        if n.startswith('RIF_Servo'):
            if not use_env:
                continue
            j = n[-2:]
            shp = xf(servo_env(False), SERVO_PL[j][1])
        elif n.startswith('RIF_') and not n.startswith('RIF_Spine'):
            continue
        else:
            shp = d['shape']
        out[n] = xf(shp, FF[d['frame']])
    return out

def interferences(ws, tol=0.5, only=None):
    names = sorted(ws)
    res = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if only and not (a in only or b in only):
                continue
            A, B = ws[a], ws[b]
            if not A.BoundBox.intersect(B.BoundBox):
                continue
            v = A.common(B).Volume
            if v > tol:
                res.append((a, b, v))
    return res

poses = {'posa di visualizzazione': q}
lim = dict(q2=(-60, 90), q3=(-100, 100), q4=(-120, 120), q5=(-30, 110))
for k, (lo, hi) in lim.items():
    for v in (lo, hi):
        qq = dict(q); qq[k] = v
        poses['%s=%+d' % (k, v)] = qq
poses['braccio steso orizzontale'] = dict(q1=0, q2=90, q3=0, q4=0, q5=0)
log('== INTERFERENZE (volume comune > 0.5 mm3), servo + spine inclusi')
for pn, qq in poses.items():
    ws = world_shapes(qq)
    res = interferences(ws)
    log('  [%s] %s' % (pn, 'nessuna' if not res else ''))
    for a, b, v in res:
        log('     %s <-> %s : %.1f mm3' % (a, b, v))

# --- montaggio: inserimento dei servo lungo la direzione prevista
log('== MONTAGGIO: inserimento servo (flange gia\' montate, spine scollegate)')
ins = {   # giunto -> (parte che lo accoglie, direzione di provenienza nel frame C)
    'J1': (['Base_SupportoJ1'], V(0, 1, 0)),
    'J2': (['Link1_Anteriore'], V(0, -1, 0)),
    'J3': (['Link2_Anteriore'], V(0, -1, 0)),
    'J4': (['Link2_Anteriore'], V(0, 1, 0)),
    'J5': (['Polso_Anteriore'], V(0, -1, 0)),
}
for j, (hosts, dirC) in ins.items():
    fr, plc = SERVO_PL[j]
    env = servo_env(False)
    worst = 0.0
    for dd in (0.0, 1.0, 3.0, 6.0, 10.0, 15.0, 20.0, 30.0, 40.0):
        moved = xf(env.copy(), plc.multiply(pl(dirC.x * dd, dirC.y * dd, dirC.z * dd)))
        for h in hosts:
            worst = max(worst, moved.common(parts[h]['shape']).Volume)
    log('  %s nel/nella %s: %s' % (j, hosts[0], 'OK' if worst < 0.5 else 'BLOCCATO (%.1f mm3)' % worst))

# --- limiti dei giunti: scansione (ogni giunto da solo, gli altri nella posa di visualizzazione)
log('== LIMITI GIUNTI (scansione a passi di 5 gradi, primo contatto)')
grp = {
    'q2': (['Link1_Anteriore', 'Link1_Posteriore', 'RIF_Servo_J2', 'RIF_Spine_J2'],
           ['J2_GuanciaAnteriore', 'J2_GuanciaPosteriore', 'J1_PiattoRotante', 'Base_Caldaia']),
    'q3': (['Link2_Anteriore', 'Link2_Posteriore', 'RIF_Servo_J3', 'RIF_Spine_J3', 'RIF_Spine_J4'],
           ['Link1_Anteriore', 'Link1_Posteriore']),
    'q4': (['Polso_Anteriore', 'Polso_Coperchio', 'RIF_Servo_J5', 'RIF_Spine_J5'],
           ['Link2_Anteriore', 'Link2_Posteriore', 'Link2_TappoJ4']),
    'q5': (['Testa_Moka', 'Testa_GuanciaPosteriore', 'Testa_Coperchio'],
           ['Polso_Anteriore', 'Polso_Coperchio', 'RIF_Servo_J5', 'RIF_Spine_J5', 'Link2_Anteriore', 'Link2_Posteriore', 'Link2_TappoJ4']),
}
def collide(qq, mov, sta):
    ws = world_shapes(qq)
    for a in mov:
        for b in sta:
            if ws[a].BoundBox.intersect(ws[b].BoundBox) and ws[a].common(ws[b]).Volume > 0.5:
                return '%s/%s' % (a, b)
    return None
for k, (mov, sta) in grp.items():
    lims = []
    for sgn in (-1, 1):
        last, hit = 0, None
        for ang in range(0, 185, 5):
            qq = dict(q); qq[k] = sgn * ang
            if k in ('q2', 'q3'):
                qq['q5'] = 0
            c = collide(qq, mov, sta)
            if c:
                hit = c; break
            last = sgn * ang
        lims.append((last, hit))
    log('  %s: da %+d a %+d gradi   (contatti: %s | %s)' % (k, lims[0][0], lims[1][0], lims[0][1], lims[1][1]))

# --- masse e coppie
def mass_of(n):
    d = parts[n]
    if d['mass'] is not None:
        return d['mass']
    return d['shape'].Volume * P['pla_rho'] * (1.0 if d['thin'] else P['fill'])

moving = {
    'J2': ['Link1_Anteriore', 'Link1_Posteriore', 'RIF_Servo_J2', 'Link2_Anteriore', 'Link2_Posteriore', 'Link2_TappoJ4',
           'RIF_Servo_J3', 'RIF_Servo_J4', 'Polso_Anteriore', 'Polso_Coperchio', 'RIF_Servo_J5',
           'Testa_Moka', 'Testa_GuanciaPosteriore', 'Testa_Coperchio', 'RIF_AnelloLED', 'RIF_Lampadina'],
}
moving['J3'] = moving['J2'][3:]
moving['J5'] = moving['J2'][11:]
def torques(qq):
    FF = frames(qq)
    axes = {'J2': FF['L1'], 'J3': FF['L2'], 'J5': FF['H']}
    res = {}
    for j, names in moving.items():
        ax = axes[j]; tau = 0.0
        for n in names:
            shp = xf(parts[n]['shape'], FF[parts[n]['frame']])
            com = shp.BoundBox.Center if n.startswith('RIF_Servo') else (
                sum((s.CenterOfMass * s.Volume for s in shp.Solids), V()) * (1.0 / sum(s.Volume for s in shp.Solids)))
            axis = ax.Rotation.multVec(V(0, 1, 0))
            tau += ((com - ax.Base) * 0.001).cross(V(0, 0, -mass_of(n) / 1000.0 * 9.81)).dot(axis)
        res[j] = tau
    return res
log('== MASSE STIMATE (g; pezzi massicci al %.0f%%, pareti sottili al 100%%)' % (P['fill'] * 100))
tot = 0
for n in parts:
    m = mass_of(n)
    if m > 0:
        log('  %-24s %6.1f' % (n, m)); tot += m
log('  %-24s %6.1f' % ('TOTALE', tot))
for cname, qq in {'posa di visualizzazione': q, 'braccio steso orizzontale (caso peggiore)': dict(q1=0, q2=90, q3=0, q4=0, q5=0)}.items():
    tq = torques(qq)
    log('COPPIE [%s]: ' % cname + ', '.join('%s=%.2f N*m (%.0f%% stallo)' % (k, abs(v), abs(v) / 2.9 * 100) for k, v in tq.items()))
log('zJ2=%.1f  hJ4=%.1f  dJ5=%.1f' % (zJ2, hJ4, dJ5))
with open(os.path.join(OUT_DIR, 'report_verifiche.txt'), 'w') as f:
    f.write('\n'.join(R) + '\n')
print('SALVATO', os.path.join(OUT_DIR, 'moka_lamp.FCStd'))
