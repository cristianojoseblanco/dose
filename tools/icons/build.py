"""Ícones 3D do Suporte — estilo "laca escura + núcleo neon".
Uso: python3 build.py [nome ...]   (sem nome = todos)
Saída: out/<nome>.png (RGBA, 256px)"""
import bpy, math, sys, os
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw')
os.makedirs(OUT, exist_ok=True)
RES = 256

# paleta do app
C = dict(mint=(0.25, 1.0, 0.72), cyan=(0.2, 0.85, 1.0), pink=(1.0, 0.25, 0.55),
         lav=(0.62, 0.5, 1.0), amber=(1.0, 0.68, 0.18), red=(1.0, 0.22, 0.3), white=(0.92, 0.94, 1.0))

def srgb2lin(c):
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

# ---------------------------------------------------------------- cena
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 56
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = RES
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.012, 0.014, 0.04, 1); bg.inputs[1].default_value = 1.0
    # câmera 3/4 de cima
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.1
    co = bpy.data.objects.new('cam', cam); s.collection.objects.link(co); s.camera = co
    co.location = (0, -6, 4.2); look(co, (0, 0, 0.05))
    # luzes: chave branca suave + recortes ciano (esq) e magenta (dir)
    area('key', (1.5, -3.5, 5), 900, (1, 0.97, 0.95), 3.5)
    area('fill', (-4, -3, 1.5), 180, (0.75, 0.85, 1), 3)
    area('rimL', (-3.2, 3, 2.2), 700, srgb2lin(C['cyan']), 2)
    area('rimR', (3.2, 3, 2.2), 600, srgb2lin(C['pink']), 2)
    area('top', (0, 1, 6), 250, (0.8, 0.8, 1), 4)

def look(o, t):
    d = Vector(t) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def area(n, loc, power, col, size):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = power; l.color = col; l.size = size
    o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = loc; look(o, (0, 0, 0))

# ---------------------------------------------------------------- materiais
_mats = {}
def M_lacquer(tint=None):
    """corpo: laca azul-noite com verniz, levemente tingida pela cor do ícone"""
    k = ('lac', tint)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('lac'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    base = (0.035, 0.04, 0.11)
    if tint:
        t = srgb2lin(C[tint]); base = tuple(b * 0.75 + tt * 0.06 for b, tt in zip(base, t))
    p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Roughness'].default_value = 0.32
    p.inputs['Coat Weight'].default_value = 1.0
    p.inputs['Coat Roughness'].default_value = 0.04
    p.inputs['Metallic'].default_value = 0.0
    _mats[k] = m; return m

def M_candy(col):
    """peça colorida brilhante (não emissiva)"""
    k = ('candy', col)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('candy'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    c = srgb2lin(C[col]); p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Roughness'].default_value = 0.25; p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.05
    p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = 0.12
    _mats[k] = m; return m

def M_neon(col, s=6.0):
    """núcleo aceso: emissão forte (vira brilho no pós)"""
    k = ('neon', col, s)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('neon'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    c = srgb2lin(C[col]); p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = s * 0.42
    p.inputs['Roughness'].default_value = 0.4
    _mats[k] = m; return m

def M_glass(col):
    """vidro fumê colorido"""
    k = ('glass', col)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new('glass'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    c = srgb2lin(C[col]); p.inputs['Base Color'].default_value = (*[0.35 + 0.65 * x for x in c], 1)
    p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.08; p.inputs['IOR'].default_value = 1.45
    _mats[k] = m; return m

# ---------------------------------------------------------------- formas
def _fin(o, mat, bevel=0.0, seg=4, smooth=True, sub=0):
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    if sub:
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat) if o.type in ('MESH', 'CURVE') else None
    return o

def box(size, loc=(0, 0, 0), mat=None, bevel=0.12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    return _fin(o, mat, bevel, 5)

def cyl(r, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0), bevel=0.05, v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object
    return _fin(o, mat, bevel, 4)

def sph(r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24); o = bpy.context.object
    o.scale = scale; return _fin(o, mat)

def tor(R, r, loc=(0, 0, 0), mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=72, minor_segments=24)
    return _fin(bpy.context.object, mat)

def tube(pts, r, mat, cyclic=False, res=12):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.resolution_u = res
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); return o

def slab(pts2d, depth, mat, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), bevel=0.04):
    """polígono 2D extrudado (em XZ, de frente pra câmera); chanfro via modificador (sem pontas nas cúspides)"""
    cu = bpy.data.curves.new('s', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts2d) - 1); sp.use_cyclic_u = True
    for p, (x, y) in zip(sp.points, pts2d): p.co = (x, y, 0, 1)
    o = bpy.data.objects.new('s', cu); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 5; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(50)
    b.use_clamp_overlap = True; b.harden_normals = False
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o

def group(objs, rot=(0, 0, 0), loc=(0, 0, 0), scale=1):
    e = bpy.data.objects.new('g', None); bpy.context.scene.collection.objects.link(e)
    for o in objs: o.parent = e
    e.rotation_euler = rot; e.location = loc; e.scale = (scale,) * 3; return e

def shadow():
    """sombra de contato: plano 'shadow catcher' sob o objeto"""
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.95)); o = bpy.context.object
    o.is_shadow_catcher = True; return o

R = math.radians
FACE = (R(90), 0, 0)  # deixa um 'slab' de frente pra câmera

# ---------------------------------------------------------------- ícones
def i_remedios():
    L, A = M_lacquer('mint'), M_neon('mint', 4)
    a = cyl(0.42, 0.9, (0, 0, 0.45), A, bevel=0); b = cyl(0.42, 0.9, (0, 0, -0.45), L, bevel=0)
    ca = sph(0.42, (0, 0, 0.9), A); cb = sph(0.42, (0, 0, -0.9), L)
    band = tor(0.43, 0.035, (0, 0, 0), M_candy('white'))
    group([a, b, ca, cb, band], rot=(R(10), R(-52), R(18)))

def i_hoje():
    L = M_lacquer('amber')
    d = cyl(1.05, 0.32, mat=L, rot=FACE, bevel=0.1)
    ring = tor(0.86, 0.05, (0, -0.17, 0), M_neon('amber', 5), rot=FACE)
    h1 = box((0.12, 0.08, 0.6), (0, -0.2, 0.26), M_candy('white'), 0.04)
    h2 = box((0.48, 0.08, 0.12), (0.22, -0.2, 0), M_candy('white'), 0.04)
    c = cyl(0.09, 0.1, (0, -0.22, 0), M_neon('amber', 6), rot=FACE, bevel=0.02)
    ticks = [box((0.07, 0.06, 0.16), (0.68 * math.sin(R(a)), -0.2, 0.68 * math.cos(R(a))), M_candy('amber'), 0.02, rot=(0, R(a), 0)) for a in range(0, 360, 90)]
    group([d, ring, h1, h2, c, *ticks], rot=(R(-8), 0, R(-18)))

def i_calendario():
    L = M_lacquer('cyan')
    body = box((1.9, 0.4, 1.7), (0, 0, -0.1), L, 0.16)
    top = box((1.92, 0.42, 0.42), (0, 0, 0.62), M_neon('cyan', 3.2), 0.14)
    rings = [tor(0.12, 0.045, (x, 0, 0.88), M_candy('white'), rot=(0, R(90), 0)) for x in (-0.5, 0.5)]
    dots = []
    for j, z in enumerate((0.15, -0.25, -0.62)):
        for i, x in enumerate((-0.55, -0.18, 0.18, 0.55)):
            hot = (j == 1 and i == 2)
            dots.append(box((0.24, 0.08, 0.22), (x, -0.22, z), M_neon('pink', 5) if hot else M_candy('lav'), 0.05))
    group([body, top, *rings, *dots], rot=(0, 0, R(-20)))

def i_consultas():
    L = M_lacquer('lav')
    board = box((1.5, 0.3, 1.9), (0, 0, -0.05), L, 0.16)
    clip = box((0.7, 0.36, 0.3), (0, 0, 0.92), M_candy('white'), 0.1)
    cr1 = box((0.24, 0.12, 0.8), (0, -0.2, 0.1), M_neon('lav', 5), 0.06)
    cr2 = box((0.8, 0.12, 0.24), (0, -0.2, 0.1), M_neon('lav', 5), 0.06)
    lines = [box((w, 0.06, 0.08), (-0.6 + w / 2, -0.17, z), M_candy('white'), 0.03) for w, z in ((0.9, -0.5), (0.6, -0.72))]
    group([board, clip, cr1, cr2, *lines], rot=(0, 0, R(-20)))

def i_modelos():
    core = sph(0.3, mat=M_neon('pink', 6))
    rings = [tor(1.0, 0.055, mat=M_candy(c), rot=(R(70), 0, R(a))) for c, a in (('cyan', 0), ('lav', 60), ('mint', 120))]
    els = [sph(0.11, (math.cos(R(t)) * 1.0, math.sin(R(t)) * 1.0 * math.cos(R(70)), math.sin(R(t)) * math.sin(R(70))), M_neon(c, 5)) for c, t in (('cyan', 30), ('lav', 200), ('mint', 300))]
    # posições das bolinhas seguindo a rotação de cada anel
    for e, a in zip(els, (0, 60, 120)):
        v = Vector(e.location); v.rotate(__import__('mathutils').Euler((0, 0, R(a)))); e.location = v
    shell = sph(0.48, mat=M_glass('pink'))
    group([core, shell, *rings, *els], rot=(R(-15), 0, 0))

def heart_pts(n=64, s=1.0):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 17 * s, y / 17 * s + 0.12))
    pts[0] = (0, pts[0][1] - 0.12)
    return pts

def i_condicoes():
    h = slab(heart_pts(), 0.5, M_lacquer('pink'), bevel=0.09)
    ecg = [(-0.95, -0.36, 0), (-0.4, -0.36, 0), (-0.22, -0.36, 0.35), (0.0, -0.36, -0.42), (0.2, -0.36, 0.2), (0.38, -0.36, 0), (0.95, -0.36, 0)]
    pts = [(x, y, z + 0.05) for x, y, z in ecg]
    cu = bpy.data.curves.new('e', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.065; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    e = bpy.data.objects.new('e', cu); bpy.context.scene.collection.objects.link(e); cu.materials.append(M_neon('pink', 6))
    group([h, e], rot=(0, 0, R(-16)))

def i_historico():
    cards = []
    for i, c in enumerate(('lav', 'cyan', 'mint')):
        cards.append(box((1.6, 0.16, 1.1), (0.18 * (i - 1), 0.32 * (1 - i), 0.18 * (1 - i) - 0.05), M_lacquer(c), 0.12))
        cards.append(box((0.9, 0.05, 0.1), (0.18 * (i - 1) - 0.2, 0.32 * (1 - i) - 0.09, 0.18 * (1 - i) + 0.2), M_neon(c, 4 if i == 2 else 2), 0.03))
    group(cards, rot=(0, 0, R(-22)))

def i_urgencia():
    base = box((1.6, 1.2, 0.36), (0, 0, -0.62), M_lacquer('red'), 0.12)
    dome = sph(0.62, (0, 0, -0.42), M_glass('red'), scale=(1, 1, 1.2))
    core = sph(0.3, (0, 0, -0.2), M_neon('red', 8))
    rays = [box((0.09, 0.09, 0.34), (math.sin(R(a)) * 1.08, 0, math.cos(R(a)) * 1.08 - 0.25), M_neon('red', 6), 0.04, rot=(0, R(a), 0)) for a in (-60, -30, 0, 30, 60)]
    group([base, dome, core, *rays], rot=(0, 0, R(-10)), loc=(0, 0, 0.2))

def i_adicionar():
    a = box((0.42, 0.42, 1.7), mat=M_neon('mint', 3.5), bevel=0.18); b = box((1.7, 0.42, 0.42), mat=M_neon('mint', 3.5), bevel=0.18)
    group([a, b], rot=(R(-8), R(10), R(-22)))

def i_gastos():
    objs = []
    for i in range(4):
        objs.append(cyl(0.62, 0.17, (0.04 * math.sin(i * 2), 0.03 * math.cos(i * 3), -0.65 + i * 0.2), M_candy('amber'), bevel=0.05))
    objs.append(cyl(0.62, 0.17, (0.95, -0.2, -0.68), M_candy('amber'), bevel=0.05))
    objs.append(cyl(0.62, 0.17, (0.95, -0.2, -0.48), M_lacquer('amber'), bevel=0.05))
    objs.append(cyl(0.42, 0.04, (0.95, -0.2, -0.385), M_neon('amber', 4), bevel=0.01))
    objs.append(cyl(0.42, 0.04, (0.0, 0.0, -0.0), M_neon('amber', 4), bevel=0.01))
    group(objs, loc=(-0.4, 0, 0.35), rot=(0, 0, R(-20)))

def i_interacoes():
    a = sph(0.5, (-0.62, 0, 0.2), M_candy('cyan')); b = sph(0.42, (0.68, 0, -0.25), M_candy('pink'))
    c = sph(0.26, (0.05, 0, 0.82), M_candy('lav'))
    bonds = [tube([(-0.62, 0, 0.2), (0.68, 0, -0.25)], 0.08, M_neon('amber', 6)), tube([(-0.62, 0, 0.2), (0.05, 0, 0.82)], 0.06, M_lacquer())]
    group([a, b, c, *bonds], rot=(0, 0, R(-25)))

def i_bem():  # ondas do monitoramento
    objs = [box((2.0, 0.5, 1.6), (0, 0.1, 0), M_lacquer('mint'), 0.18)]
    pts = [(-0.75 + i * 0.1, -0.2, 0.32 * math.sin(i * 0.8) - 0.05) for i in range(16)]
    objs.append(tube(pts, 0.06, M_neon('mint', 6)))
    pts2 = [(-0.75 + i * 0.1, -0.2, 0.22 * math.sin(i * 0.8 + 2) - 0.1) for i in range(16)]
    objs.append(tube(pts2, 0.045, M_neon('cyan', 4)))
    group(objs, rot=(0, 0, R(-18)))

def i_cabeca():  # 🧠 estado emocional: nuvenzinha-mente com faísca
    objs = [sph(0.55, (x, 0, z), M_candy('lav')) for x, z in ((-0.45, 0), (0.1, 0.25), (0.55, -0.05), (0.0, -0.25), (-0.15, 0.2))]
    objs.append(sph(0.18, (0.1, -0.62, 0.05), M_neon('pink', 6)))
    objs += [tube([(0.1, -0.62, 0.05), (0.1 + 0.4 * math.cos(R(a)), -0.62, 0.05 + 0.4 * math.sin(R(a)))], 0.035, M_neon('pink', 5)) for a in (30, 90, 150)]
    group(objs, rot=(0, 0, R(-10)))

def i_corpo():  # 💪 halter
    bar = cyl(0.12, 2.0, mat=M_candy('white'), rot=(0, R(90), 0))
    w = [cyl(r, 0.24, (s * x, 0, 0), M_lacquer('mint') if r > 0.5 else M_neon('mint', 4), rot=(0, R(90), 0), bevel=0.05) for s in (-1, 1) for r, x in ((0.62, 0.62), (0.46, 0.88))]
    group([bar, *w], rot=(R(-10), R(-20), R(-25)))

def i_vitais():
    # gota (pressão/sangue) com onda
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        x = math.sin(t) * (1 - math.cos(t)) * 0.55; y = -math.cos(t) * 1.0
        pts.append((x * 1.3, -y * 0.95 - 0.05))
    d = slab(pts, 0.6, M_lacquer('red'), bevel=0.16)
    pts2 = [(-0.55, -0.5, -0.25), (-0.2, -0.5, -0.25), (-0.05, -0.5, 0.1), (0.12, -0.5, -0.55), (0.26, -0.5, -0.25), (0.55, -0.5, -0.25)]
    cu = bpy.data.curves.new('e', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.06; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts2) - 1)
    for p, c in zip(sp.points, pts2): p.co = (*c, 1)
    e = bpy.data.objects.new('e', cu); bpy.context.scene.collection.objects.link(e); cu.materials.append(M_neon('red', 6))
    group([d, e], rot=(0, 0, R(-14)))

def i_timeline():  # hélice de DNA
    objs = []
    for i in range(11):
        t = i / 10; z = -1.0 + 2.0 * t; a = t * math.pi * 2.2
        p1 = (0.55 * math.cos(a), 0.55 * math.sin(a), z); p2 = (-p1[0], -p1[1], z)
        objs += [sph(0.13, p1, M_neon('cyan', 4)), sph(0.13, p2, M_neon('pink', 4)), tube([p1, p2], 0.04, M_lacquer())]
    objs.append(tube([(0.55 * math.cos(i / 40 * math.pi * 2.2), 0.55 * math.sin(i / 40 * math.pi * 2.2), -1 + 2 * i / 40) for i in range(41)], 0.05, M_candy('cyan')))
    objs.append(tube([(-0.55 * math.cos(i / 40 * math.pi * 2.2), -0.55 * math.sin(i / 40 * math.pi * 2.2), -1 + 2 * i / 40) for i in range(41)], 0.05, M_candy('pink')))
    group(objs, rot=(0, R(30), R(10)), scale=0.95)

def i_padroes():  # lupa
    ring = tor(0.62, 0.13, (-0.25, 0, 0.25), M_lacquer('cyan'), rot=FACE)
    lens = cyl(0.55, 0.08, (-0.25, 0, 0.25), M_glass('cyan'), rot=FACE, bevel=0.02)
    glow = tor(0.5, 0.03, (-0.25, -0.12, 0.25), M_neon('cyan', 5), rot=FACE)
    h = cyl(0.14, 0.95, (0.48, 0, -0.5), M_candy('cyan'), rot=(R(90), R(45), 0) if False else (0, R(-45), 0), bevel=0.05)
    group([ring, lens, glow, h], rot=(R(10), 0, R(-15)))

def i_previsao():  # bola de cristal
    ball = sph(0.78, (0, 0, 0.22), M_glass('lav'))
    core = sph(0.34, (0, 0, 0.22), M_neon('lav', 7))
    stars = [sph(0.06, (x, -0.1, z), M_neon('cyan', 8)) for x, z in ((0.32, 0.55), (-0.38, 0.4), (0.25, -0.1))]
    base = cyl(0.62, 0.3, (0, 0, -0.62), M_lacquer('lav'), bevel=0.1)
    ring = tor(0.55, 0.04, (0, 0, -0.45), M_neon('lav', 4))
    group([ball, core, *stars, base, ring])

def i_rank():  # barras
    objs = []
    for i, (h, c) in enumerate(((0.7, 'lav'), (1.5, 'cyan'), (1.05, 'mint'))):
        x = -0.62 + i * 0.62
        objs.append(box((0.46, 0.46, h), (x, 0, -0.8 + h / 2), M_lacquer(c), 0.08))
        objs.append(box((0.48, 0.48, 0.12), (x, 0, -0.8 + h - 0.04), M_neon(c, 5), 0.05))
    objs.append(box((2.1, 0.8, 0.1), (0, 0, -0.85), M_lacquer(), 0.04))
    group(objs, rot=(0, 0, R(-24)), loc=(0, 0, 0.1))

def i_behcet():  # chama
    pts = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        r = 0.62 * (1 - math.sin(t)) ** 0.9 * 0.75 if False else None
    # chama: gota invertida com ondulação
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = math.sin(t) * (1 + math.cos(t)) * 0.48 * (1 + 0.12 * math.sin(3 * t)); y = math.cos(t) * 1.0
        pts.append((x, -y * 0.98 + 0.05))
    outer = slab(pts, 0.55, M_candy('pink'), bevel=0.14)
    inner = slab([(x * 0.5, (y + 0.05) * 0.5 - 0.42) for x, y in pts], 0.6, M_neon('amber', 6), loc=(0, -0.08, 0), bevel=0.1)
    group([outer, inner], rot=(0, 0, R(-12)))

def i_heds():  # elos de corrente (tecido conjuntivo)
    a = tor(0.48, 0.13, (-0.38, 0, 0.0), M_lacquer('lav'), rot=(R(90), 0, R(20)))
    b = tor(0.48, 0.13, (0.38, 0, 0.0), M_candy('lav'), rot=(0, 0, R(20)))
    s = [sph(0.08, (x, -0.2, z), M_neon('lav', 6)) for x, z in ((-0.9, 0.5), (0.85, -0.55))]
    group([a, b, *s], rot=(R(-20), 0, R(-15)))

def i_fibro():  # explosão de dor difusa
    core = sph(0.42, mat=M_neon('amber', 5))
    spikes = []
    import random; random.seed(3)
    for i in range(14):
        th = math.acos(1 - 2 * (i + 0.5) / 14); ph = math.pi * (1 + 5 ** 0.5) * i
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        o = cyl(0.11, 0.55, tuple(d * 0.65), M_candy('amber'), bevel=0.05)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); spikes.append(o)
        spikes.append(sph(0.1, tuple(d * 0.98), M_lacquer('amber')))
    group([core, *spikes], scale=0.95)

def i_tea():  # infinito (neurodiversidade)
    pts = [(1.0 * math.cos(t) / (1 + math.sin(t) ** 2) * 1.05, 0.25 * math.sin(2 * t), 1.0 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2) * 1.2)
           for t in [2 * math.pi * i / 48 for i in range(48)]]
    o = tube(pts, 0.17, M_candy('cyan'), cyclic=True)
    o2 = tube([(x, y - 0.0, z) for x, y, z in pts], 0.06, M_neon('lav', 5), cyclic=True); o2.location = (0, -0.16, 0)
    group([o, o2], rot=(0, 0, R(-12)))

def i_tdah():  # raio
    pts = [(-0.15, 1.0), (0.55, 1.0), (0.15, 0.18), (0.6, 0.18), (-0.35, -1.05), (-0.05, -0.12), (-0.5, -0.12)]
    a = slab(pts, 0.45, M_candy('amber'), bevel=0.08)
    b = slab([(x * 0.6, y * 0.6) for x, y in pts], 0.5, M_neon('amber', 6), loc=(0, -0.06, 0), bevel=0.04)
    group([a, b], rot=(0, 0, R(-14)))

def i_sintomas():  # régua/slider 0–10
    track = box((2.0, 0.34, 0.34), (0, 0, 0), M_lacquer('lav'), 0.16)
    fill = box((1.15, 0.36, 0.36), (-0.42, -0.01, 0), M_neon('amber', 4), 0.17)
    knob = sph(0.34, (0.2, -0.02, 0), M_candy('white'))
    ticks = [box((0.06, 0.06, 0.16), (-0.85 + i * 0.34, 0, -0.42), M_candy('lav'), 0.02) for i in range(6)]
    group([track, fill, knob, *ticks], rot=(R(-10), 0, R(-18)), loc=(0, 0, 0.15))

def i_sos():  # telefone
    body = box((0.95, 0.24, 1.8), (0, 0, 0), M_lacquer('pink'), 0.2)
    scr = box((0.75, 0.05, 1.35), (0, -0.12, 0.06), M_neon('pink', 2.2), 0.1)
    plus1 = box((0.1, 0.06, 0.42), (0, -0.16, 0.08), M_candy('white'), 0.03); plus2 = box((0.42, 0.06, 0.1), (0, -0.16, 0.08), M_candy('white'), 0.03)
    group([body, scr, plus1, plus2], rot=(0, R(14), R(-22)))


def i_caixa():  # caixa de remédio com cruz
    body = box((1.7, 0.9, 1.15), (0, 0, -0.15), M_lacquer('amber'), 0.12)
    lid = box((1.76, 0.96, 0.22), (0, 0, 0.5), M_candy('amber'), 0.08)
    c1 = box((0.18, 0.08, 0.6), (0, -0.48, -0.15), M_neon('amber', 5), 0.05); c2 = box((0.6, 0.08, 0.18), (0, -0.48, -0.15), M_neon('amber', 5), 0.05)
    group([body, lid, c1, c2], rot=(0, 0, R(-24)))

def i_pele():  # bisnaga de pomada
    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=1.6, vertices=64); t = bpy.context.object
    for v in t.data.vertices:
        if v.co.z > 0: v.co.y *= 0.18; v.co.x *= 1.12
    _fin(t, M_lacquer('pink'), 0.06)
    seal = box((1.0, 0.16, 0.14), (0, 0, 0.8), M_candy('pink'), 0.05)
    cap = cyl(0.26, 0.42, (0, 0, -1.0), M_candy('white'), bevel=0.08)
    band = tor(0.43, 0.035, (0, 0, -0.2), M_neon('pink', 5))
    lbl = box((0.5, 0.05, 0.08), (0, -0.4, 0.05), M_neon('pink', 3), 0.02)
    group([t, seal, cap, band, lbl], rot=(R(8), R(-38), R(-18)))

ICONS = {k[2:]: v for k, v in globals().items() if k.startswith('i_')}

def render(name):
    reset(); _mats.clear()
    ICONS[name]()
    bpy.context.scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    names = sys.argv[1:] or list(ICONS)
    for n in names:
        render(n); print('ok', n, flush=True)
