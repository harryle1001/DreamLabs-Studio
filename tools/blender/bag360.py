"""Dream Labs — túi vòm da vân "Tịnh Vân" xoay 360° (mẫu bag-noir trong Phòng mẫu).

Dựng bằng code: thân túi dáng vòm (hai mặt hơi phồng + dải hông thuôn dần lên đỉnh), viền ống chạy quanh mép,
da dập vân sóng ngang, khóa kéo mạ vàng chạy qua đỉnh, tay cầm cuộn tròn gắn khoen vàng, bốn đinh đế.
Phông liền màu tím khói nhạt như ảnh chụp gốc.

  python3.11 tools/blender/bag360.py -- [--size 1000] [--samples 128] [--frames 72] [--stills 0,9,18]
Khung ra tools/blender/out/bag360/; nén: watch360_pack.py --src tools/blender/out/bag360 --dst img/real/bag-noir-360
Đơn vị: 1 = 1 cm.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, bmesh
import studio360 as S
from studio360 import TAU

A = S.args('bag360', size=1000, samples=128, frames=72, start=-28.0)
scn, rig = S.setup()

# ------------------------------------------------------------------ vật liệu
def epi_leather(name, color, rough=0.42, coat=0.22):
    m, nt, b, tc = S.principled(name, color, rough=rough, coat=coat, coat_rough=0.32, spec=0.38, ret_nodes=True)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 2.1; wv.inputs['Distortion'].default_value = 3.2
    wv.inputs['Detail'].default_value = 2.0; wv.inputs['Detail Scale'].default_value = 1.1
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.12
    nt.links.new(nz.outputs['Fac'], mx.inputs[0]); nt.links.new(wv.outputs['Fac'], mx.inputs[2])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.65; bp.inputs['Distance'].default_value = 0.035
    nt.links.new(mx.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # gờ vân bóng hơn rãnh
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough + 0.12; mr.inputs['To Max'].default_value = rough - 0.08
    nt.links.new(wv.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


LEATHER = epi_leather('epi', (0.0062, 0.0058, 0.0062))
SMOOTH = S.principled('smooth_leather', (0.007, 0.0065, 0.007), rough=0.36, coat=0.3, coat_rough=0.25, bump=(40, 0.12))
EDGE = S.principled('edge_paint', (0.006, 0.005, 0.005), rough=0.25, coat=0.6, coat_rough=0.15)
GOLD = S.principled('gold', (0.93, 0.72, 0.42), metal=1, rough=0.17, rough_var=(30, 0.13, 0.22))
TAPE = S.principled('zip_tape', (0.012, 0.011, 0.012), rough=0.75, sheen=0.4, bump=(250, 0.3))
THREAD = S.principled('thread', (0.016, 0.015, 0.016), rough=0.6, bump=(300, 0.3))

# ------------------------------------------------------------------ thân túi
W2 = 16.3
half = [(0.0, 0.0), (8, 0.0), (14.6, 0.05), (15.9, 0.6), (16.4, 2.4), (16.5, 6.5), (16.3, 10.0), (15.5, 13.2),
        (13.6, 16.6), (10.4, 19.8), (6.2, 22.3), (2.8, 23.6), (0.0, 23.95)]
ctrl = half + [(-x, z) for x, z in reversed(half[1:-1])]
C = S.catmull(np.array(ctrl), 24, closed=True)
C = S.resample(C, n=256, closed=True)
NT = len(C)
cen = np.array([0.0, 10.0])
Tg = np.roll(C, -1, 0) - np.roll(C, 1, 0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]
Nrm = np.stack([Tg[:, 1], -Tg[:, 0]], 1)
if np.mean(np.sum((C - cen) * Nrm, 1)) < 0:
    Nrm = -Nrm
Z0 = 0.42            # túi đứng trên 4 đinh đế
GB, GT = 13.4, 7.4   # bề dày túi ở đáy / ở đỉnh
RC = 1.35            # bán kính góc giữa mặt túi và dải hông
BUL = 0.95           # độ phồng của mặt túi
gc = (GB + GT) / 2


def gus(z):
    return GB - (GB - GT) * min(1.0, max(0.0, z / 24.1)) ** 1.25


def to3(xz, y):
    return np.array([xz[0], y, xz[1] + Z0])


NF, NCo, NG = 26, 9, 12
# độ phồng mặt túi: hàm trơn theo (x, z) để không có nếp gãy từ tâm ra các góc
EP = C - Nrm * RC
ZG = np.linspace(EP[:, 1].min(), EP[:, 1].max(), 400)
XG = np.linspace(EP[:, 0].min(), EP[:, 0].max(), 400)


def _cross(axis, vals):
    out = []
    A_, B_ = EP, np.roll(EP, -1, 0)
    for v in vals:
        a, b = A_[:, axis] - v, B_[:, axis] - v
        k = np.where(a * b <= 0)[0]
        t = a[k] / np.where(np.abs(a[k] - b[k]) < 1e-9, 1e-9, a[k] - b[k])
        other = A_[k, 1 - axis] + t * (B_[k, 1 - axis] - A_[k, 1 - axis])
        out.append((other.min(), other.max()) if len(other) else (0, 0))
    return np.array(out)


XW = _cross(1, ZG)[:, 1]           # nửa bề ngang ở độ cao z
ZBT = _cross(0, XG)                # đáy/đỉnh ở hoành độ x


def bulge(x, z):
    xw = np.interp(z, ZG, XW); zb, zt = np.interp(x, XG, ZBT[:, 0]), np.interp(x, XG, ZBT[:, 1])
    u = max(0.0, 1 - (x / max(xw, 1e-3)) ** 2)
    v = max(0.0, 1 - (2 * (z - zb) / max(zt - zb, 1e-3) - 1) ** 2)
    return BUL * (u * v)


def front_y(xz):
    return gus(xz[1]) / 2 + bulge(xz[0], xz[1])


# lưới mặt túi: toả tia từ tâm rồi làm trơn (Laplace) để các tia không dồn cục ở góc đáy
PX = np.zeros((NT, NF, 2))
for _k in range(NF):
    PX[:, _k] = cen + (_k / (NF - 1)) * (EP - cen)
for _it in range(600):
    PX[:, 1:-1] = 0.25 * (np.roll(PX[:, 1:-1], 1, 0) + np.roll(PX[:, 1:-1], -1, 0) + PX[:, :-2] + PX[:, 2:])

rings = []
for i in range(NT):
    c, n = C[i], Nrm[i]
    g = gus(c[1])
    E = c - n * RC
    prof = []
    for k in range(NF):
        xz = PX[i, k]
        prof.append(to3(xz, -front_y(xz)))
    for k in range(1, NCo):
        ph = k / (NCo - 1) * math.pi / 2
        prof.append(to3(E + n * RC * math.sin(ph), -g / 2 + RC - RC * math.cos(ph)))
    for k in range(1, NG):
        yy = -g / 2 + RC + (g - 2 * RC) * k / NG
        gb = 0.25 * (1 - (yy / (g / 2)) ** 2)
        prof.append(to3(c + n * gb, yy))
    for k in range(0, NCo - 1):
        ph = (1 - k / (NCo - 1)) * math.pi / 2
        prof.append(to3(E + n * RC * math.sin(ph), g / 2 - RC + RC * math.cos(ph)))
    for k in range(NF - 1, -1, -1):
        xz = PX[i, k]
        prof.append(to3(xz, front_y(xz)))
    rings.append(prof)
V, F = S.loft(rings, closed_u=False, closed_v=True)
body = S.obj_from('body', V, F, LEATHER)
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bm.to_mesh(body.data); bm.free()
body.data.shade_smooth()
# pháp tuyến giải tích cho hai mặt túi (lưới toả tia từ tâm dễ sinh vệt gãy sáng tối)
me = body.data
co = np.array([v.co[:] for v in me.vertices])
vn = np.array([v.normal[:] for v in me.vertices])
Fz = lambda x, z: front_y(np.array([x, z]))
for i, (x, y, z) in enumerate(co):
    zz = z - Z0
    fy = Fz(x, zz)
    if abs(abs(y) - fy) > 1e-4 or np.min(np.sum((EP - (x, zz)) ** 2, 1)) < 1e-6:
        continue
    fx = (Fz(x + 0.02, zz) - Fz(x - 0.02, zz)) / 0.04
    fz = (Fz(x, zz + 0.02) - Fz(x, zz - 0.02)) / 0.04
    n = np.array([-fx, 1.0, -fz]) if y > 0 else np.array([fx, -1.0, fz])
    vn[i] = n / np.linalg.norm(n)
me.normals_split_custom_set_from_vertices([tuple(n) for n in vn])
# (không subsurf: lưới đã đủ mịn, subsurf làm mỗi khung chậm ~30 s)

# viền ống (piping) chạy quanh hai mép
for side in (-1, 1):
    P = []
    for i in range(NT):
        c, n = C[i], Nrm[i]; g = gus(c[1])
        E = c - n * RC
        ph = math.pi / 4
        xz = E + n * (RC * math.sin(ph) + 0.16)
        y = side * (g / 2 - RC + RC * math.cos(ph) + 0.16)
        P.append(to3(xz, y))
    S.obj_from(f'piping{side}', *S.tube(np.array(P), 0.24, 10, closed=True), SMOOTH)


# ------------------------------------------------------------------ khóa kéo qua đỉnh
def idx_at_height(z, right=True):
    cand = [i for i in range(NT) if (C[i][0] > 0) == right and C[i][1] > 1]
    return min(cand, key=lambda i: abs(C[i][1] - z))


iR, iL = idx_at_height(5.0, True), idx_at_height(5.0, False)
# đường chạy từ phải (iR) lên đỉnh rồi xuống trái (iL) theo thứ tự chỉ số
path_idx = []
i = iR
while True:
    path_idx.append(i)
    if i == iL:
        break
    i = (i + 1) % NT
if C[path_idx[len(path_idx) // 2]][1] < 20:      # đi nhầm chiều qua đáy
    path_idx = []
    i = iR
    while True:
        path_idx.append(i)
        if i == iL:
            break
        i = (i - 1) % NT
ZP = np.array([to3(C[i] + Nrm[i] * 0.25, 0.0) for i in path_idx])
ZP = S.resample(ZP, step=0.04)
ZT = np.gradient(ZP, axis=0); ZT /= np.linalg.norm(ZT, axis=1)[:, None]
YAX = np.array([0, 1.0, 0])
ZN = np.cross(ZT, YAX)
ZN *= np.sign(np.sum((ZP[:, [0, 2]] - (cen + [0, Z0])) * ZN[:, [0, 2]], 1))[:, None]
Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ZP, axis=0), axis=1))]

# băng vải khóa
rings = []
for p, n in zip(ZP, ZN):
    rings.append([p + YAX * w + n * h for w, h in ((-0.62, -0.06), (-0.55, 0.03), (0.55, 0.03), (0.62, -0.06))])
S.obj_from('zip_tape', *S.loft(rings, closed_u=False), TAPE)
# răng khóa: hai hàng so le
parts = []
pitch = 0.3
for k, s in enumerate(np.arange(0.4, Ls[-1] - 0.4, pitch / 2)):
    j = int(np.searchsorted(Ls, s)); p, t, n = ZP[j], ZT[j], ZN[j]
    side = 1 if k % 2 else -1
    c = p + n * 0.1 + YAX * side * 0.13
    v, f = S.box(0, 0, 0, 0.4, 0.14, 0.11)
    M = np.stack([YAX, t, n], 1)
    parts.append(([c + M @ np.array(q) for q in v], f))
teeth = S.obj_from('zip_teeth', *S.merge(parts), GOLD, smooth=False)
S.bevel(teeth, 0.025, 1)

# đầu khóa + tay kéo (nằm ở đầu phải, rủ xuống theo trọng lực)
j = 6
p, t, n = ZP[j], ZT[j], ZN[j]
slider = S.obj_from('slider', *S.box(0, 0, 0, 1.25, 0.95, 0.36), GOLD, smooth=False)
M = np.stack([YAX, t, n], 1)
slider.matrix_world = __import__('mathutils').Matrix.Translation(p + n * 0.22) @ __import__('mathutils').Matrix(
    [list(M[0]) + [0], list(M[1]) + [0], list(M[2]) + [0], [0, 0, 0, 1]]).to_4x4()
S.bevel(slider, 0.12, 3)
base = p + n * 0.5
# tay kéo: tấm vàng bo tròn treo trên khoen, rủ dọc thân
hang = np.array([0.15, -0.35, -1.0]); hang /= np.linalg.norm(hang)
ring_c = base + hang * 0.25
S.obj_from('pull_ring', *S.torus(0.28, 0.06, 32, 8, center=(0, 0, 0)), GOLD).location = ring_c
pts = S.rrect2(0.85, 2.3, 0.42, 8)
side_ax = np.cross(hang, n); side_ax /= np.linalg.norm(side_ax)
pc = base + hang * 1.75 + n * 0.05
Vp = [pc + side_ax * x + hang * y + n * 0.08 for x, y in pts] + [pc + side_ax * x + hang * y - n * 0.08 for x, y in pts]
m = len(pts)
Fp = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
pull = S.obj_from('pull', Vp, Fp, GOLD, smooth=False)
S.bevel(pull, 0.05, 2)

# ------------------------------------------------------------------ mặt túi: tra độ sâu y tại (x,z)
front_pts = []
for i in range(NT):
    c, n = C[i], Nrm[i]; g = gus(c[1]); E = c - n * RC
    for k in range(NF):
        xz = PX[i, k]
        front_pts.append((xz[0], xz[1] + Z0, front_y(xz)))
front_pts = np.array(front_pts)


def depth_at(x, z):
    d = (front_pts[:, 0] - x) ** 2 + (front_pts[:, 1] - z) ** 2
    k = np.argsort(d)[:6]
    w = 1 / (np.sqrt(d[k]) + 1e-3)
    return float(np.sum(front_pts[k, 2] * w) / np.sum(w))


def panel_frame(x, z):
    y = depth_at(x, z)
    dx = (depth_at(x + 0.3, z) - depth_at(x - 0.3, z)) / 0.6
    dz = (depth_at(x, z + 0.3) - depth_at(x, z - 0.3)) / 0.6
    nrm = np.array([dx, 1.0, dz]); nrm /= np.linalg.norm(nrm)     # pháp tuyến hướng ra ngoài (mặt sau +y)
    return y, nrm


# ------------------------------------------------------------------ tay cầm + đai gắn + khoen
AX, AZ = 6.9, 16.6
for side in (-1, 1):                       # -1: mặt trước, +1: mặt sau
    ends = []
    for sx in (-1, 1):
        x = sx * AX
        y, nrm = panel_frame(x, AZ)
        nrm = nrm * np.array([1, side, 1])
        p = np.array([x, side * y, AZ])
        up = np.array([0, 0, 1.0]) - nrm * nrm[2]; up /= np.linalg.norm(up)
        lat = np.cross(up, nrm)
        # đai da hình chữ nhật bo góc, mép sơn
        pts = S.rrect2(1.75, 3.6, 0.5, 6)
        cpos = p + up * -0.4
        Vt = [cpos + lat * a + up * b + nrm * 0.16 for a, b in pts] + [cpos + lat * a + up * b + nrm * 0.02 for a, b in pts]
        m = len(pts)
        Ft = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
        tab = S.obj_from('tab', Vt, Ft, mats=[SMOOTH, EDGE], mat_idx=[0, 0] + [1] * m, smooth=False)
        S.bevel(tab, 0.05, 2)
        # chỉ khâu quanh đai
        sp = S.rrect2(1.35, 3.2, 0.32, 6)
        sp = S.resample(np.c_[sp, np.zeros(len(sp))], step=0.22, closed=True)
        parts = []
        for q in sp:
            c = cpos + lat * q[0] + up * q[1] + nrm * 0.17
            parts.append(([c + d for d in (lat * 0.05, up * 0.05, -lat * 0.05, -up * 0.05, nrm * 0.03)],
                          [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]))
        S.obj_from('tab_stitch', *S.merge(parts), THREAD, smooth=False)
        # khoen chữ D vàng ở đỉnh đai, nằm theo mặt túi
        rc = cpos + up * 2.0 + nrm * 0.35
        ring = S.obj_from('dring', *S.torus(0.62, 0.11, 40, 10), GOLD)
        Mr = np.stack([lat, nrm, up], 1)
        import mathutils
        ring.matrix_world = mathutils.Matrix.Translation(rc) @ mathutils.Matrix(Mr.tolist()).to_4x4()
        ring.scale = (1.0, 1.0, 0.85)
        ends.append((rc + up * 0.45 + nrm * 0.05, nrm, lat, up))
    # tay cầm: cung tròn, hai đầu dẹt luồn qua khoen
    (pa, na, la, ua), (pb, nb, lb, ub) = ends
    topz = AZ + 14.2
    yo_a, yo_b = pa[1], pb[1]
    ctrl = [pa - ua * 0.5, pa + ua * 0.6 + np.array([-0.1 * np.sign(pa[0]), 0, 0]),
            np.array([pa[0] * 1.06, pa[1] * 0.9, AZ + 7.5]),
            np.array([pa[0] * 0.86, pa[1] * 0.72, AZ + 11.6]),
            np.array([pa[0] * 0.45, pa[1] * 0.62, topz - 0.5]),
            np.array([0, (pa[1] + pb[1]) / 2 * 0.6, topz]),
            np.array([pb[0] * 0.45, pb[1] * 0.62, topz - 0.5]),
            np.array([pb[0] * 0.86, pb[1] * 0.72, AZ + 11.6]),
            np.array([pb[0] * 1.06, pb[1] * 0.9, AZ + 7.5]),
            pb + ub * 0.6 + np.array([-0.1 * np.sign(pb[0]), 0, 0]), pb - ub * 0.5]
    HP = S.resample(S.catmull(np.array(ctrl), 16), step=0.12)
    def hscale(u):
        e = min(u, 1 - u)
        return 0.55 + 0.45 * min(1.0, e / 0.06)
    hv, hf = S.tube(HP, 0.52, 16, scale_fn=hscale)
    S.obj_from('handle', hv, hf, SMOOTH)
    # đường chỉ dọc mặt trong tay cầm
    HT = np.gradient(HP, axis=0); HT /= np.linalg.norm(HT, axis=1)[:, None]
    parts = []
    for k in range(4, len(HP) - 4, 2):
        inward = np.array([0, 0, -1.0]) - HT[k] * HT[k][2]; inward /= np.linalg.norm(inward)
        c = HP[k] + inward * 0.52 * hscale(k / (len(HP) - 1))
        for sgn in (-1, 1):
            sid = np.cross(HT[k], inward) * 0.16 * sgn
            q = c + sid
            parts.append(([q - HT[k] * 0.045, q + inward * 0.02 + np.cross(HT[k], inward) * 0.02, q + HT[k] * 0.045, q + inward * 0.02 - np.cross(HT[k], inward) * 0.02],
                          [(0, 1, 2, 3)]))
    S.obj_from('handle_stitch', *S.merge(parts), THREAD, smooth=False)

# đinh đế vàng
for sx in (-1, 1):
    for sy in (-1, 1):
        v, f = S.revolve([(0, 0.44), (0.42, 0.4), (0.58, 0.25), (0.6, 0.03), (0.5, 0.0), (0, 0.0)], 40)
        S.obj_from('foot', [(a + sx * 11.4, b + sy * 4.3, c) for a, b, c in v], f, GOLD, sharp=50)

# ------------------------------------------------------------------ studio: phông tím khói nhạt
GROUND = S.principled('backdrop', (0.66, 0.62, 0.76), rough=0.95, spec=0.15, bump=(2, 0.03))
S.backdrop(GROUND, size=500, sweep_back=(110, 70, 400))
S.world((0.80, 0.77, 0.90), 0.35)
S.area('key', (-95, -85, 120), 120, 5.0e5, (1.0, 0.98, 0.95), target=(0, 0, 14), size_y=90)
S.area('fill', (120, -70, 45), 130, 1.6e5, (0.96, 0.96, 1.0), target=(0, 0, 14), size_y=100)
S.area('top', (0, 10, 170), 110, 3.2e5, target=(0, 0, 10), size_y=110)
S.area('rim', (55, 120, 80), 70, 1.4e5, (1.0, 0.97, 0.95), target=(0, 0, 18), size_y=40)
S.area('strip', (-120, 30, 50), 18, 0.6e5, target=(0, 0, 16), size_y=120)
S.area('bg', (0, 60, 60), 160, 2.4e5, (0.97, 0.95, 1.0), target=(0, 180, 40), size_y=80)
S.camera((0, 0, 15.6), 16, 112, lens=85, fstop=14)
S.render(bounces=dict(glossy=4, diffuse=3))
