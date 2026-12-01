"""Dream Labs — bàn xoay 360° cho các mẫu "Thiết kế sản phẩm" (cùng chuẩn studio với watch360.py).

Mẫu (--item): headphone-white · headphone-black (tai nghe chụp tai) · vase-white (bộ ba bình gốm trắng) · vase-blue (bình cổ cao + tách cắt giác).
Dựng toàn bộ bằng code: vỏ nhựa nhám, đệm da có nếp gấp, lưới vải, thanh trượt kim loại, gốm men mờ có lòng trong, tách men hồng bên trong.
Không logo, không tên hãng. Bàn xoay quanh trục đứng, camera nghiêng ~17°, softbox cố định, nền liền mạch, bóng mềm dưới vật.

Chạy (Blender 5.x hoặc pip install bpy):
  python tools/blender/product360.py -- --item headphone-white [--size 1000] [--samples 128] [--frames 72] [--stills 0,12,24] [--cpu]
Khung PNG ra tools/blender/out/<item>/NNN.png → nén: python tools/blender/watch360_pack.py --src tools/blender/out/<item> --dst img/real/<item>-360
Khung đã có thì bỏ qua (chạy lại để render tiếp). Đơn vị: 1 = 1 cm.
"""
import os, sys, math, time, argparse
import numpy as np
import bpy, mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--item', required=True, choices=['headphone-white', 'headphone-black', 'vase-white', 'vase-blue'])
ap.add_argument('--size', type=int, default=1000)
ap.add_argument('--samples', type=int, default=128)
ap.add_argument('--frames', type=int, default=72)
ap.add_argument('--stills', default='')
ap.add_argument('--start', type=float, default=-30.0)
ap.add_argument('--out', default='')
ap.add_argument('--cpu', action='store_true')
ap.add_argument('--blend', default='')
A = ap.parse_args(argv)
A.out = A.out or os.path.join(HERE, 'out', A.item)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
TAU = math.tau


# ------------------------------------------------------------------ hình học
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


def revolve(profile, seg=160, close=False):
    """profile [(r,h)] quanh trục z cục bộ. Trả V, F, mã đoạn profile của từng mặt (để gán vật liệu)."""
    V, F, M, ring = [], [], [], []
    for r, h in profile:
        if r < 1e-6:
            ring.append([len(V)]); V.append((0, 0, h))
        else:
            idx = []
            for k in range(seg):
                a = k / seg * TAU
                idx.append(len(V)); V.append((r * math.cos(a), r * math.sin(a), h))
            ring.append(idx)
    pairs = list(zip(ring[:-1], ring[1:]))
    if close:
        pairs.append((ring[-1], ring[0]))
    for si, (a, b) in enumerate(pairs):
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
            M.append(si)
    return np.array(V, float), F, M


def sweep(P, Nn, Bn, sec_fn, cap=True):
    V, F, M, rings = [], [], [], []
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
    pts, mats = [], []
    hw, ht = w / 2, t / 2
    r = min(r, hw - 1e-3, ht - 1e-3)
    for ci, (cx, cy, a0) in enumerate([(hw - r, ht - r, 0), (-hw + r, ht - r, 90), (-hw + r, -ht + r, 180), (hw - r, -ht + r, 270)]):
        for j in range(n + 1):
            a = math.radians(a0 + 90 * j / n)
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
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
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return np.array(out)


def resample(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.r_[np.arange(0, d[-1], step), d[-1]]
    return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1)


def rbox(name, size, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=3):
    """hộp bo góc (bevel modifier) — nút bấm, khối bản lề."""
    me = bpy.data.meshes.new(name)
    sx, sy, sz = [s / 2 for s in size]
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = r; bv.segments = seg; bv.limit_method = 'NONE'
    me.shade_smooth()
    return ob


# ------------------------------------------------------------------ vật liệu
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')


def principled(name, color, metal=0.0, rough=0.5, coat=0.0, coat_rough=0.1, bump=None, rough_var=None, spec=0.5,
               sss=0.0, sss_r=(1, 0.8, 0.6), grad=None, speck=None, rings=None):
    """bump=(scale, strength[, stretch]) · grad=(màu dưới, z0, z1) chuyển màu theo chiều cao · speck=(scale, màu) chấm men."""
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = sss_r
        b.inputs['Subsurface Scale'].default_value = 0.15
    nt.links.new(b.outputs[0], out.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if bump:
        vec = tc.outputs['Object']
        if len(bump) > 2:                      # vân kéo dài (vải, da)
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = bump[2]
            nt.links.new(vec, mp.inputs['Vector']); vec = mp.outputs['Vector']
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bump[0]; nz.inputs['Detail'].default_value = 8
        nt.links.new(vec, nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1]; bp.inputs['Distance'].default_value = 0.01
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if rings:                                   # vân tay tiện gốm: sóng ngang theo chiều cao, hơi méo
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
        wv.inputs['Scale'].default_value = rings[0]; wv.inputs['Distortion'].default_value = 2.5; wv.inputs['Detail'].default_value = 2
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        bp2 = nt.nodes.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = rings[1]; bp2.inputs['Distance'].default_value = 0.02
        nt.links.new(wv.outputs['Fac'], bp2.inputs['Height'])
        if bump:
            nt.links.new(bp.outputs['Normal'], bp2.inputs['Normal'])
        nt.links.new(bp2.outputs['Normal'], b.inputs['Normal'])
    if rough_var:
        sc, lo, hi = rough_var
        nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = sc
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        nt.links.new(nz2.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    col = None
    if grad:
        lo_c, z0, z1 = grad
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1
        nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs['A'].default_value = (*lo_c, 1); mx.inputs['B'].default_value = (*color, 1)
        nt.links.new(mr.outputs['Result'], mx.inputs['Factor']); col = mx.outputs['Result']
    if speck:
        sc, sc_col = speck
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = sc
        vo.feature = 'F1'; vo.distance = 'EUCLIDEAN'
        nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
        nz3 = nt.nodes.new('ShaderNodeTexNoise'); nz3.inputs['Scale'].default_value = sc * 0.37
        nt.links.new(tc.outputs['Object'], nz3.inputs['Vector'])
        dot = nt.nodes.new('ShaderNodeMath'); dot.operation = 'LESS_THAN'; dot.inputs[1].default_value = 0.06
        nt.links.new(vo.outputs['Distance'], dot.inputs[0])
        gate = nt.nodes.new('ShaderNodeMath'); gate.operation = 'GREATER_THAN'; gate.inputs[1].default_value = 0.56
        nt.links.new(nz3.outputs['Fac'], gate.inputs[0])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
        nt.links.new(dot.outputs[0], mul.inputs[0]); nt.links.new(gate.outputs[0], mul.inputs[1])
        mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
        if col is not None:
            nt.links.new(col, mx2.inputs['A'])
        else:
            mx2.inputs['A'].default_value = (*color, 1)
        mx2.inputs['B'].default_value = (*sc_col, 1)
        nt.links.new(mul.outputs[0], mx2.inputs['Factor']); col = mx2.outputs['Result']
    if col is not None:
        nt.links.new(col, b.inputs['Base Color'])
    return m


def pleat(V, sel, amp, n, axis_amp=0.4, seed=0.0):
    """nếp nhăn da đệm tai: dịch đỉnh theo sin quanh trục z, sel = trọng số 0..1 từng đỉnh."""
    ang = np.arctan2(V[:, 1], V[:, 0])
    ph = n * ang + 0.9 * np.sin(3 * ang + seed) + 0.5 * np.sin(7 * ang + 2 * seed)
    wav = np.sin(ph) * (0.6 + 0.4 * np.sin(5 * ang + seed))
    r = np.hypot(V[:, 0], V[:, 1]) + 1e-9
    dr = amp * sel * wav
    V[:, 0] += V[:, 0] / r * dr; V[:, 1] += V[:, 1] / r * dr
    V[:, 2] += amp * axis_amp * sel * np.cos(ph)
    return V


rig = bpy.data.objects.new('turntable', None); scn.collection.objects.link(rig)


# ------------------------------------------------------------------ tai nghe
def headphone(p):
    """Tai nghe đứng trên hai chụp tai, gọng cong phía trên. Trục tai = x, đứng = z."""
    PL, PAD, FAB, SLD, DARK, HNG = p['mats']
    Rc, sq = p['Rc'], p['oval']
    Xc = p['Xc']                          # mặt trong của vỏ chụp
    Zc = Rc * sq + 0.02                   # tâm chụp: đáy vỏ chạm nền
    depth, padT = p['depth'], p['padT']
    for side in (1, -1):
        root = bpy.data.objects.new(f'cup{side}', None); scn.collection.objects.link(root); root.parent = rig
        root.location = (side * Xc, 0, Zc)
        root.rotation_euler = (0, side * math.radians(90), 0)      # z cục bộ → ±x (hướng ra ngoài)
        root.scale = (sq, 1, 1)                                     # x cục bộ ↔ z thế giới: chụp bầu dục
        # vỏ chụp: mặt ngoài vòm, rãnh viền tách nắp, mép bo
        g = p['groove']
        prof = [(0, depth + 0.05), (g * 0.5, depth + 0.02), (g * 0.92, depth - 0.08), (g, depth - 0.14), (g + 0.04, depth - 0.24),
                (g + 0.1, depth - 0.24), (g + 0.13, depth - 0.15), (Rc - 0.45, depth - 0.32), (Rc - 0.12, depth - 0.62),
                (Rc, depth - 1.05), (Rc + 0.02, 0.45), (Rc - 0.06, 0.1), (Rc - 0.22, 0.0), (Rc - 0.5, -0.02)]
        V, F, M = revolve(prof, 192)
        obj_from('shell', V, F, sharp=42, mats=[PL, DARK], mat_idx=[1 if m in (3, 4) else 0 for m in M], parent=root)
        # đệm tai: gối da, nếp gấp dày ở mép trong
        r0, r1 = p['padIn'], Rc - 0.2
        prof = []
        for t in np.linspace(0, 1, 26):
            a = math.pi * t
            rr = (r0 + r1) / 2 - (r1 - r0) / 2 * math.cos(a) * 1.04
            hh = -padT * math.sin(a) ** 0.75 - 0.02
            prof.append((rr, hh))
        V, F, M = revolve(prof, 200)
        tpar = np.repeat(np.linspace(0, 1, 26), 200)
        sel = np.clip(np.sin(tpar * math.pi) ** 0.5 * np.clip(1.25 - 1.9 * tpar, 0, 1), 0, 1) ** 1.3
        V = pleat(V, sel, p['pleat'], 26 if side > 0 else 25, seed=1.3 * side)
        obj_from('pad', V, F, PAD, parent=root)
        V, F, _ = revolve([(0, -0.18), (r0 + 0.25, -0.15), (r0 + 0.3, -0.05)], 96)
        obj_from('mesh', V, F, FAB, parent=root)
        # chi tiết mép vỏ
        if side > 0:
            for k, a in enumerate((-118, -102, -86)):              # 3 nút bấm ở mép sau-dưới
                aa = math.radians(a)
                rbox(f'btn{k}', (0.2, 0.36, 0.62 if k != 1 else 0.4), 0.08, HNG,
                     loc=((Rc - 0.02) * math.cos(aa), (Rc + 0.04) * math.sin(aa), depth * 0.48), rot=(0, 0, aa), parent=root)
            aa = math.radians(-70)
            rbox('led', (0.12, 0.12, 0.08), 0.04, p['led'], loc=((Rc + 0.01) * math.cos(aa), (Rc + 0.01) * math.sin(aa), depth * 0.48),
                 rot=(0, 0, aa), parent=root)
        else:
            aa = math.radians(-96)                                  # cổng sạc
            rbox('usb', (0.12, 0.85, 0.3), 0.1, DARK, loc=((Rc + 0.0) * math.cos(aa), (Rc + 0.0) * math.sin(aa), depth * 0.45),
                 rot=(0, 0, aa), parent=root)
        if p.get('mics'):                                           # lỗ micro trên mặt vỏ
            for a in (-35, 145):
                aa = math.radians(a)
                rbox('mic', (0.16, 0.16, 0.1), 0.05, DARK, loc=((Rc - 0.75) * math.cos(aa), (Rc - 0.75) * math.sin(aa), depth - 0.42),
                     rot=(0, math.radians(-14), aa), parent=root)
    # ---- gọng: khối bản lề trên chụp → thanh trượt → vòm gọng (có đệm dưới)
    xm = Xc + depth * 0.5
    ztop = Zc + Rc * sq
    zb0 = ztop + p['slide']
    for side in (1, -1):
        rbox(f'yoke{side}', (p['yokeX'], p['bandW'] * 0.9, 0.9), 0.3, HNG, loc=(side * xm, 0, ztop + 0.12), parent=rig)
        rbox(f'slider{side}', (0.24, p['bandW'] * 0.62, p['slide'] + 0.6), 0.08, SLD, loc=(side * xm, 0, ztop + 0.3 + p['slide'] / 2), parent=rig)
        rbox(f'hinge{side}', (p['bandT'] + 0.14, p['bandW'] + 0.06, 1.1), 0.25, HNG, loc=(side * xm, 0, zb0 + 0.25), parent=rig)
    H = p['bandH']
    ph = np.linspace(0, math.pi, 160)
    P = np.stack([xm * np.sign(np.cos(ph)) * np.abs(np.cos(ph)) ** 0.82, np.zeros_like(ph),
                  zb0 + 0.6 + H * np.abs(np.sin(ph)) ** 0.62], 1)
    P = resample(P, 0.12)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Bn = np.tile([0, 1.0, 0], (len(P), 1))
    Nn = np.cross(Bn, T); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    if Nn[len(P) // 2, 2] < 0:
        Nn = -Nn
    W, TB = p['bandW'], p['bandT']
    V, F, M = sweep(P, Nn, Bn, lambda i: rrect(W, TB, TB * 0.48, 6, dome=0.06))
    obj_from('band', V, F, mats=[PL, PL], mat_idx=M, parent=rig)
    # đệm dưới gọng
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    L = d[-1]; keep = (d > L * p['cushion']) & (d < L * (1 - p['cushion']))
    Pc, Nc, Bc, dc = P[keep] - Nn[keep] * (TB * 0.5 + p['cushT'] * 0.42), Nn[keep], Bn[keep], d[keep]
    taper = np.clip(np.minimum(dc - dc[0], dc[-1] - dc) / 2.2, 0.15, 1)

    def csec(i):
        pts, mats = rrect(W * 0.86, p['cushT'] * (0.55 + 0.45 * taper[i]), p['cushT'] * 0.45, 6, dome=0.0)
        return pts, mats
    V, F, M = sweep(Pc, -Nc, Bc, csec)
    obj_from('cushion', V, F, PAD, parent=rig)
    return ztop + p['slide'] + 0.6 + H + TB


# ------------------------------------------------------------------ gốm
def vessel(name, prof_out, wall, mats, loc, seg=192, lip=0.0, inner_mat=None, deform=None, sharp=None):
    """bình tiện tròn có thành dày và lòng trong. prof_out: [(r,h)] từ đáy ngoài lên miệng."""
    po = np.array(prof_out, float)
    P = catmull(po, 6)
    # lòng trong: lùi theo pháp tuyến profile
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Nrm = np.stack([T[:, 1], -T[:, 0]], 1)               # hướng ra ngoài (r+)
    Pin = P - Nrm * wall
    Pin[:, 0] = np.maximum(Pin[:, 0], 0.0)
    top = P[-1]
    lipP = [(top[0] - wall * 0.5 + wall * 0.5 * math.cos(a), top[1] + lip + wall * 0.5 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 6)]
    inner = [tuple(q) for q in Pin[::-1] if q[1] > wall * 1.2]
    prof = [(0, 0.0)] + [tuple(q) for q in P] + lipP + inner + [(0, inner[-1][1] if inner else wall)]
    n_out = 1 + len(P) + len(lipP)
    V, F, M = revolve(prof, seg)
    if deform:
        V = deform(V)
    mi = [0 if s < n_out - 1 else (1 if inner_mat else 0) for s in M]
    ob = obj_from(name, V, F, mats=[mats] + ([inner_mat] if inner_mat else []), mat_idx=mi, sharp=sharp, parent=rig)
    ob.location = loc
    return ob


def facet_mug(V, r0, h0, h1, n=9, tilt=0.16, depth=0.02):
    """cắt giác mặt ngoài tách: giao các mặt phẳng nghiêng xen kẽ → mảng tam giác/thoi như ảnh gốc."""
    planes = []
    rows = 3
    hs = np.linspace(h0, h1, rows + 1)
    for j in range(rows):
        hc = (hs[j] + hs[j + 1]) / 2
        tl = tilt if j % 2 == 0 else -tilt
        for k in range(n):
            a = TAU * (k + 0.5 * (j % 2)) / n
            nn = np.array([math.cos(a) * math.cos(tl), math.sin(a) * math.cos(tl), math.sin(tl)])
            pt = np.array([(r0 - depth) * math.cos(a), (r0 - depth) * math.sin(a), hc])
            planes.append((nn, pt, hs[j] - 0.02, hs[j + 1] + 0.02))
    r = np.hypot(V[:, 0], V[:, 1])
    out = (r > r0 - 0.35) & (V[:, 2] > h0 - 0.05) & (V[:, 2] < h1 + 0.05)
    for i in np.where(out)[0]:
        d = np.array([V[i, 0] / r[i], V[i, 1] / r[i], 0.0])
        best = r[i]
        for nn, pt, lo, hi in planes:
            den = nn @ d
            if den <= 1e-4:
                continue
            o = np.array([0, 0, V[i, 2]])
            t = (nn @ (pt - o)) / den
            if 0 < t < best:
                best = t
        V[i, 0] = d[0] * best; V[i, 1] = d[1] * best
    return V


def mug(loc, body, inner, rot=0.0):
    R, Hm = 3.55, 7.6
    prof = [(R - 0.55, 0.0), (R - 0.15, 0.05), (R - 0.02, 0.35), (R, 1.2), (R + 0.04, 3.0), (R + 0.12, 5.0), (R + 0.2, Hm)]
    ob = vessel('mug', prof, 0.56, body, loc, seg=264, lip=0.0, inner_mat=inner,
                deform=lambda V: facet_mug(V, R + 0.2, 3.3, Hm - 0.1), sharp=25)
    ob.rotation_euler = (0, 0, rot)
    # quai: mặt cắt chữ nhật bo, đường gãy góc như ảnh
    pts = np.array([[R - 0.1, 0, 6.6], [R + 1.4, 0, 6.5], [R + 2.55, 0, 5.6], [R + 2.4, 0, 3.6], [R + 1.4, 0, 2.2], [R - 0.1, 0, 2.0]])
    P = resample(catmull(pts, 10), 0.08)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Bn = np.tile([0, 1.0, 0], (len(P), 1))
    Nn = np.cross(T, Bn); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    V, F, M = sweep(P, Nn, Bn, lambda i: rrect(1.05, 0.62, 0.22, 5))
    h = obj_from('handle', V, F, body, sharp=None, parent=ob)
    return ob


# ------------------------------------------------------------------ cấu hình từng mẫu
item = A.item
if item.startswith('headphone'):
    white = item == 'headphone-white'
    if white:
        PL = principled('plastic', (0.76, 0.745, 0.71), rough=0.46, spec=0.45, bump=(260, 0.012), rough_var=(14, 0.42, 0.5), sss=0.04)
        PAD = principled('pad', (0.77, 0.75, 0.71), rough=0.5, spec=0.4, bump=(140, 0.16), rough_var=(9, 0.42, 0.58), coat=0.15, coat_rough=0.35)
        FAB = principled('fabric', (0.42, 0.41, 0.4), rough=0.95, bump=(500, 0.6, (1, 1, 1)))
        SLD = principled('slider', (0.86, 0.85, 0.82), rough=0.28, spec=0.55)
        DARK = principled('dark', (0.10, 0.10, 0.10), rough=0.6)
        HNG = principled('plastic2', (0.79, 0.775, 0.74), rough=0.38, spec=0.5, bump=(260, 0.01))
        LED = principled('led', (0.25, 0.25, 0.25), rough=0.2)
        P = dict(mats=(PL, PAD, FAB, SLD, DARK, HNG), Rc=3.35, oval=1.0, Xc=7.35, depth=2.05, padT=1.55, padIn=1.85, groove=2.62,
                 pleat=0.07, led=LED, slide=1.7, yokeX=1.5, bandW=2.75, bandT=0.82, bandH=8.7, cushion=0.24, cushT=0.75, mics=False)
        ground, look = (0.43, 0.45, 0.485), -0.45
    else:
        PL = principled('plastic', (0.016, 0.016, 0.017), rough=0.5, spec=0.5, bump=(260, 0.012), rough_var=(14, 0.42, 0.55))
        PAD = principled('pad', (0.022, 0.021, 0.022), rough=0.36, spec=0.55, bump=(150, 0.18), rough_var=(9, 0.3, 0.46), coat=0.25, coat_rough=0.3)
        FAB = principled('fabric', (0.03, 0.03, 0.03), rough=0.95, bump=(500, 0.6))
        SLD = principled('slider', (0.12, 0.12, 0.125), metal=1, rough=0.3, rough_var=(80, 0.24, 0.36))
        DARK = principled('dark', (0.006, 0.006, 0.006), rough=0.7)
        HNG = principled('plastic2', (0.022, 0.022, 0.023), rough=0.32, spec=0.55)
        LED = principled('led', (0.02, 0.02, 0.02), rough=0.15)
        P = dict(mats=(PL, PAD, FAB, SLD, DARK, HNG), Rc=3.75, oval=1.16, Xc=7.6, depth=2.15, padT=2.15, padIn=1.95, groove=2.95,
                 pleat=0.075, led=LED, slide=1.5, yokeX=1.7, bandW=2.3, bandT=0.75, bandH=8.6, cushion=0.27, cushT=0.62, mics=True)
        ground, look = (0.53, 0.505, 0.47), -0.1
    Htop = headphone(P)
    rig.rotation_mode = 'XYZ'
    tgt_z, frame_w = 9.8, 30.0
    S = 2.0                                                    # tỉ lệ studio so với đồng hồ
elif item == 'vase-white':
    CER = principled('ceramic', (0.80, 0.79, 0.765), rough=0.62, spec=0.38, bump=(90, 0.025), rough_var=(6, 0.55, 0.7), sss=0.06,
                     speck=(70, (0.62, 0.6, 0.58)), rings=(0.9, 0.06))
    # 1) bình vai tròn  2) bình cổ cao (bud)  3) bình bầu thấp
    vessel('shoulder', [(2.6, 0), (3.0, 0.2), (3.55, 2.5), (4.35, 8.5), (4.55, 11.5), (4.1, 14.5), (2.9, 16.8), (1.75, 17.9), (1.6, 18.6), (1.75, 19.3)],
           0.38, CER, (-4.2, 2.2, 0))
    vessel('bud', [(2.3, 0), (2.6, 0.25), (3.0, 2.0), (3.15, 4.2), (2.75, 7.0), (1.6, 10.5), (0.95, 14.0), (0.78, 18.0), (0.74, 21.5), (0.82, 23.4)],
           0.3, CER, (1.3, 4.6, 0))
    vessel('round', [(2.3, 0), (2.9, 0.2), (4.3, 1.6), (5.15, 4.0), (5.0, 6.4), (3.9, 8.6), (1.9, 9.9), (1.05, 10.4), (0.98, 10.9)],
           0.35, CER, (3.6, -3.3, 0))
    ground, look = (0.42, 0.435, 0.455), -0.5
    tgt_z, frame_w, S = 10.5, 34.0, 2.2
elif item == 'vase-blue':
    BLUE = principled('glaze_blue', (0.14, 0.215, 0.29), rough=0.48, spec=0.45, bump=(90, 0.02), rough_var=(6, 0.4, 0.56),
                      grad=((0.085, 0.135, 0.19), 0.0, 22.0), sss=0.02, rings=(0.9, 0.05))
    MUGC = principled('glaze_mug', (0.22, 0.31, 0.375), rough=0.34, spec=0.5, coat=0.25, coat_rough=0.2, bump=(90, 0.015))
    PINK = principled('glaze_pink', (0.80, 0.62, 0.60), rough=0.18, spec=0.5, coat=0.5, coat_rough=0.08)
    vessel('bottle', [(2.5, 0), (2.9, 0.2), (3.1, 1.4), (3.35, 6.0), (3.6, 11.5), (3.45, 15.0), (2.7, 18.2), (1.5, 21.0), (1.1, 23.6), (1.05, 26.2), (1.15, 27.0)],
           0.32, BLUE, (-3.8, 1.6, 0))
    mug((4.6, -1.6, 0), MUGC, PINK, rot=math.radians(-20))
    ground, look = (0.155, 0.19, 0.235), -0.15
    tgt_z, frame_w, S = 12.0, 37.0, 2.2

# ------------------------------------------------------------------ studio (như watch360, phóng theo S)
GROUND = principled('backdrop', ground, rough=0.9, spec=0.2, bump=(3, 0.04))
gv = [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)]
obj_from('backdrop', gv, [(0, 1, 2, 3)], GROUND, smooth=False)
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (*ground, 1); bg.inputs[1].default_value = 0.1


def area(name, loc, size, power, color=(1, 1, 1), target=(0, 0, 3.3), size_y=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
    ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size_y or size
    ob = bpy.data.objects.new(name, ld); scn.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = mathutils.Vector(np.array(target) - np.array(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


K = 0.085 * S * S
tz = (0, 0, tgt_z)
area('key', (-38 * S, -34 * S, 52 * S), 60 * S, 1.15e6 * K, (1.0, 0.97, 0.93), tz, 42 * S)
area('fill', (52 * S, -30 * S, 16 * S), 70 * S, 3.2e5 * K, (0.95, 0.97, 1.0), tz, 50 * S)
area('top', (0, 6 * S, 70 * S), 50 * S, 6.5e5 * K, (1, 1, 1), tz, 50 * S)
area('rim', (16 * S, 48 * S, 28 * S), 30 * S, 3.4e5 * K, (1.0, 0.95, 0.9), tz, 14 * S)
area('strip', (-46 * S, 10 * S, 18 * S), 8 * S, 1.4e5 * K, (1, 1, 1), tz, 50 * S)

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 90; cam_d.sensor_width = 36
cam_d.clip_start = 1; cam_d.clip_end = 4000
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 16
cam = bpy.data.objects.new('cam', cam_d); scn.collection.objects.link(cam); scn.camera = cam
tgt = mathutils.Vector((0, 0, tgt_z)); tilt = math.radians(17)
dist = frame_w / 2 / math.tan(math.atan(18 / 90))
cam.location = tgt + mathutils.Vector((0, -dist * math.cos(tilt), dist * math.sin(tilt)))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.focus_distance = dist

r = scn.render
r.engine = 'CYCLES'
r.resolution_x = r.resolution_y = A.size; r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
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
                    cy.device = 'GPU'; print('[gpu]', kind, flush=True); break
            except Exception:
                continue
    except Exception:
        pass
scn.view_settings.view_transform = 'AgX'
try:
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

scn.view_settings.exposure = look
print(f'[product360] {item} · {A.size}px · {A.samples} sample · {A.frames} khung', flush=True)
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
    print(f'[product360] {item} khung {i + 1}/{A.frames}: {el:.1f}s · còn ~{(len(todo) - n - 1) * el / 60:.0f} phút', flush=True)
print(f'[product360] xong sau {(time.time() - t_all) / 60:.1f} phút', flush=True)
