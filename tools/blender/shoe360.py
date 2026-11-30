"""Dream Labs — đôi giày slingback da bò "Vũ Hạc" xoay 360° (mẫu shoe-tan trong Phòng mẫu).

Dựng bằng code: đế theo dáng bàn chân (gót tròn, mũi vuông, vòm cong lên gót), mũi giày da bò nâu bọc kín ngón
có viền mép và đường chỉ, gót khối bọc da nâu sẫm, quai cổ chân mảnh vòng sau gót có khóa cài vàng,
lót trong màu da sáng. Phông trắng sáng như ảnh chụp gốc.

  python3.11 tools/blender/shoe360.py -- [--size 1000] [--samples 64] [--frames 72] [--stills 0,9,18]
Khung ra tools/blender/out/shoe360/; nén: watch360_pack.py --src tools/blender/out/shoe360 --dst img/real/shoe-tan-360
Đơn vị: 1 = 1 cm.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, mathutils
import studio360 as S
from studio360 import TAU

A = S.args('shoe360', size=1000, samples=64, frames=72, start=-35.0)
scn, rig = S.setup()

# ------------------------------------------------------------------ vật liệu
TAN = S.principled('tan_leather', (0.16, 0.052, 0.016), rough=0.38, coat=0.3, coat_rough=0.3, bump=(140, 0.12, 0.004),
                   rough_var=(12, 0.32, 0.46))
STRAP = S.principled('strap_leather', (0.26, 0.10, 0.034), rough=0.4, coat=0.25, coat_rough=0.3, bump=(140, 0.1, 0.004))
LINING = S.principled('lining', (0.34, 0.15, 0.065), rough=0.62, bump=(90, 0.08, 0.004), sheen=0.2)
EDGE = S.principled('edge', (0.10, 0.035, 0.012), rough=0.3, coat=0.4)
HEEL = S.principled('heel_leather', (0.045, 0.016, 0.007), rough=0.34, coat=0.2, coat_rough=0.25, bump=(120, 0.08, 0.004))
RUBBER = S.principled('toplift', (0.012, 0.010, 0.009), rough=0.7)
SOLE = S.principled('sole_edge', (0.16, 0.07, 0.03), rough=0.45, coat=0.3)
GOLD = S.principled('gold', (0.93, 0.74, 0.45), metal=1, rough=0.16)
THREAD = S.principled('thread', (0.36, 0.17, 0.07), rough=0.65)

# ------------------------------------------------------------------ dáng đế (chân phải; mũi hướng +x, phía trong +y)
L = 24.5
ctrl = [(0, 0), (0.35, 1.8), (1.5, 2.75), (3.6, 3.0), (7.5, 2.8), (10.5, 2.95), (14.0, 3.65), (17.2, 4.15), (20.0, 4.1),
        (22.2, 3.7), (23.7, 3.15), (24.35, 2.3), (24.55, 0.5), (24.4, -1.6), (23.7, -2.55), (22.2, -3.3), (20.0, -3.85),
        (17.2, -4.2), (14.0, -3.85), (10.5, -3.1), (7.5, -2.75), (3.6, -2.95), (1.5, -2.7), (0.35, -1.75)]
FP = S.resample(S.catmull(np.array(ctrl, float), 20, closed=True), n=400, closed=True)
XMAX = FP[:, 0].max()


def yrange(x, margin=0.0):
    a, b = FP, np.roll(FP, -1, 0)
    da, db = a[:, 0] - x, b[:, 0] - x
    k = np.where(da * db <= 0)[0]
    if not len(k):
        return 0.0, 0.0
    t = da[k] / np.where(np.abs(da[k] - db[k]) < 1e-9, 1e-9, da[k] - db[k])
    y = a[k, 1] + t * (b[k, 1] - a[k, 1])
    return y.min() - margin, y.max() + margin


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


HH = 5.0                                   # chiều cao gót (mặt lót tại gót)


def z_ins(x):
    """mặt lót: cao ở gót, cong qua vòm, phẳng ở mũi bàn chân, hơi vểnh ở mũi."""
    return 0.55 + (HH - 0.55) * (1 - sstep(5.2, 16.0, x)) + 0.25 * sstep(20.5, 24.6, x) ** 2


def z_bot(x):
    return z_ins(x) - 0.5


# ------------------------------------------------------------------ một chiếc giày (trong hệ cục bộ), trả về empty
def build_shoe(name, mirror=False):
    root = bpy.data.objects.new(name, None); scn.collection.objects.link(root); root.parent = rig
    sy = -1.0 if mirror else 1.0

    def O(nm, v, f, mat=None, **kw):
        v = [(x, sy * y, z) for x, y, z in v]
        if mirror:
            f = [tuple(reversed(ff)) for ff in f]
        return S.obj_from(f'{name}_{nm}', v, f, mat, parent=root, **kw)

    # --- đế: lát cắt ngang theo x; mặt trên (lót) + mặt dưới + thành
    xs = np.r_[np.linspace(0.03, 1.2, 10), np.linspace(1.3, XMAX - 1.2, 70), np.linspace(XMAX - 1.1, XMAX - 0.02, 12)]
    m = 18
    rings, mats_top = [], []
    for x in xs:
        yo, yi = yrange(x)
        ys = np.linspace(yo, yi, m)
        zt = z_ins(x); zb = z_bot(x)
        cup = 0.12 * (1 - ((ys - (yo + yi) / 2) / max((yi - yo) / 2, 1e-3)) ** 2)      # lót hơi lõm như lòng bàn chân
        top = [(x, y, zt - c) for y, c in zip(ys, cup)]
        bot = [(x, y, zb) for y in ys[::-1]]
        rings.append(top + bot)
    V, F = S.loft(rings, closed_u=True, cap=True)
    # vật liệu: ô trên = lót, ô dưới = cao su, ô thành = cạnh đế
    nu = 2 * m
    mi = []
    for j in range(len(xs) - 1):
        for k in range(nu):
            mi.append(0 if k < m - 1 else (2 if (m <= k < 2 * m - 1) else 1))
    mi += [1, 1]
    O('sole', V, F, mats=[LINING, SOLE, RUBBER], mat_idx=mi, sharp=60)

    # --- gót khối
    top_pts = [p for p in FP if p[0] < 6.0]
    top_pts = np.array(sorted(top_pts, key=lambda p: math.atan2(p[1], p[0] - 3.0)))
    hc = np.array([3.0, 0.0])
    ang = np.linspace(-math.pi, math.pi, 64, endpoint=False)

    def heel_ring(scale, shift_x, z, inset=0.15):
        out = []
        for a in ang:
            d = np.array([math.cos(a), math.sin(a)])
            # tia từ tâm gót cắt đường viền đế (phần x<6), mặt trước gót phẳng
            best = None
            for t in np.linspace(0, 5, 200):
                p = hc + d * t
                yo, yi = yrange(p[0]) if 0 < p[0] < 6.1 else (0, 0)
                if not (yo + inset <= p[1] <= yi - inset) or p[0] > 6.0 - inset or p[0] < inset:
                    best = hc + d * max(0, t - 0.025); break
            out.append(((best - hc) * scale + hc + np.array([shift_x, 0]), z))
        return out

    hr = []
    for u in np.linspace(0, 1, 14):
        z = (z_bot(3.0) + 0.02) * (1 - u)
        sc = 1 - 0.16 * u
        hr.append([(p[0], p[1], z) for p, z in heel_ring(sc, 0.35 * u, z)])
    V, F = S.loft(hr, closed_u=True, cap=True)
    nh = len(hr)
    mi = [1 if j >= nh - 3 else 0 for j in range(nh - 1) for _ in range(64)] + [0, 1]
    O('heel', V, F, mats=[HEEL, RUBBER], mat_idx=mi, sharp=40)

    # --- mũi giày (vamp): lưới (θ ngang, s dọc) + bề dày
    def h_of(x):
        base = 1.75 + 2.1 * (1 - sstep(12.5, 21.5, x)) ** 1.2
        front = math.sqrt(max(0.0, 1 - ((x - 21.6) / (XMAX - 21.6 + 0.02)) ** 2)) if x > 21.6 else 1.0
        return base * front

    def xstart(th):
        return 9.3 + 5.4 * math.sin(th) ** 1.5

    NTH, NS = 46, 64
    XE = XMAX + 0.05

    def vamp_pt(th, s, off=0.0):
        x0 = xstart(th)
        x = x0 + (XE - x0) * (1 - (1 - s) ** 1.15)
        yo, yi = yrange(x, 0.09 - off)
        yc, hw = (yo + yi) / 2, (yi - yo) / 2
        h = max(0.0, h_of(x) - off)
        y = yc - hw * math.cos(th)
        sn = math.sin(th)
        z = z_ins(x) - 0.38 + (h + 0.38) * (sn ** 0.38 if sn > 0 else 0)
        return (x, y, z)

    TH = np.linspace(0, math.pi, NTH)
    SS = np.linspace(0, 1, NS)
    outer = [[vamp_pt(th, s) for th in TH] for s in SS]
    inner = [[vamp_pt(th, s, 0.13) for th in TH] for s in SS]
    Vv = [p for row in outer for p in row] + [p for row in inner for p in row]
    n1 = NS * NTH
    Fv, mv = [], []
    for j in range(NS - 1):
        for k in range(NTH - 1):
            a, b, c, d = j * NTH + k, j * NTH + k + 1, (j + 1) * NTH + k + 1, (j + 1) * NTH + k
            Fv.append((a, b, c, d)); mv.append(0)
            Fv.append((n1 + d, n1 + c, n1 + b, n1 + a)); mv.append(1)
    # bịt đầu mũi (s = 1)
    for base, rev in ((0, False), (n1, True)):
        row = [base + (NS - 1) * NTH + k for k in range(NTH)]
        c = len(Vv); Vv.append(tuple(np.mean([Vv[i] for i in row], 0)))
        for k in range(NTH - 1):
            f = (row[k], row[k + 1], c)
            Fv.append(f[::-1] if rev else f); mv.append(0 if not rev else 1)
    # mép miệng giày (s = 0) nối ngoài–trong
    for k in range(NTH - 1):
        Fv.append((k + 1, k, n1 + k, n1 + k + 1)); mv.append(2)
    O('vamp', Vv, Fv, mats=[TAN, LINING, EDGE], mat_idx=mv)
    # viền cuộn quanh miệng giày + đường chỉ cách mép 0.32
    edge = np.array([vamp_pt(th, 0.0, 0.065) for th in np.linspace(0.02, math.pi - 0.02, 120)])
    O('topline', *S.tube(edge, 0.075, 8), EDGE)
    parts = []
    st = np.array([vamp_pt(th, 0.035) for th in np.linspace(0.08, math.pi - 0.08, 400)])
    st = S.resample(st, step=0.16)
    for k in range(1, len(st) - 1, 1):
        t = st[k + 1] - st[k - 1]; t /= np.linalg.norm(t)
        c = st[k]
        nrm = np.cross(t, np.array([1.0, 0, 0])); nrm = nrm if nrm[2] > 0 else -nrm
        q = [c - t * 0.05, c + nrm * 0.025 + np.cross(t, nrm) * 0.018, c + t * 0.05, c + nrm * 0.025 - np.cross(t, nrm) * 0.018]
        parts.append((q, [(0, 1, 2, 3)]))
    O('stitch', *S.merge(parts), THREAD, smooth=False)

    # --- quai sau gót (slingback): từ góc sau mũi giày vòng qua gót
    zA = z_ins(9.3) + 0.15
    zh = z_ins(0.5) + 3.9
    yo9, yi9 = yrange(9.3, 0.1)
    pts = [(9.35, yo9, zA - 0.2), (8.2, yo9 - 0.25, zA + 1.5), (5.6, -3.45, zh - 0.9), (2.6, -3.35, zh), (0.2, -2.3, zh + 0.2),
           (-0.85, 0.0, zh + 0.25), (0.2, 2.3, zh + 0.2), (2.6, 3.35, zh), (5.6, 3.45, zh - 0.9), (8.2, yi9 + 0.25, zA + 1.5),
           (9.35, yi9, zA - 0.2)]
    SP = S.resample(S.catmull(np.array(pts, float), 14), step=0.08)
    T = np.gradient(SP, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    cen = np.array([4.0, 0.0, zh - 0.5])
    rr = []
    for p, t in zip(SP, T):
        outw = p - cen; outw[2] = 0; outw -= np.dot(outw, t) * t; outw /= np.linalg.norm(outw)
        up = np.cross(outw, t); up = up if up[2] > 0 else -up
        w, th = 0.3, 0.07
        rr.append([p + up * a + outw * b for a, b in ((-w, -th), (w, -th), (w, th), (-w, th))])
    V, F = S.loft(rr, closed_u=True, cap=True)
    O('strap', V, F, STRAP, smooth=False)
    # khóa cài vàng phía ngoài (bên -y) + đầu quai thừa
    kb = int(len(SP) * 0.27)
    p, t = SP[kb], T[kb]
    outw = p - cen; outw[2] = 0; outw -= np.dot(outw, t) * t; outw /= np.linalg.norm(outw)
    up = np.cross(outw, t); up = up if up[2] > 0 else -up
    frame = S.rrect2(1.0, 1.25, 0.18, 4)
    path = [p + outw * 0.16 + t * a + up * b for a, b in frame]
    O('buckle', *S.tube(np.array(path), 0.05, 8, closed=True), GOLD)
    O('prong', *S.tube(np.array([p + outw * 0.2 + up * 0.55, p + outw * 0.28, p + outw * 0.2 - up * 0.45]), 0.03, 6), GOLD)
    return root


R = build_shoe('shoeR')
R.location = (-1.0, -5.3, 0); R.rotation_euler = (0, 0, math.radians(-8))
Lf = build_shoe('shoeL', mirror=True)
Lf.location = (-4.2, 5.0, 0); Lf.rotation_euler = (0, 0, math.radians(6))
for ob in (R, Lf):
    ob.location.x -= 9.5

# ------------------------------------------------------------------ studio: phông trắng sáng
GROUND = S.principled('backdrop', (0.86, 0.85, 0.84), rough=0.95, spec=0.12)
S.backdrop(GROUND, size=500, sweep_back=(90, 60, 400))
S.world((0.95, 0.95, 0.95), 0.45)
S.area('key', (-80, -80, 105), 110, 3.0e5, (1.0, 0.97, 0.93), target=(0, 0, 4), size_y=80)
S.area('fill', (100, -60, 40), 120, 1.5e5, (0.96, 0.97, 1.0), target=(0, 0, 4), size_y=90)
S.area('top', (0, 10, 150), 100, 2.0e5, target=(0, 0, 0), size_y=100)
S.area('rim', (40, 100, 60), 60, 1.1e5, (1.0, 0.96, 0.92), target=(0, 0, 6), size_y=30)
S.area('bg', (0, 50, 50), 150, 2.6e5, target=(0, 160, 40), size_y=80)
S.camera((0, 0, 4.2), 18, 80, lens=85, fstop=14)
S.render(bounces=dict(glossy=4, diffuse=3))
