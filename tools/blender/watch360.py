"""Dream Labs — đồng hồ dây da xoay 360° (mẫu "Thiên Trục" trong Phòng mẫu).

Dựng toàn bộ bằng code (không cần file .blend, không cần tải mô hình): vỏ thép tiện tròn, núm vặn khía,
vạch giờ đính nổi, kim dauphine, kính sapphire, dây da nâu có đường chỉ, khóa cài, đai giữ dây.
Bàn xoay quanh trục đứng, camera nghiêng xuống ~17°, đèn softbox studio cố định, nền liền mạch tông ấm.

Chạy (cần Blender 5.x, hoặc module bpy: pip install bpy):
  python  tools/blender/watch360.py -- [--size 1200] [--samples 160] [--frames 72] [--stills 0,9,18] [--cpu]
  blender -b -P tools/blender/watch360.py -- --size 1600 --samples 256      (máy có GPU NVIDIA: nhanh hơn nhiều)
Khung PNG ra tools/blender/out/watch360/NNN.png; rồi chạy tools/blender/watch360_pack.py để nén WebP vào img/real/watch-360/.
Khung đã có thì bỏ qua (chạy lại để render tiếp khi bị ngắt). Đơn vị cảnh: 1 = 1 cm.
"""
import os, sys, math, time, argparse
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--size', type=int, default=1200)
ap.add_argument('--samples', type=int, default=160)
ap.add_argument('--frames', type=int, default=72)
ap.add_argument('--stills', default='')
ap.add_argument('--start', type=float, default=-32.0, help='góc của khung đầu (độ)')
ap.add_argument('--out', default=os.path.join(HERE, 'out', 'watch360'))
ap.add_argument('--cpu', action='store_true')
ap.add_argument('--light', type=float, default=0.085)
ap.add_argument('--blend', default='', help='lưu thêm file .blend để mở xem')
A = ap.parse_args(argv)

# ------------------------------------------------------------------ dọn cảnh
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
TAU = math.tau


def obj_from(name, verts, faces, mat=None, smooth=True, sharp=None, mats=None, mat_idx=None, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    me.validate(clean_customdata=False)
    if smooth:
        me.shade_smooth()
        if sharp:
            me.set_sharp_from_angle(angle=math.radians(sharp))
    for m in (mats or ([mat] if mat else [])):
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set('material_index', np.asarray(mat_idx, dtype=np.int32))
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def revolve(profile, seg=160, axis='z'):
    """profile: [(r,h)] → mesh quanh trục (z cục bộ); điểm r=0 gộp thành 1 đỉnh."""
    V, F, ring = [], [], []
    for r, h in profile:
        if r < 1e-6:
            ring.append([len(V)]); V.append((0, 0, h))
        else:
            idx = []
            for k in range(seg):
                a = k / seg * TAU
                idx.append(len(V)); V.append((r * math.cos(a), r * math.sin(a), h))
            ring.append(idx)
    for a, b in zip(ring[:-1], ring[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(a) == 1:
                F.append((a[0], b[k], b[k2]))
            elif len(b) == 1:
                F.append((a[k], b[0], a[k2]))
            else:
                F.append((a[k], b[k], b[k2], a[k2]))
    return V, F


def sweep(P, Nn, Bn, sec_fn, cap=True):
    """Quét mặt cắt theo đường P (n×3). Nn: pháp tuyến (hướng 'trên' của mặt cắt), Bn: hướng ngang.
    sec_fn(i) → (m×2 điểm theo (ngang, trên), m×mã vật liệu cho cạnh i→i+1)."""
    V, F, M = [], [], []
    rings = []
    for i in range(len(P)):
        S, _ = sec_fn(i)
        idx = []
        for sx, sy in S:
            idx.append(len(V)); V.append(P[i] + Bn[i] * sx + Nn[i] * sy)
        rings.append(idx)
    _, mats = sec_fn(0)
    m = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(m):
            k2 = (k + 1) % m
            F.append((a[k], a[k2], b[k2], b[k])); M.append(mats[k])
    if cap:
        F.append(tuple(reversed(rings[0]))); M.append(1)
        F.append(tuple(rings[-1])); M.append(1)
    return V, F, M


def rrect(w, t, r, n=5, dome=0.0):
    """mặt cắt dây: chữ nhật bo góc, mặt trên hơi phồng. Trả (điểm, mã vật liệu: 0 mặt, 1 cạnh)."""
    pts, mats = [], []
    hw, ht = w / 2, t / 2
    corners = [(hw - r, ht - r, 0), (-hw + r, ht - r, 90), (-hw + r, -ht + r, 180), (hw - r, -ht + r, 270)]
    for ci, (cx, cy, a0) in enumerate(corners):
        for j in range(n + 1):
            a = math.radians(a0 + 90 * j / n)
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
            # mặt phẳng (trên/dưới) sau góc 0 và 2 → vật liệu 0; cạnh bên → 1
            mats.append(1 if j < n else (0 if ci in (0, 2) else 1))
    pts = np.array(pts)
    if dome:
        top = pts[:, 1] > 0
        pts[top, 1] += dome * (1 - (pts[top, 0] / hw) ** 2)
    return pts, mats


def catmull(pts, n):
    pts = np.asarray(pts, float)
    P = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    seg = len(pts) - 1
    for i in range(seg):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return np.array(out)


def resample(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, d[-1], step)
    s = np.r_[s, d[-1]]
    return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1), s


# ------------------------------------------------------------------ vật liệu
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def principled(name, color, metal=0.0, rough=0.5, coat=0.0, coat_rough=0.1, bump=None, rough_var=None, spec=0.5):
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_rough
    b.inputs['Specular IOR Level'].default_value = spec
    nt.links.new(b.outputs[0], out.inputs[0])
    if bump or rough_var:
        tc = nt.nodes.new('ShaderNodeTexCoord')
    if bump:
        scale, strength = bump
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = 0.01
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if rough_var:
        sc, lo, hi = rough_var
        nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = sc
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        nt.links.new(nz2.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


STEEL = principled('steel', (0.80, 0.80, 0.81), metal=1, rough=0.09)
STEEL_B = principled('steel_brushed', (0.72, 0.72, 0.73), metal=1, rough=0.32, rough_var=(60, 0.26, 0.38))
STEEL_D = principled('steel_hands', (0.42, 0.43, 0.45), metal=1, rough=0.12)
DIAL = principled('dial', (0.80, 0.795, 0.775), rough=0.62, spec=0.3)
PRINT = principled('print', (0.035, 0.035, 0.04), rough=0.5)
LEATHER = principled('leather', (0.034, 0.0125, 0.006), rough=0.42, coat=0.45, coat_rough=0.28, bump=(55, 0.22), rough_var=(18, 0.36, 0.52))
EDGE = principled('leather_edge', (0.014, 0.006, 0.0035), rough=0.36, coat=0.4, coat_rough=0.25)
THREAD = principled('thread', (0.085, 0.040, 0.020), rough=0.7, bump=(400, 0.4))
HOLE = principled('hole', (0.008, 0.004, 0.003), rough=0.9)

# kính sapphire: tia bóng đổ đi xuyên qua để mặt số vẫn sáng (không cần caustics)
GLASS, nt, out = node_mat('sapphire')
g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.77; g.inputs['Roughness'].default_value = 0.0
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
lp = nt.nodes.new('ShaderNodeLightPath')
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs[0])

# nền liền mạch: hơi lốm đốm rất nhẹ như giấy phông
GROUND = principled('backdrop', (0.395, 0.358, 0.352), rough=0.9, spec=0.2, bump=(3, 0.04))

# ------------------------------------------------------------------ đồng hồ (hệ cục bộ của vỏ: mặt số nhìn +z, 12 giờ +y, 3 giờ +x)
rig = bpy.data.objects.new('turntable', None); scn.collection.objects.link(rig)
case_root = bpy.data.objects.new('case_root', None); scn.collection.objects.link(case_root)
case_root.parent = rig
YC, ZC = -2.05, 3.31                                   # tâm vỏ trong hệ thế giới (trục xoay qua gốc)
case_root.location = (0, YC, ZC)
case_root.rotation_euler = (math.radians(90), 0, 0)     # z cục bộ → -y thế giới (nhìn về camera), y cục bộ → +z

R_CASE = 2.0
case_prof = [(1.27, -0.37), (1.33, -0.37), (1.50, -0.37), (1.52, -0.345),
             (1.70, -0.33), (1.86, -0.27), (1.95, -0.19), (1.99, -0.08), (2.005, 0.04), (2.0, 0.15),
             (1.985, 0.22), (1.955, 0.27), (1.93, 0.285), (1.90, 0.30), (1.86, 0.33), (1.82, 0.345),
             (1.79, 0.35), (1.775, 0.345), (1.765, 0.33), (1.755, 0.14), (1.6, 0.12)]
v, f = revolve(case_prof, 192)
case = obj_from('case', v, f, STEEL, sharp=38, parent=case_root)
# vòng khắc mặt đáy (chải xước tròn)
v, f = revolve([(0, -0.425), (1.18, -0.42), (1.24, -0.41), (1.29, -0.385), (1.29, -0.36)], 160)
obj_from('caseback', v, f, STEEL_B, sharp=40, parent=case_root)

# mặt số + vành rehaut
v, f = revolve([(0, 0.12), (1.58, 0.12), (1.60, 0.125), (1.755, 0.25)], 160)
obj_from('dial', v, f, DIAL, sharp=20, parent=case_root)


def box(cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    V = [(cx + x * hx, cy + y * hy, cz + z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F


def merge(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V += list(v); F += [tuple(i + off for i in ff) for ff in f]; off += len(v)
    return V, F


def rot2(v, a, about=(0, 0)):
    c, s = math.cos(a), math.sin(a)
    return [(c * x - s * y, s * x + c * y, z) for x, y, z in v]


def bevel(ob, w, seg=2):
    md = ob.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    return md


# vạch giờ đính nổi (thép bóng), 12 giờ là vạch đôi
parts = []
for k in range(12):
    a = -k / 12 * TAU
    if k == 0:
        for dx in (-0.05, 0.05):
            v, f = box(dx, 1.255, 0.142, 0.055, 0.30, 0.04); parts.append((rot2(v, a), f))
    else:
        v, f = box(0, 1.26, 0.142, 0.06 if k % 3 == 0 else 0.05, 0.28 if k % 3 == 0 else 0.22, 0.04)
        parts.append((rot2(v, a), f))
idx = obj_from('indices', *merge(parts), STEEL_D, smooth=False, parent=case_root); bevel(idx, 0.008)
# vạch phút in
parts = []
for k in range(60):
    if k % 5 == 0:
        continue
    v, f = box(0, 1.53, 0.1215, 0.011, 0.07, 0.002); parts.append((rot2(v, -k / 60 * TAU), f))
obj_from('minute_track', *merge(parts), PRINT, smooth=False, parent=case_root)

# chữ CONCEPT rất nhỏ dưới số 12
cu = bpy.data.curves.new('logo', 'FONT'); cu.body = 'CONCEPT'
try:
    cu.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', 'PlayfairDisplay-Regular.ttf'))
except Exception:
    pass
cu.size = 0.118; cu.space_character = 1.55; cu.align_x = 'CENTER'; cu.extrude = 0.001
tob = bpy.data.objects.new('logo_tmp', cu); scn.collection.objects.link(tob)
dg = bpy.context.evaluated_depsgraph_get()
tme = bpy.data.meshes.new_from_object(tob.evaluated_get(dg))
bpy.data.objects.remove(tob)
logo = bpy.data.objects.new('logo', tme); scn.collection.objects.link(logo)
logo.parent = case_root; logo.location = (0, 0.58, 0.122); tme.materials.append(PRINT)


# kim dauphine (giờ 10:09)
def hand(L, w, tail, th, z):
    P2 = [(0, -tail), (w * 0.55, -tail * 0.4), (w, 0.0), (w * 0.62, L * 0.62), (0, L), (-w * 0.62, L * 0.62), (-w, 0.0), (-w * 0.55, -tail * 0.4)]
    n = len(P2)
    V = [(x, y, z) for x, y in P2] + [(x, y, z + th) for x, y in P2]
    V.append((0, L * 0.35, z + th * 1.9))          # sống kim nổi giữa
    F = [tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    top = 2 * n
    F += [(n + i, n + (i + 1) % n, top) for i in range(n)]
    return V, F


def place_hand(name, L, w, tail, th, z, ang):
    v, f = hand(L, w, tail, th, z)
    ob = obj_from(name, rot2(v, -math.radians(ang)), f, STEEL_D, smooth=False, parent=case_root)
    bevel(ob, 0.004, 1)
    return ob


place_hand('hour', 0.98, 0.062, 0.16, 0.022, 0.17, (10 + 9 / 60) / 12 * 360)
place_hand('minute', 1.46, 0.052, 0.18, 0.02, 0.205, 9.5 / 60 * 360)
v, f = box(0, 0.55, 0.245, 0.012, 1.95, 0.01)
obj_from('second', rot2(v, -math.radians(212)), f, STEEL_D, smooth=False, parent=case_root)
v, f = revolve([(0, 0.262), (0.05, 0.26), (0.07, 0.245), (0.07, 0.15), (0, 0.15)], 48)
obj_from('cap', v, f, STEEL_D, sharp=40, parent=case_root)

# kính sapphire hơi vòm
v, f = revolve([(0, 0.385), (0.9, 0.38), (1.5, 0.37), (1.79, 0.352), (1.79, 0.33), (1.5, 0.34), (0, 0.345)], 160)
obj_from('crystal', v, f, GLASS, sharp=50, parent=case_root)

# núm vặn khía ở 3 giờ
V, F = [], []
segs, rings = 96, [(1.95, 0.12), (2.10, 0.12), (2.10, 0.27), (2.12, 0.285), (2.36, 0.285), (2.40, 0.25), (2.41, 0.12), (2.41, 0)]
ring_idx = []
for x, r in rings:
    idx_r = []
    for k in range(segs):
        a = k / segs * TAU
        rr = r if (r < 0.2 or x > 2.38) else r + 0.012 * math.cos(24 * a)   # khía
        idx_r.append(len(V)); V.append((x, rr * math.cos(a), 0.02 + rr * math.sin(a)))
    ring_idx.append(idx_r)
for a, b in zip(ring_idx[:-1], ring_idx[1:]):
    for k in range(segs):
        k2 = (k + 1) % segs
        F.append((a[k], a[k2], b[k2], b[k]))
obj_from('crown', V, F, STEEL, sharp=50, parent=case_root)

# 4 càng dây (lugs), hơi cụp về sau
parts = []
for sy in (1, -1):
    for sx in (1, -1):
        v, f = box(sx * 1.17, sy * 1.98, -0.05, 0.34, 1.0, 0.42)
        v = [(x, y, z - 0.13 * max(0, (abs(y) - 1.6)) / 0.9 * 1.0) for x, y, z in v]
        parts.append((v, f))
lugs = obj_from('lugs', *merge(parts), STEEL, smooth=False, parent=case_root)
bevel(lugs, 0.07, 3)
lugs.modifiers.new('sub', 'SUBSURF').levels = 1

# ------------------------------------------------------------------ dây da (hệ thế giới, trước khi xoay bàn): vòng trong mặt phẳng YZ
W0, TH = 2.0, 0.34
ctrl = [(0.25, 2.2), (0.62, 2.78), (1.4, 3.1), (2.4, 3.15), (3.32, 2.86), (4.0, 2.12), (4.36, 1.0), (4.46, 0.0),
        (4.36, -1.0), (4.0, -2.12), (3.32, -2.86), (2.4, -3.15), (1.4, -3.1), (0.62, -2.78), (0.25, -2.2)]
P2 = catmull(ctrl, 40)
P2, S = resample(P2, 0.05)
P = np.stack([np.zeros(len(P2)), YC + P2[:, 0], ZC + P2[:, 1]], 1)
Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
X = np.array([1.0, 0, 0])
Nn = np.cross(Tn, X)
cen = np.array([0, YC + 2.4, ZC])
if np.mean(np.sum((P - cen) * Nn, 1)) < 0:
    Nn = -Nn
Bn = np.tile(X, (len(P), 1))
L = S[-1]
iB = int(np.argmin(np.abs(P2[:, 1])))       # khóa ở giữa phía sau
sB = S[iB]


def width_at(s):
    u = min(s, L - s) / (L / 2)          # 0 ở càng → 1 ở khóa
    return W0 - 0.18 * u ** 0.8


def strap_sec(i):
    w = width_at(S[i])
    th = TH + 0.06 * max(0, 1 - min(S[i], L - S[i]) / 2.5)   # dày hơn gần càng (độn)
    return rrect(w, th, 0.09, 4, dome=0.035)


v, f, mi = sweep(P, Nn, Bn, strap_sec)
obj_from('strap', v, f, mats=[LEATHER, EDGE], mat_idx=mi, parent=rig)

# đuôi dây vắt ra ngoài qua khóa, lên phía 12 giờ, đầu bo tròn
s0, s1 = sB - 3.3, sB + 0.05
sel = np.where((S >= s0) & (S <= s1))[0]
OFF = TH + 0.02
Pt = P[sel] + Nn[sel] * OFF


def tail_sec(j):
    i = sel[j]; d = S[i] - s0
    w = width_at(S[i]) * 0.985
    if d < 0.6:
        w *= math.sqrt(max(0.03, 1 - ((0.6 - d) / 0.6) ** 2))
    return rrect(max(w, 0.2), TH * 0.92, min(0.09, w / 2 - 0.01), 4, dome=0.03)


v, f, mi = sweep(Pt, Nn[sel], Bn[sel], tail_sec)
obj_from('tail', v, f, mats=[LEATHER, EDGE], mat_idx=mi, parent=rig)


def at(s):
    i = int(np.clip(np.searchsorted(S, s), 0, len(S) - 1)); return P[i], Tn[i], Nn[i]


# lỗ dây trên đuôi
parts = []
for s in (sB - 1.95, sB - 2.5):
    p, t, n = at(s)
    c = p + n * (OFF + TH * 0.46 + 0.035)
    ring = [c + X * 0.065 * math.cos(a) + t * 0.045 * math.sin(a) for a in np.linspace(0, TAU, 20, endpoint=False)]
    parts.append((ring + [c], [(k, (k + 1) % 20, 20) for k in range(20)]))
obj_from('holes', *merge(parts), HOLE, smooth=False, parent=rig)

# khóa cài: khung thép bo góc (mặt cắt tròn), nghiêng từ thanh xa (trên đuôi) xuống bản lề
seg_s = np.linspace(sB - 0.18, sB + 0.95, 60)
hw_b, rc = 1.16, 0.32
path = []
# đường chữ nhật bo góc trong toạ độ (ngang x, dọc s)
def rr_path(n=18):
    pts = []
    cs = [(hw_b - rc, seg_s[-1] - rc, 0), (-hw_b + rc, seg_s[-1] - rc, 90), (-hw_b + rc, seg_s[0] + rc, 180), (hw_b - rc, seg_s[0] + rc, 270)]
    for cx, cy, a0 in cs:
        for j in range(n):
            a = math.radians(a0 + 90 * j / n); pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return pts
BP = []
for x, s in rr_path():
    p, t, n = at(s)
    u = (s - seg_s[0]) / (seg_s[-1] - seg_s[0])
    off = (TH / 2 + OFF + TH * 0.46 + 0.1) * (1 - u) + (TH / 2 + 0.11) * u
    BP.append(p + X * x + n * off)
BP = np.array(BP)
Tb = np.roll(BP, -1, 0) - np.roll(BP, 1, 0); Tb /= np.linalg.norm(Tb, axis=1)[:, None]
_, _, nmid = at(sB)
Nb = np.cross(Tb, nmid); Nb /= np.linalg.norm(Nb, axis=1)[:, None]
Bb = np.cross(Nb, Tb)
circ = [(0.085 * math.cos(a), 0.085 * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]
V, F = [], []
for i in range(len(BP)):
    for cx, cy in circ:
        V.append(BP[i] + Nb[i] * cx + Bb[i] * cy)
m = len(circ)
for i in range(len(BP)):
    i2 = (i + 1) % len(BP)
    for k in range(m):
        k2 = (k + 1) % m
        F.append((i * m + k, i * m + k2, i2 * m + k2, i2 * m + k))
obj_from('buckle', V, F, STEEL, parent=rig)
# lưỡi gà
pa, ta, na = at(seg_s[-1]); pb, tb_, nb = at(sB - 0.05)
a_ = pa + na * (TH / 2 + 0.11); b_ = pb + nb * (TH / 2 + OFF + TH * 0.46 + 0.03)
d = b_ - a_; Ld = np.linalg.norm(d); d /= Ld
u_ = np.cross(d, X); u_ /= np.linalg.norm(u_)
V, F = [], []
for j, tt in enumerate(np.linspace(0, 1, 12)):
    c = a_ + d * Ld * tt
    for a in np.linspace(0, TAU, 10, endpoint=False):
        V.append(c + X * 0.05 * math.cos(a) + u_ * 0.04 * math.sin(a))
for j in range(11):
    for k in range(10):
        k2 = (k + 1) % 10
        F.append((j * 10 + k, j * 10 + k2, (j + 1) * 10 + k2, (j + 1) * 10 + k))
obj_from('tongue', V, F, STEEL, parent=rig)

# đai giữ dây (keeper) quanh cả dây và đuôi
sk = sB - 1.25
idxs = np.where(np.abs(S - sk) < 0.26)[0]
Pk = P[idxs] + Nn[idxs] * (OFF / 2)
def keeper_sec(j):
    w = width_at(S[idxs[j]]) + 0.1
    pts, _ = rrect(w, TH + OFF + TH * 0.92 + 0.08, 0.14, 5)
    inner = pts * np.array([(w - 0.1) / w, 0.82])
    return pts, [0] * len(pts)
# vành ống: hai lớp (ngoài + trong) nối ở hai đầu
Vk, Fk = [], []
ro, ri = [], []
for j in range(len(idxs)):
    pts, _ = keeper_sec(j)
    w = width_at(S[idxs[j]]) + 0.1
    inn, _ = rrect(w - 0.12, TH + OFF + TH * 0.92 - 0.02, 0.1, 5)
    a_r, b_r = [], []
    for sx, sy in pts:
        a_r.append(len(Vk)); Vk.append(Pk[j] + X * sx + Nn[idxs[j]] * sy)
    for sx, sy in inn:
        b_r.append(len(Vk)); Vk.append(Pk[j] + X * sx + Nn[idxs[j]] * sy)
    ro.append(a_r); ri.append(b_r)
mk = len(ro[0])
for j in range(len(idxs) - 1):
    for k in range(mk):
        k2 = (k + 1) % mk
        Fk.append((ro[j][k], ro[j][k2], ro[j + 1][k2], ro[j + 1][k]))
        Fk.append((ri[j][k], ri[j + 1][k], ri[j + 1][k2], ri[j][k2]))
for j in (0, len(idxs) - 1):
    for k in range(mk):
        k2 = (k + 1) % mk
        q = (ro[j][k], ri[j][k], ri[j][k2], ro[j][k2])
        Fk.append(q if j else q[::-1])
obj_from('keeper', Vk, Fk, mats=[LEATHER], parent=rig)

# đường chỉ khâu: hạt chỉ dài nằm dọc hai mép, mặt ngoài và mặt trong
def stitch_mesh(centers, tangents, normals, ln=0.075, r=0.018):
    V, F = [], []
    nu, nv = 8, 5
    for c, t, n in zip(centers, tangents, normals):
        b = np.cross(t, n)
        base = len(V)
        for i in range(nv + 1):
            th = math.pi * i / nv
            for j in range(nu):
                ph = TAU * j / nu
                V.append(c + t * (ln / 2) * math.cos(th) + (b * math.cos(ph) * r + n * math.sin(ph) * r * 0.7) * math.sin(th))
        for i in range(nv):
            for j in range(nu):
                j2 = (j + 1) % nu
                F.append((base + i * nu + j, base + i * nu + j2, base + (i + 1) * nu + j2, base + (i + 1) * nu + j))
    return V, F


C, Tt, Nl = [], [], []
pitch = 0.125
for s in np.arange(0.35, L - 0.35, pitch):
    i = int(np.searchsorted(S, s)); i = min(i, len(S) - 1)
    if abs(s - sB) < 1.05 or abs(s - sk) < 0.3:                 # dưới khóa / đai thì không cần
        continue
    w = width_at(s); th = TH + 0.06 * max(0, 1 - min(s, L - s) / 2.5)
    for side in (1, -1):
        for face in (1, -1):
            off = face * (th / 2 + (0.035 if face > 0 else 0) * (1 - ((w / 2 - 0.15) / (w / 2)) ** 2) - 0.004)
            C.append(P[i] + X * side * (w / 2 - 0.15) + Nn[i] * off); Tt.append(Tn[i]); Nl.append(Nn[i] * face)
# chỉ trên đuôi
for s in np.arange(s0 + 0.55, sB - 1.6, pitch):
    i = int(np.searchsorted(S, s))
    w = width_at(s) * 0.985
    for side in (1, -1):
        C.append(P[i] + Nn[i] * (OFF + TH * 0.46 + 0.02) + X * side * (w / 2 - 0.15)); Tt.append(Tn[i]); Nl.append(Nn[i])
obj_from('stitches', *stitch_mesh(np.array(C), np.array(Tt), np.array(Nl)), THREAD, parent=rig)

# ------------------------------------------------------------------ studio
gv = [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)]
obj_from('backdrop', gv, [(0, 1, 2, 3)], GROUND, smooth=False)

world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.62, 0.58, 0.57, 1); bg.inputs[1].default_value = 0.06


def area(name, loc, size, power, color=(1, 1, 1), target=(0, 0, 3.3), shape='RECTANGLE', size_y=None, spread=180):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
    ld.shape = shape; ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld); scn.collection.objects.link(ob); ob.location = loc
    d = np.array(target) - np.array(loc)
    ob.rotation_euler = mathutils_track(d)
    return ob


def mathutils_track(d):
    import mathutils
    return mathutils.Vector(d).to_track_quat('-Z', 'Y').to_euler()


K = A.light
area('key', (-38, -34, 52), 60, 1.15e6 * K, (1.0, 0.97, 0.93), size_y=42)        # softbox chính trên-trái-trước
area('fill', (52, -30, 16), 70, 3.2e5 * K, (0.95, 0.97, 1.0), size_y=50)          # tấm hắt phải
area('top', (0, 6, 70), 50, 6.5e5 * K, (1, 1, 1), size_y=50)                      # đèn đỉnh: bóng mềm dưới vật
area('rim', (16, 48, 28), 30, 3.4e5 * K, (1.0, 0.95, 0.9), size_y=14)             # viền sau
area('strip', (-46, 10, 18), 8, 1.4e5 * K, (1, 1, 1), size_y=50)                  # dải sáng dọc cho thép

# camera: nghiêng xuống 17°, tiêu cự 90mm
import mathutils
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 90; cam_d.sensor_width = 36
cam_d.clip_start = 1; cam_d.clip_end = 2000
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 11
cam = bpy.data.objects.new('cam', cam_d); scn.collection.objects.link(cam); scn.camera = cam
tgt = mathutils.Vector((0, 0, 3.35)); tilt = math.radians(17); dist = 30.5
cam.location = tgt + mathutils.Vector((0, -dist * math.cos(tilt), dist * math.sin(tilt)))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.focus_distance = dist

# ------------------------------------------------------------------ render
r = scn.render
r.engine = 'CYCLES'
r.resolution_x = r.resolution_y = A.size; r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.film_transparent = False
cy = scn.cycles
cy.samples = A.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try:
    cy.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.transparent_max_bounces = 8
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 0.5
cy.device = 'CPU'
if not A.cpu:
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL'):
            try:
                pr.compute_device_type = kind; pr.get_devices()
                if any(d.type == kind for d in pr.devices):
                    for d in pr.devices:
                        d.use = d.type == kind
                    cy.device = 'GPU'; break
            except Exception:
                continue
    except Exception:
        pass
scn.view_settings.view_transform = 'AgX'
try:
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scn.view_settings.exposure = 0.0

print(f'[watch360] thiết bị: {cy.device} · {A.size}px · {A.samples} sample · {A.frames} khung', flush=True)
if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend))

os.makedirs(A.out, exist_ok=True)
todo = [int(x) for x in A.stills.split(',') if x.strip()] if A.stills else list(range(A.frames))
t_all = time.time()
for n, i in enumerate(todo):
    fp = os.path.join(A.out, f'{i + 1:03d}.png')
    if os.path.exists(fp) and not A.stills:
        continue
    rig.rotation_euler = (0, 0, math.radians(A.start + i * 360.0 / A.frames))
    r.filepath = fp
    t = time.time()
    bpy.ops.render.render(write_still=True)
    el = time.time() - t
    left = (len(todo) - n - 1) * el / 60
    print(f'[watch360] khung {i + 1}/{A.frames}: {el:.1f}s · còn ~{left:.0f} phút', flush=True)
print(f'[watch360] xong sau {(time.time() - t_all) / 60:.1f} phút', flush=True)
