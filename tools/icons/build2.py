"""Segunda leva de ícones do Suporte — mesma linguagem (laca azul-noite + núcleo neon).
Uso: python3 build2.py [nome ...]"""
import bpy
import math, sys, random
from mathutils import Vector, Euler
import build as B
from build import (C, R, FACE, box, cyl, sph, tor, tube, slab, group, M_lacquer, M_candy, M_neon, M_glass, heart_pts)
import bpy

C['orange'] = (1.0, 0.54, 0.36)

def poly3(pts, r, mat):
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    o = bpy.data.objects.new('p', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); return o

def arc(cx, cz, rad, a0, a1, y, r, mat, n=24):
    return tube([(cx + rad * math.cos(R(a0 + (a1 - a0) * i / n)), y, cz + rad * math.sin(R(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], r, mat)

def circle_pts(r, n=48, sx=1, sy=1, cx=0, cy=0):
    return [(cx + r * sx * math.cos(2 * math.pi * i / n), cy + r * sy * math.sin(2 * math.pi * i / n)) for i in range(n)]

def round_rect(w, h, r, n=8):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = R(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

TILT = (0, 0, R(-18))

# ---------------------------------------------------------------- humor (5 rostos)
def face(col, mouth, eyes='dot', extra=None):
    head = sph(0.95, mat=M_candy(col))
    y = -0.93
    objs = [head]
    if eyes == 'dot':
        objs += [sph(0.1, (x, -0.86, 0.22), M_lacquer(), scale=(1, 0.6, 1.35)) for x in (-0.32, 0.32)]
    elif eyes == 'squint':
        objs += [poly3([(x - 0.13, -0.9, 0.3 + (0.09 if x < 0 else -0.09) * 0), (x, -0.92, 0.18), (x + 0.13, -0.9, 0.3)], 0.045, M_lacquer()) for x in (-0.32, 0.32)]
        objs = objs[:1] + [poly3([(x - 0.13, -0.9, 0.18), (x + 0.0, -0.92, 0.3), (x + 0.13, -0.9, 0.18)], 0.045, M_lacquer()) for x in (-0.32, 0.32)]
    elif eyes == 'happy':
        objs += [arc(x, 0.18, 0.13, 20, 160, -0.92, 0.045, M_lacquer()) for x in (-0.32, 0.32)]
    elif eyes == 'tight':
        objs += [poly3([(x - 0.14, -0.9, 0.32), (x + 0.12 * (1 if x < 0 else -1), -0.93, 0.22), (x - 0.14 * (-1 if x > 0 else 1) * -1, -0.9, 0.12)], 0.045, M_lacquer()) for x in (-0.32, 0.32)]
    # boca: curvatura c (-1 triste, 0 reta, 1 sorriso)
    c = mouth
    pts = [(-0.34 + 0.68 * i / 12, -0.9 + 0.02 * abs(6 - i) / 6, -0.28 - c * 0.18 * (1 - ((i - 6) / 6) ** 2)) for i in range(13)]
    for i, p in enumerate(pts):
        x, yy, z = p; pts[i] = (x, -math.sqrt(max(0.0, 0.95 ** 2 - x ** 2 - z ** 2)) - 0.035, z)
    objs.append(tube(pts, 0.06, M_neon('white', 2.2) if c >= 0 else M_lacquer()))
    if c >= 0.8:
        objs += [sph(0.13, (x, -0.8, -0.08), M_neon('pink', 2), scale=(1.2, 0.4, 0.8)) for x in (-0.56, 0.56)]
    if extra: objs += extra()
    return group(objs, rot=(R(-6), 0, R(-14)))

def i_humor1(): face('pink', -1.0, 'tight')
def i_humor2(): face('orange', -0.55, 'dot')
def i_humor3(): face('amber', 0.0, 'dot')
def i_humor4(): face('cyan', 0.6, 'dot')
def i_humor5(): face('mint', 1.1, 'happy')
def i_cefaleia():
    face('lav', -0.4, 'dot', extra=lambda: [tor(0.97, 0.09, (0, 0, 0.5), M_candy('white'), rot=(R(8), 0, 0)),
                                             slab([(-0.15, 0.3), (0.12, 0.3), (0.0, 0.05), (0.18, 0.05), (-0.12, -0.32), (-0.02, -0.04), (-0.2, -0.04)], 0.12, M_neon('amber', 6), loc=(0.62, -0.9, 0.7), bevel=0.02)])
def i_espirro():
    face('mint', -0.2, 'squint', extra=lambda: [sph(0.09, (0.25 + 0.2 * i, -1.0 - 0.12 * i, -0.4 - 0.05 * i), M_glass('cyan')) for i in range(4)])
def i_social():
    face('lav', 0.0, 'dot', extra=lambda: [tor(1.08, 0.025, (0, 0, 0), M_neon('lav', 3), rot=(R(90), 0, 0))])

# ---------------------------------------------------------------- remédios / saúde
def i_seringa():
    barrel = cyl(0.26, 1.4, (0, 0, 0), M_glass('cyan'), bevel=0.03)
    liquid = cyl(0.2, 0.8, (0, 0, -0.25), M_neon('cyan', 3), bevel=0.02)
    plunger = cyl(0.07, 0.9, (0, 0, 0.9), M_candy('white'), bevel=0.02)
    top = cyl(0.3, 0.08, (0, 0, 1.35), M_lacquer('cyan'), bevel=0.03)
    flange = box((0.9, 0.16, 0.08), (0, 0, 0.66), M_lacquer('cyan'), 0.04)
    hub = cyl(0.12, 0.2, (0, 0, -0.8), M_lacquer('cyan'), bevel=0.03)
    needle = cyl(0.025, 0.55, (0, 0, -1.17), M_candy('white'), bevel=0)
    group([barrel, liquid, plunger, top, flange, hub, needle], rot=(0, R(48), R(-20)), scale=0.85)

def i_tubo():
    t = cyl(0.3, 1.5, (0, 0, 0.1), M_glass('lav'), bevel=0.02)
    b = sph(0.3, (0, 0, -0.65), M_glass('lav'))
    liq = cyl(0.24, 0.7, (0, 0, -0.35), M_neon('lav', 4), bevel=0.02); lb = sph(0.24, (0, 0, -0.68), M_neon('lav', 4))
    cap = cyl(0.34, 0.25, (0, 0, 0.9), M_lacquer('lav'), bevel=0.06)
    bub = [sph(0.06, (0.05 * i - 0.05, -0.12, -0.2 + 0.15 * i), M_candy('white')) for i in range(3)]
    group([t, b, liq, lb, cap, *bub], rot=(0, R(20), R(-15)))

def drop_pts(s=1.0):
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        x = math.sin(t) * (1 - math.cos(t)) * 0.55; y = -math.cos(t)
        pts.append((x * 1.3 * s, (-y * 0.95 - 0.05) * s))
    return pts

def drop3d(mat, s=1.0, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.62 * s, segments=64, ring_count=32, location=(0, 0, 0)); o = bpy.context.object
    for v in o.data.vertices:
        z = min(1.0, v.co.z / (0.62 * s))
        if z > 0:
            k = (1 - z) ** 1.1 * (1 + 0.6 * z * (1 - z)); v.co.x *= k; v.co.y *= k; v.co.z = v.co.z * 1.75
    o.location = loc; o.location.z -= 0.25 * s
    return B._fin(o, mat)

def i_gota():
    d = drop3d(M_glass('cyan')); core = drop3d(M_neon('cyan', 3.5), 0.55, (0, 0, -0.12))
    hl = sph(0.09, (-0.22, -0.5, 0.05), M_neon('white', 4), scale=(0.7, 0.4, 1.6))
    group([d, core, hl], rot=TILT, loc=(0, 0, 0.1))

def i_sangue():
    d = drop3d(M_candy('red'))
    hl = sph(0.09, (-0.22, -0.55, 0.0), M_neon('white', 4), scale=(0.7, 0.4, 1.6))
    group([d, hl], rot=TILT, loc=(0, 0, 0.1))

def i_olho():
    pts = [(1.1 * math.cos(t), 0.62 * math.sin(t) * (1 - 0.15 * math.cos(t) ** 2)) for t in [2 * math.pi * i / 64 for i in range(64)]]
    almond = slab(pts, 0.3, M_lacquer('cyan'), bevel=0.1)
    iris = cyl(0.42, 0.12, (0, -0.25, 0), M_neon('cyan', 3.5), rot=FACE, bevel=0.04)
    pup = cyl(0.18, 0.12, (0, -0.32, 0), M_lacquer(), rot=FACE, bevel=0.03)
    sh = sph(0.07, (0.14, -0.4, 0.14), M_neon('white', 4))
    lashes = [box((0.06, 0.06, 0.22), (math.sin(R(a)) * 1.05 * 0.8, 0, 0.62 + math.cos(R(a)) * 0.1), M_candy('cyan'), 0.02, rot=(0, R(a * 0.6), 0)) for a in (-40, 0, 40)]
    group([almond, iris, pup, sh, *lashes], rot=TILT)

def i_sino():
    bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=1.3, vertices=64); o = bpy.context.object
    for v in o.data.vertices:
        t = (v.co.z + 0.65) / 1.3; k = 0.55 + 0.45 * (1 - t) ** 1.6 if t > 0.05 else 1.08
        v.co.x *= k; v.co.y *= k
    B._fin(o, M_candy('amber'), 0.08, sub=1)
    top = sph(0.16, (0, 0, 0.72), M_lacquer('amber'))
    clap = sph(0.2, (0, 0, -0.78), M_neon('amber', 5))
    rim = tor(0.74, 0.07, (0, 0, -0.6), M_lacquer('amber'))
    waves = [arc(0, 0.1, rr, 60, 120, -0.2, 0.04, M_neon('amber', 4)) for rr in ()]
    group([o, top, clap, rim], rot=(R(0), R(14), R(-14)))

def i_alerta():
    tri = slab([(-1.05, -0.85), (1.05, -0.85), (0, 0.98)], 0.36, M_candy('amber'), bevel=0.14)
    bar = box((0.18, 0.1, 0.72), (0, -0.28, 0.05), M_lacquer(), 0.07)
    dot = sph(0.11, (0, -0.28, -0.52), M_lacquer())
    group([tri, bar, dot], rot=TILT)

def i_pacote():
    b = box((1.5, 1.3, 1.2), mat=M_candy('amber'), bevel=0.1)
    tape = box((0.28, 1.34, 1.24), mat=M_lacquer('amber'), bevel=0.06)
    lbl = box((0.5, 0.05, 0.3), (0.45, -0.66, -0.25), M_neon('amber', 2.5), 0.03)
    group([b, tape, lbl], rot=(0, 0, R(-30)))

def i_casa():
    body = box((1.3, 1.1, 1.0), (0, 0, -0.35), M_lacquer('mint'), 0.08)
    roof = slab([(-0.95, 0.15), (0.95, 0.15), (0, 0.95)], 1.25, M_candy('mint'), bevel=0.06, rot=(R(90), 0, 0))
    door = box((0.32, 0.08, 0.55), (0, -0.56, -0.58), M_neon('amber', 4), 0.05)
    win = box((0.28, 0.08, 0.26), (-0.4, -0.56, -0.25), M_neon('amber', 3), 0.04)
    chim = box((0.2, 0.2, 0.5), (0.45, 0.2, 0.75), M_lacquer('mint'), 0.04)
    group([body, roof, door, win, chim], rot=(0, 0, R(-24)))

def i_nota():
    paper = box((1.3, 0.12, 1.65), (-0.15, 0, 0), M_candy('white'), 0.08)
    lines = [box((0.8, 0.05, 0.07), (-0.2, -0.08, 0.45 - 0.3 * i), M_lacquer('lav'), 0.02) for i in range(4)]
    pen = cyl(0.12, 1.5, (0.45, -0.3, -0.05), M_lacquer('lav'), rot=(0, R(-35), 0), bevel=0.04)
    tip = cyl(0.11, 0.18, (0.0, -0.3, -0.7), M_neon('lav', 5), rot=(0, R(-35), 0), bevel=0.04)
    group([paper, *lines, pen, tip], rot=TILT)

def i_coracao():
    h = slab(heart_pts(), 0.55, M_candy('pink'), bevel=0.14)
    core = slab(heart_pts(s=0.45), 0.6, M_neon('pink', 3), loc=(0, -0.02, 0.06), bevel=0.06)
    group([h, core], rot=TILT)

def i_documento():
    pts = [(-0.65, -0.85), (0.65, -0.85), (0.65, 0.45), (0.25, 0.85), (-0.65, 0.85)]
    d = slab(pts, 0.14, M_candy('white'), bevel=0.05)
    fold = slab([(0.25, 0.45), (0.65, 0.45), (0.25, 0.85)], 0.18, M_lacquer('cyan'), bevel=0.03)
    lines = [box((w, 0.06, 0.08), (-0.38 + w / 2, -0.12, z), M_neon('cyan', 2.5) if i == 0 else M_lacquer('cyan'), 0.02) for i, (w, z) in enumerate(((0.6, 0.35), (0.95, 0.05), (0.95, -0.25), (0.7, -0.55)))]
    group([d, fold, *lines], rot=TILT)

def i_lua():
    m = cyl(1.0, 0.5, mat=M_candy('lav'), rot=FACE, bevel=0.0)
    cut = cyl(0.82, 1.2, (0.48, 0, 0.32), None, rot=FACE, bevel=0)
    bo = m.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    m.modifiers.move(len(m.modifiers) - 1, 0); cut.hide_render = True
    bv = m.modifiers.new('bv', 'BEVEL'); bv.width = 0.12; bv.segments = 5; bv.limit_method = 'ANGLE'
    stars = [sph(r, (x, -0.1, z), M_neon('amber', 6)) for x, z, r in ((0.62, 0.5, 0.1), (0.85, -0.12, 0.07), (0.35, 0.05, 0.05))]
    group([m, cut, *stars], rot=(0, R(-10), R(-18)))

def i_livro():
    cover = box((1.5, 0.35, 1.8), (0, 0, 0), M_lacquer('mint'), 0.1)
    pages = box((1.35, 0.3, 1.66), (0.06, -0.05, 0), M_candy('white'), 0.04)
    spine = box((0.14, 0.4, 1.82), (-0.72, 0, 0), M_candy('mint'), 0.06)
    front = box((1.5, 0.06, 1.8), (0, -0.2, 0), M_lacquer('mint'), 0.08)
    cr1 = box((0.16, 0.05, 0.55), (0.05, -0.25, 0.25), M_neon('mint', 5), 0.04); cr2 = box((0.55, 0.05, 0.16), (0.05, -0.25, 0.25), M_neon('mint', 5), 0.04)
    group([cover, pages, spine, front, cr1, cr2], rot=(0, 0, R(-28)))

def wheels(xs, z, y=0.55, r=0.24):
    return [cyl(r, 0.18, (x, s * y, z), M_lacquer(), rot=(R(90), 0, 0), bevel=0.05) for x in xs for s in (-1, 1)] + \
           [cyl(r * 0.5, 0.2, (x, -y, z), M_candy('white'), rot=(R(90), 0, 0), bevel=0.03) for x in xs]

def i_carro():
    body = box((2.0, 1.0, 0.5), (0, 0, -0.25), M_candy('cyan'), 0.18)
    cab = box((1.1, 0.9, 0.5), (-0.1, 0, 0.18), M_lacquer('cyan'), 0.18)
    win = box((0.9, 0.95, 0.28), (-0.1, 0, 0.2), M_glass('cyan'), 0.1)
    lights = [box((0.06, 0.18, 0.1), (1.0, s * 0.3, -0.2), M_neon('amber', 6), 0.03) for s in (-1, 1)]
    group([body, cab, win, *lights, *wheels((-0.62, 0.62), -0.5)], rot=(0, 0, R(-32)), scale=0.95)

def i_ambulancia():
    body = box((2.0, 1.0, 1.0), (0, 0, 0), M_candy('white'), 0.14)
    cab = box((0.55, 0.96, 0.65), (1.15, 0, -0.18), M_candy('white'), 0.14)
    win = box((0.2, 0.9, 0.3), (1.32, 0, -0.02), M_glass('cyan'), 0.06)
    stripe = box((2.02, 1.02, 0.14), (0, 0, -0.22), M_candy('red'), 0.05)
    c1 = box((0.12, 0.06, 0.42), (-0.2, -0.52, 0.12), M_neon('red', 5), 0.03); c2 = box((0.42, 0.06, 0.12), (-0.2, -0.52, 0.12), M_neon('red', 5), 0.03)
    siren = box((0.3, 0.3, 0.18), (0.5, 0, 0.6), M_neon('cyan', 7), 0.07)
    group([body, cab, win, stripe, c1, c2, siren, *wheels((-0.6, 1.05), -0.52)], rot=(0, 0, R(-30)), loc=(-0.2, 0, 0.1), scale=0.85)

def i_onibus():
    body = box((2.1, 1.0, 1.1), (0, 0, 0.05), M_candy('amber'), 0.18)
    wins = [box((0.36, 1.02, 0.36), (-0.7 + 0.47 * i, 0, 0.22), M_glass('cyan'), 0.06) for i in range(4)]
    band = box((2.12, 1.02, 0.1), (0, 0, -0.18), M_lacquer('amber'), 0.04)
    lights = [box((0.05, 0.16, 0.1), (1.06, s * 0.32, -0.32), M_neon('white', 6), 0.03) for s in (-1, 1)]
    group([body, *wins, band, *lights, *wheels((-0.62, 0.62), -0.55)], rot=(0, 0, R(-30)), scale=0.9)

def i_metro():
    body = box((1.4, 1.1, 1.8), (0, 0, 0.1), M_lacquer('cyan'), 0.3)
    win = box((1.1, 1.14, 0.6), (0, 0, 0.45), M_glass('cyan'), 0.12)
    lights = [cyl(0.13, 0.1, (s * 0.38, -0.56, -0.35), M_neon('amber', 6), rot=FACE, bevel=0.03) for s in (-1, 1)]
    stripe = box((1.42, 1.12, 0.12), (0, 0, -0.08), M_neon('cyan', 3), 0.04)
    rails = [box((1.7, 0.5, 0.1), (0, 0, -0.9), M_candy('white'), 0.04)]
    group([body, win, *lights, stripe, *rails], rot=(0, 0, R(-16)))

def i_andar():
    objs = []
    for (dx, dz, a, mat) in ((-0.38, -0.35, 12, M_candy('mint')), (0.38, 0.32, -8, M_lacquer('mint'))):
        sole = slab(circle_pts(0.3, 40, 0.75, 1.25), 0.18, mat, loc=(dx, 0, dz), rot=(R(90), R(a), 0), bevel=0.07)
        heel = slab(circle_pts(0.2, 32, 1, 1), 0.18, mat, loc=(dx + math.sin(R(-a)) * 0.0, 0, dz - 0.52), rot=(R(90), 0, 0), bevel=0.06)
        toes = [sph(r, (dx + tx, -0.02, dz + 0.5 + tz), M_neon('mint', 3) if mat.name.startswith('lac') else mat) for tx, tz, r in ((-0.18, 0.02, 0.1), (-0.04, 0.1, 0.085), (0.08, 0.1, 0.075), (0.18, 0.05, 0.065))]
        objs += [sole, heel, *toes]
    group(objs, rot=TILT, scale=0.95)

def i_dente():
    bpy.ops.mesh.primitive_cube_add(); o = bpy.context.object; o.scale = (0.75, 0.55, 0.6)
    bpy.ops.object.transform_apply(scale=True)
    B._fin(o, M_candy('white'), 0.0, sub=3)
    r1 = cyl(0.2, 0.8, (-0.35, 0, -0.6), M_candy('white'), rot=(0, R(10), 0), bevel=0.15); r2 = cyl(0.2, 0.8, (0.35, 0, -0.6), M_candy('white'), rot=(0, R(-10), 0), bevel=0.15)
    sh = sph(0.1, (-0.3, -0.5, 0.25), M_neon('cyan', 5))
    group([o, r1, r2, sh], rot=TILT, loc=(0, 0, 0.2))

def i_osso():
    shaft = cyl(0.2, 1.5, mat=M_candy('white'), rot=(0, R(90), 0), bevel=0.05)
    ends = [sph(0.3, (s * 0.85, 0, dz), M_candy('white')) for s in (-1, 1) for dz in (0.2, -0.2)]
    glow = tor(0.24, 0.05, (0, 0, 0), M_neon('amber', 5), rot=(0, R(90), 0))
    group([shaft, *ends, glow], rot=(0, R(-30), R(-25)))

def i_articulacao():
    def bone(p, q):
        d = Vector(q) - Vector(p); m = (Vector(p) + Vector(q)) / 2
        o = cyl(0.17, d.length, tuple(m), M_candy('white'), bevel=0.1); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        return [o, sph(0.24, q, M_candy('white'))]
    j = sph(0.33, (0, -0.05, 0), M_neon('amber', 3.5))
    ring = tor(0.45, 0.045, (0, -0.05, 0), M_lacquer('amber'), rot=FACE)
    group([*bone((0, 0, 0.25), (-0.35, 0, 1.05)), *bone((0, 0, -0.25), (0.45, 0, -0.98)), j, ring], rot=TILT)

def star_pts(R1=1.0, R2=0.45, n=5):
    return [((R1 if i % 2 == 0 else R2) * math.sin(math.pi * i / n), (R1 if i % 2 == 0 else R2) * math.cos(math.pi * i / n)) for i in range(2 * n)]

def i_estrela():
    s = slab(star_pts(), 0.4, M_candy('amber'), bevel=0.12)
    c = slab(star_pts(0.42, 0.2), 0.45, M_neon('amber', 4), loc=(0, -0.02, 0), bevel=0.05)
    sp = [sph(0.07, (x, -0.2, z), M_neon('white', 6)) for x, z in ((0.85, 0.75), (-0.9, -0.55))]
    group([s, c, *sp], rot=TILT)

def i_alvo():
    rings = [cyl(r, 0.18 + 0.08 * i, (0, -0.04 * i, 0), M_candy(c) if i % 2 == 0 else M_lacquer('pink'), rot=FACE, bevel=0.05) for i, (r, c) in enumerate(((1.0, 'pink'), (0.72, 'pink'), (0.45, 'pink')))]
    bull = cyl(0.2, 0.42, (0, -0.15, 0), M_neon('pink', 5), rot=FACE, bevel=0.06)
    arrow = cyl(0.04, 1.3, (0.45, -0.5, 0.45), M_candy('white'), rot=(R(-60), 0, R(-40)), bevel=0)
    group([*rings, bull, arrow], rot=TILT)

# clima
def cloud(col='white', loc=(0, 0, 0), s=1.0, mat=None):
    m = mat or M_candy(col)
    parts = [(-0.5, 0, -0.1, 0.42), (0.05, 0, 0.18, 0.55), (0.55, 0, -0.08, 0.4), (0.05, 0, -0.25, 0.45)]
    return [sph(r * s, (loc[0] + x * s, loc[1] + y * s, loc[2] + z * s), m) for x, y, z, r in parts]

def sun(loc=(0, 0, 0), s=1.0):
    core = sph(0.48 * s, loc, M_neon('amber', 4))
    rays = []
    for a in range(0, 360, 45):
        p = (loc[0] + math.cos(R(a)) * 0.8 * s, loc[1], loc[2] + math.sin(R(a)) * 0.8 * s)
        rays.append(box((0.12 * s, 0.12 * s, 0.26 * s), p, M_candy('amber'), 0.05 * s, rot=(0, R(90 - a), 0)))
    return [core, *rays]

def i_sol(): group(sun(), rot=TILT)
def i_nuvem(): group(cloud('white'), rot=TILT, scale=1.1)
def i_solnuvem(): group(sun((-0.35, 0.3, 0.35), 0.85) + cloud('white', (0.25, -0.2, -0.3), 0.85), rot=TILT)
def i_chuva(): group(cloud('lav', (0, 0, 0.35), 0.95) + [cyl(0.05, 0.3, (x, -0.1, -0.5 - 0.15 * (i % 2)), M_neon('cyan', 5), rot=(0, R(15), 0), bevel=0.02) for i, x in enumerate((-0.45, -0.1, 0.25, 0.6))], rot=TILT)
def i_tempestade():
    group(cloud('lav', (0, 0, 0.4), 0.95, mat=M_lacquer('lav')) + [slab([(-0.15, 0.4), (0.2, 0.4), (0.02, 0.05), (0.25, 0.05), (-0.2, -0.5), (-0.05, -0.08), (-0.28, -0.08)], 0.2, M_neon('amber', 6), loc=(0.05, -0.3, -0.45), bevel=0.04)], rot=TILT)
def i_neblina():
    group(cloud('white', (0, 0, 0.3), 0.85) + [box((w, 0.2, 0.12), (dx, -0.2, z), M_candy('lav'), 0.06) for w, dx, z in ((1.6, 0, -0.35), (1.2, 0.2, -0.62), (1.4, -0.1, -0.88))], rot=TILT)
def i_vento():
    objs = []
    for z, L, rr in ((0.45, 1.2, 0.28), (0.0, 1.5, 0.22), (-0.45, 0.9, 0.2)):
        pts = [(-0.9 + L * i / 10, 0, z) for i in range(11)]
        pts += [(-0.9 + L + rr * math.sin(R(a)), 0, z + rr - rr * math.cos(R(a))) for a in range(30, 300, 30)]
        objs.append(tube(pts, 0.07, M_candy('cyan') if z != 0 else M_neon('cyan', 3)))
    group(objs, rot=TILT)

def i_pulmao():
    lobe = [(0.0, 0.7), (0.35, 0.65), (0.6, 0.2), (0.7, -0.4), (0.55, -0.75), (0.15, -0.65), (0.05, -0.2)]
    l = slab([(-x - 0.1, y) for x, y in lobe], 0.5, M_candy('pink'), bevel=0.15)
    r = slab([(x + 0.1, y) for x, y in lobe], 0.5, M_candy('pink'), bevel=0.15)
    tr = poly3([(0, -0.45, 1.0), (0, -0.45, 0.35), (-0.25, -0.45, 0.1)], 0.07, M_neon('cyan', 4)); tr2 = poly3([(0, -0.45, 0.35), (0.25, -0.45, 0.1)], 0.07, M_neon('cyan', 4))
    group([l, r, tr, tr2], rot=TILT, loc=(0, 0, -0.1))

def i_curativo():
    b = slab(round_rect(2.0, 0.7, 0.34), 0.12, M_candy('amber'), bevel=0.05)
    pad = slab(round_rect(0.7, 0.5, 0.08), 0.18, M_candy('white'), bevel=0.04)
    dots = [sph(0.04, (x, -0.12, z), M_lacquer('amber')) for x in (-0.8, -0.6, 0.6, 0.8) for z in (-0.12, 0.12)]
    group([b, pad, *dots], rot=(0, R(-30), R(-18)))

def i_pin():
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64; x = math.sin(t) * (1 - math.cos(t)) * 0.55; y = -math.cos(t)
        pts.append((x * 1.35, y * 0.95 + 0.05))
    p = slab(pts, 0.55, M_candy('pink'), bevel=0.18)
    hole = cyl(0.26, 0.7, (0, 0, 0.3), M_neon('white', 3), rot=FACE, bevel=0.06)
    base = cyl(0.45, 0.08, (0, 0.3, -1.05), M_lacquer('pink'), bevel=0.03)
    group([p, hole, base], rot=TILT, loc=(0, 0, 0.1))

def i_camera():
    body = box((1.9, 0.7, 1.25), (0, 0, -0.1), M_lacquer('cyan'), 0.2)
    bump = box((0.6, 0.6, 0.3), (-0.45, 0, 0.55), M_lacquer('cyan'), 0.1)
    lens = cyl(0.45, 0.3, (0.1, -0.4, -0.1), M_candy('cyan'), rot=FACE, bevel=0.06)
    glass = cyl(0.3, 0.32, (0.1, -0.42, -0.1), M_glass('cyan'), rot=FACE, bevel=0.04)
    flash = box((0.22, 0.1, 0.14), (0.65, -0.36, 0.3), M_neon('amber', 6), 0.04)
    group([body, bump, lens, glass, flash], rot=TILT)

def i_chat():
    pts = round_rect(1.9, 1.3, 0.45) ; pts = pts[:27] + [(-0.55, -0.65), (-0.75, -1.0), (-0.3, -0.65)] + pts[27:]
    b = slab(pts, 0.4, M_candy('lav'), bevel=0.12, loc=(0, 0, 0.15))
    dots = [sph(0.13, (x, -0.33, 0.15), M_neon('white', 3)) for x in (-0.45, 0, 0.45)]
    group([b, *dots], rot=TILT)

def i_balanca():
    post = cyl(0.08, 1.6, (0, 0, 0), M_candy('white'), bevel=0.03)
    base = cyl(0.5, 0.16, (0, 0, -0.82), M_lacquer('lav'), bevel=0.06)
    beam = box((1.9, 0.12, 0.12), (0, 0, 0.7), M_candy('white'), 0.05)
    pans = [cyl(0.4, 0.08, (s * 0.85, 0, 0.05), M_neon('lav', 3.5), bevel=0.03) for s in (-1, 1)]
    strings = [poly3([(s * 0.85, 0, 0.7), (s * 0.85 + d * 0.35, 0, 0.1)], 0.015, M_candy('white')) for s in (-1, 1) for d in (-1, 1)]
    top = sph(0.13, (0, 0, 0.85), M_neon('lav', 5))
    group([post, base, beam, *pans, *strings, top], rot=TILT)

def i_salada():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.95, segments=48, ring_count=24); o = bpy.context.object
    for v in o.data.vertices:
        if v.co.z > 0: v.co.z = 0
    B._fin(o, M_lacquer('mint'))
    rim = tor(0.95, 0.06, (0, 0, 0), M_candy('mint'))
    leaves = [sph(0.3, (x, y, 0.1), M_candy('mint'), scale=(1.3, 0.8, 0.4)) for x, y in ((-0.35, 0.1), (0.3, 0.25), (0.0, -0.3), (0.45, -0.25))]
    tom = [sph(0.16, (x, y, 0.2), M_candy('red')) for x, y in ((-0.1, 0.05), (0.25, -0.05))]
    egg = sph(0.18, (-0.45, -0.25, 0.18), M_neon('amber', 3))
    group([o, rim, *leaves, *tom, egg], rot=(R(-15), 0, 0), loc=(0, 0, 0.25))

def i_gelo():
    a = box((1.1, 1.1, 1.1), (-0.2, 0.1, -0.1), M_glass('cyan'), 0.16, rot=(R(10), R(15), R(20)))
    b = box((0.8, 0.8, 0.8), (0.55, -0.2, 0.45), M_glass('cyan'), 0.13, rot=(R(-20), R(30), R(-10)))
    c = sph(0.25, (-0.2, 0.1, -0.1), M_neon('cyan', 3))
    sp = [sph(0.06, (x, -0.6, z), M_neon('white', 6)) for x, z in ((-0.7, 0.6), (0.9, -0.3))]
    group([a, b, c, *sp], rot=TILT)

def i_repetir():
    a = arc(0, 0, 0.72, 20, 160, 0, 0.12, M_candy('mint')); b = arc(0, 0, 0.72, 200, 340, 0, 0.12, M_lacquer('mint'))
    h1 = slab([(-0.2, 0), (0.2, 0), (0, 0.32)], 0.25, M_neon('mint', 4), loc=(-0.68, 0, 0.18), rot=(R(90), 0, R(0)), bevel=0.05)
    h2 = slab([(-0.2, 0), (0.2, 0), (0, -0.32)], 0.25, M_neon('mint', 4), loc=(0.68, 0, -0.18), rot=(R(90), 0, R(0)), bevel=0.05)
    group([a, b, h1, h2], rot=(R(90 - 75), 0, R(-15)))

def i_mala():
    body = box((1.8, 0.8, 1.3), (0, 0, -0.2), M_candy('lav'), 0.18)
    handle = tor(0.32, 0.07, (0, 0, 0.55), M_lacquer('lav'), rot=(R(90), 0, 0))
    straps = [box((0.16, 0.84, 1.32), (s * 0.5, 0, -0.2), M_lacquer('lav'), 0.05) for s in (-1, 1)]
    tag = box((0.3, 0.05, 0.22), (0.0, -0.44, 0.15), M_neon('amber', 4), 0.04)
    group([body, handle, *straps, tag, *[sph(0.12, (s * 0.7, 0, -0.9), M_lacquer()) for s in (-1, 1)]], rot=(0, 0, R(-25)))

def i_clipe():
    pts = [(0.25, 0, -0.9), (0.25, 0, 0.55), (0.0, 0, 0.82), (-0.25, 0, 0.55), (-0.25, 0, -0.65), (-0.07, 0, -0.85), (0.1, 0, -0.65), (0.1, 0, 0.3)]
    group([tube(pts, 0.06, M_candy('cyan'), res=16), sph(0.07, (0.1, 0, 0.32), M_neon('cyan', 4))], rot=(0, R(25), R(-15)), scale=1.1)

def i_engrenagem():
    pts = []
    for i in range(10 * 8):
        t = 2 * math.pi * i / 80; tooth = (i % 8) < 4
        r = 1.0 if tooth else 0.78; pts.append((r * math.cos(t), r * math.sin(t)))
    g = slab(pts, 0.36, M_lacquer('cyan'), bevel=0.05)
    hub = cyl(0.32, 0.42, (0, 0, 0), M_neon('cyan', 4), rot=FACE, bevel=0.05)
    group([g, hub], rot=TILT)

def i_proibido():
    ring = cyl(1.0, 0.36, mat=M_candy('red'), rot=FACE, bevel=0.08)
    bar = box((1.2, 0.42, 0.3), (0, -0.05, 0), M_neon('white', 3), 0.1)
    group([ring, bar], rot=TILT)

def i_microfone():
    head = sph(0.48, (0, 0, 0.45), M_lacquer('pink'), scale=(1, 1, 1.25))
    grill = [tor(0.48 * math.cos(R(a)), 0.02, (0, 0, 0.45 + 0.6 * math.sin(R(a))), M_neon('pink', 3)) for a in (-30, 0, 30)]
    yoke = arc(0, 0.3, 0.62, 200, 340, 0, 0.06, M_candy('white'))
    stem = cyl(0.06, 0.45, (0, 0, -0.55), M_candy('white'), bevel=0.02); base = cyl(0.42, 0.1, (0, 0, -0.82), M_lacquer('pink'), bevel=0.04)
    group([head, *grill, yoke, stem, base], rot=TILT)

def i_hospital():
    body = box((1.6, 1.0, 1.4), (0, 0, -0.2), M_candy('white'), 0.1)
    roof = box((1.7, 1.1, 0.12), (0, 0, 0.55), M_lacquer('red'), 0.05)
    c1 = box((0.16, 0.06, 0.5), (0, -0.52, 0.12), M_neon('red', 5), 0.04); c2 = box((0.5, 0.06, 0.16), (0, -0.52, 0.12), M_neon('red', 5), 0.04)
    door = box((0.4, 0.06, 0.45), (0, -0.52, -0.68), M_glass('cyan'), 0.04)
    wins = [box((0.24, 0.06, 0.2), (x, -0.52, -0.3), M_glass('cyan'), 0.03) for x in (-0.5, 0.5)]
    group([body, roof, c1, c2, door, *wins], rot=(0, 0, R(-24)))

def i_farmacia():
    body = box((1.6, 1.0, 1.1), (0, 0, -0.35), M_lacquer('mint'), 0.1)
    awn = [box((0.32, 0.5, 0.16), (-0.64 + 0.32 * i, -0.65, 0.25), M_candy('mint' if i % 2 else 'white'), 0.05, rot=(R(-25), 0, 0)) for i in range(5)]
    sign = box((0.5, 0.1, 0.5), (0, 0, 0.6), M_lacquer('mint'), 0.08)
    c1 = box((0.12, 0.06, 0.36), (0, -0.07, 0.6), M_neon('mint', 6), 0.03); c2 = box((0.36, 0.06, 0.12), (0, -0.07, 0.6), M_neon('mint', 6), 0.03)
    win = box((1.0, 0.06, 0.4), (0, -0.52, -0.4), M_glass('cyan'), 0.04)
    group([body, *awn, sign, c1, c2, win], rot=(0, 0, R(-24)))

def i_predio():
    base = box((2.0, 1.0, 0.2), (0, 0, -0.85), M_lacquer('lav'), 0.05)
    cols = [cyl(0.11, 1.05, (-0.7 + 0.35 * i, -0.15, -0.22), M_candy('white'), bevel=0.03) for i in range(5)]
    beam = box((2.0, 1.0, 0.18), (0, 0, 0.38), M_lacquer('lav'), 0.05)
    roof = slab([(-1.05, 0), (1.05, 0), (0, 0.5)], 1.0, M_candy('lav'), loc=(0, 0, 0.47), rot=(R(90), 0, 0), bevel=0.05)
    dot = cyl(0.12, 0.08, (0, -0.52, 0.65), M_neon('amber', 5), rot=FACE, bevel=0.02)
    group([base, *cols, beam, roof, dot], rot=(0, 0, R(-22)))

def i_bolha():
    group([sph(0.6, (-0.25, 0, -0.15), M_candy('cyan')), sph(0.36, (0.55, 0, 0.4), M_candy('lav')), sph(0.2, (0.3, -0.2, -0.65), M_candy('mint')),
           sph(0.12, (-0.45, -0.52, 0.1), M_neon('white', 5)), sph(0.07, (0.45, -0.32, 0.55), M_neon('white', 5))], rot=TILT)

def leaf_pts(L=1.0, W=0.45):
    return [(W * math.sin(math.pi * i / 24) * (1 if k == 0 else -1), -L / 2 + L * i / 24) for k in (0, 1) for i in (range(25) if k == 0 else range(24, -1, -1))]

def i_folha():
    a = slab(leaf_pts(1.8, 0.62), 0.14, M_candy('mint'), rot=(R(90), R(-35), 0), bevel=0.06)
    vein = poly3([(0.5 * math.sin(R(-35)) * -1.6, -0.15, -0.8 * math.cos(R(35))), (-0.5 * math.sin(R(-35)) * -1.6, -0.15, 0.8 * math.cos(R(35)))], 0.04, M_neon('mint', 4))
    stem = tube([(0.46, 0, -0.66), (0.62, 0, -0.95), (0.72, 0, -1.05)], 0.05, M_lacquer('mint'))
    group([a, vein, stem], rot=TILT)

def i_flor():
    pet = [sph(0.36, (0.48 * math.cos(R(a)), 0, 0.48 * math.sin(R(a))), M_candy('pink'), scale=(1, 0.5, 1)) for a in range(0, 360, 72)]
    core = sph(0.28, (0, -0.15, 0), M_neon('amber', 4))
    for p, a in zip(pet, range(0, 360, 72)): p.rotation_euler = (0, R(-a), 0)
    group([*pet, core], rot=(R(10), 0, R(-15)))

def i_boca():
    up = [(x, 0.18 + 0.22 * math.cos(x * 1.6) - 0.16 * math.exp(-(x * 6) ** 2)) for x in [i / 20 * 2 - 1 for i in range(21)]]
    lo = [(x, -0.08 - 0.42 * (1 - x * x)) for x in [1 - i / 20 * 2 for i in range(21)]]
    lip = slab([(x, y * 1.0) for x, y in up + lo], 0.45, M_candy('pink'), bevel=0.14)
    line = poly3([(x, -0.32, 0.02 - 0.03 * (1 - x * x)) for x in [i / 10 * 1.5 - 0.75 for i in range(11)]], 0.035, M_neon('white', 2.5))
    sp = sph(0.12, (0.5, -0.4, 0.45), M_neon('amber', 6))
    group([lip, line, sp], rot=TILT, scale=1.1)

def i_lesao():
    skin = box((2.0, 1.6, 0.3), (0, 0, -0.4), M_lacquer('pink'), 0.14)
    bumps = [sph(r, (x, y, -0.25), M_candy('red'), scale=(1, 1, 0.7)) for x, y, r in ((-0.4, -0.1, 0.32), (0.35, 0.25, 0.24), (0.45, -0.4, 0.16))]
    glow = [sph(r * 0.45, (x, y - 0.05, -0.08), M_neon('pink', 4)) for x, y, r in ((-0.4, -0.1, 0.32),)]
    group([skin, *bumps, *glow], rot=(R(-10), 0, R(-18)), loc=(0, 0, 0.25))

def i_estomago():
    pts = [(-0.15, 0, 1.0), (-0.12, 0, 0.55), (0.25, 0, 0.35), (0.55, 0, 0.0), (0.45, 0, -0.45), (0.0, 0, -0.62), (-0.45, 0, -0.45), (-0.7, 0, -0.6)]
    s1 = tube(pts, 0.3, M_candy('pink'), res=16)
    waves = poly3([(-0.2, -0.32, -0.25), (-0.05, -0.32, -0.1), (0.1, -0.32, -0.28), (0.25, -0.32, -0.1), (0.38, -0.32, -0.25)], 0.045, M_neon('amber', 5))
    group([s1, waves], rot=TILT, scale=0.95)

def i_intestino():
    pts = []
    for i in range(60):
        t = i / 59; a = t * math.pi * 5
        pts.append((0.85 * math.sin(a) * (1 - 0.15 * t), 0.15 * math.cos(a), 0.85 - 1.7 * t))
    group([tube(pts, 0.17, M_candy('pink'), res=16), sph(0.14, pts[-1], M_neon('amber', 5))], rot=TILT)

def i_tontura():
    pts = [(0.12 * t * math.cos(t), 0, 0.12 * t * math.sin(t)) for t in [i * 0.25 for i in range(52)]]
    sp = tube(pts, 0.06, M_candy('lav'), res=8)
    stars = [slab(star_pts(0.22, 0.1), 0.1, M_neon(c, 5), loc=loc, bevel=0.02) for c, loc in (('amber', (0.85, -0.2, 0.75)), ('cyan', (-0.85, -0.2, 0.6)), ('pink', (0.7, -0.2, -0.75)))]
    group([sp, *stars], rot=TILT)

def i_globo():
    s = sph(0.85, mat=M_lacquer('cyan'))
    lines = [tor(0.86, 0.025, mat=M_neon('cyan', 3), rot=(0, R(a), 0)) for a in (0, 60, 120)] + [tor(0.86 * math.cos(R(l)), 0.025, (0, 0, 0.86 * math.sin(R(l))), M_candy('cyan')) for l in (-40, 0, 40)]
    group([s, *lines], rot=(R(-15), 0, R(-20)))

def i_bateria():
    body = box((1.7, 0.8, 0.95), mat=M_lacquer('red'), bevel=0.16)
    tip = box((0.18, 0.4, 0.4), (0.92, 0, 0), M_candy('white'), 0.06)
    cell = box((0.42, 0.84, 0.72), (-0.52, 0, 0), M_neon('red', 4), 0.08)
    group([body, tip, cell], rot=(0, 0, R(-26)))

def i_cama():
    base = box((2.0, 1.1, 0.35), (0, 0, -0.45), M_lacquer('lav'), 0.1)
    matt = box((1.95, 1.05, 0.25), (0.05, 0, -0.17), M_candy('white'), 0.1)
    head = box((0.16, 1.1, 1.0), (-1.0, 0, -0.05), M_lacquer('lav'), 0.07)
    pillow = sph(0.3, (-0.62, 0, 0.05), M_candy('lav'), scale=(0.9, 1.3, 0.5))
    blanket = box((1.15, 1.12, 0.12), (0.4, 0, -0.03), M_candy('lav'), 0.06)
    zz = [slab([(-0.12, 0.1), (0.12, 0.1), (-0.12, -0.1), (0.12, -0.1)], 0.06, M_neon('amber', 5), loc=(0.3 + 0.28 * i, 0, 0.45 + 0.25 * i), bevel=0) for i in range(2)]
    group([base, matt, head, pillow, blanket], rot=(0, 0, R(-24)))

def i_espiral():
    pts = [(0.1 * t * math.cos(t), 0.04 * t, 0.1 * t * math.sin(t)) for t in [i * 0.3 for i in range(45)]]
    group([tube(pts, 0.1, M_candy('cyan'), res=8), sph(0.13, (0, 0, 0), M_neon('lav', 5))], rot=TILT, scale=1.05)

def i_som():
    body = box((0.45, 0.6, 0.65), (-0.6, 0, 0), M_lacquer('cyan'), 0.08)
    cone = slab([(-0.4, 0.3), (0.2, 0.7), (0.2, -0.7), (-0.4, -0.3)], 0.6, M_candy('cyan'), loc=(-0.2, 0, 0), bevel=0.06)
    waves = [arc(0.2, 0, r, -45, 45, -0.05, 0.06, M_neon('cyan', 4 if i == 0 else 3)) for i, r in enumerate((0.45, 0.75))]
    group([body, cone, *waves], rot=TILT)

def i_microalerta():  # 🔔? (reservado)
    pass

def i_termometro():
    tube_ = cyl(0.22, 1.5, (0, 0, 0.25), M_glass('white'), bevel=0.12)
    bulb = sph(0.4, (0, 0, -0.72), M_candy('red'))
    liq = cyl(0.11, 1.0, (0, 0, -0.05), M_neon('red', 4), bevel=0.05)
    ticks = [box((0.16, 0.05, 0.04), (0.2, -0.2, 0.0 + 0.22 * i), M_lacquer(), 0.01) for i in range(4)]
    group([tube_, bulb, liq, *ticks], rot=(0, R(18), R(-15)))

def i_carona():
    body = box((2.0, 1.0, 0.5), (0, 0, -0.25), M_candy('amber'), 0.18)
    cab = box((1.1, 0.9, 0.5), (-0.1, 0, 0.18), M_lacquer('amber'), 0.18)
    win = box((0.9, 0.95, 0.28), (-0.1, 0, 0.2), M_glass('cyan'), 0.1)
    hp = [(x * 0.32, y * 0.32) for x, y in heart_pts()]
    h = slab(hp, 0.18, M_neon('pink', 5), loc=(0.55, -0.15, 0.6), bevel=0.04)
    group([body, cab, win, h, *wheels((-0.62, 0.62), -0.5)], rot=(0, 0, R(-32)), scale=0.95)

ICONS2 = {k[2:]: v for k, v in globals().items() if k.startswith('i_') and k != 'i_microalerta'}

if __name__ == '__main__':
    B.ICONS.clear(); B.ICONS.update(ICONS2)
    for n in (sys.argv[1:] or list(ICONS2)):
        try:
            B.render(n); print('ok', n, flush=True)
        except Exception as e:
            print('ERRO', n, repr(e), flush=True)
