"""Dream Labs — nhẫn vàng hồng đính kim cương "Ánh Triêu" xoay 360° (mẫu ring-rose trong Phòng mẫu).

Dựng bằng code: đai vàng hồng mài giác chéo (các mặt tam giác so le bắt sáng), ổ chấu 6 chấu vàng trắng
có vòng đỡ, viên kim cương giác cắt tròn (mặt bàn, mặt vương miện, đáy nhọn) chiết suất 2.42 có tán sắc
giả lập (3 lớp kính lệch chiết suất). Nhẫn đứng trên nền xám mịn, nắng xiên qua rèm tạo vệt sáng như ảnh gốc.

  python3.11 tools/blender/ring360.py -- [--size 1000] [--samples 96] [--frames 72] [--stills 0,9,18]
Khung ra tools/blender/out/ring360/; nén: watch360_pack.py --src tools/blender/out/ring360 --dst img/real/ring-rose-360
Đơn vị: 1 = 1 mm.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import studio360 as S
from studio360 import TAU

A = S.args('ring360', size=1000, samples=96, frames=72, start=-20.0)
scn, rig = S.setup()

# ------------------------------------------------------------------ vật liệu
ROSE = S.principled('rose_gold', (0.95, 0.60, 0.47), metal=1, rough=0.075)
WHITE = S.principled('white_gold', (0.86, 0.85, 0.84), metal=1, rough=0.06)


def diamond_mat():
    m, nt, out = S.node_mat('diamond')
    add1 = nt.nodes.new('ShaderNodeAddShader'); add2 = nt.nodes.new('ShaderNodeAddShader')
    gl = []
    for col, ior in (((1, 0, 0), 2.408), ((0, 1, 0), 2.418), ((0, 0, 1), 2.432)):
        g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = ior; g.inputs['Roughness'].default_value = 0.0
        g.inputs['Color'].default_value = (*col, 1); gl.append(g)
    nt.links.new(gl[0].outputs[0], add1.inputs[0]); nt.links.new(gl[1].outputs[0], add1.inputs[1])
    nt.links.new(add1.outputs[0], add2.inputs[0]); nt.links.new(gl[2].outputs[0], add2.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.85, 0.85, 0.85, 1)
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
    nt.links.new(add2.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


DIA = diamond_mat()

# ------------------------------------------------------------------ đai nhẫn: trục nhẫn theo x, đứng trên đất
RI, TH, WB = 8.6, 1.75, 2.1          # bán kính trong, bề dày, bề rộng đai
RO = RI + TH
NSEG = 40
rings = []
for j in range(NSEG):
    ph = j / NSEG * TAU                  # φ = 0 ở đỉnh (ổ chấu), tăng theo chiều quanh trục x
    up = abs(math.cos(ph / 2)) ** 10     # 1 ở đỉnh → vai nhẫn dày và rộng lên đỡ ổ chấu
    th = TH + 0.55 * up
    w = WB + 0.5 * up
    zig = (1 if j % 2 else -1) * 0.45 * (w / 2)           # gờ giác chạy zíc-zắc giữa hai mép
    sec = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, th * 0.62), (zig, th), (-w / 2, th * 0.62)]
    d = np.array([0.0, math.sin(ph), math.cos(ph)])
    rings.append([np.array([a, 0, 0]) + d * (RI + r) for a, r in sec])
V, F = S.loft(rings, closed_u=True, closed_v=True)
band = S.obj_from('band', V, F, ROSE, smooth=False)

# ------------------------------------------------------------------ kim cương giác tròn
DR = 3.3                              # bán kính viên (≈ 6.6 mm, ~1 ct)
HC, PD = 0.162 * 2 * DR, 0.431 * 2 * DR
ZG = RO + 0.55 + PD                   # độ cao gờ viên
pts = []
for i in range(32):
    a = i / 32 * TAU
    for z in (0.06, -0.06):
        pts.append((DR * math.cos(a), DR * math.sin(a), ZG + z))
for k in range(8):                    # mặt bàn
    a = (k + 0.5) / 8 * TAU
    pts.append((0.565 * DR * math.cos(a), 0.565 * DR * math.sin(a), ZG + HC))
for k in range(8):                    # đỉnh mặt kite vương miện (nhô nhẹ khỏi mặt nón)
    a = k / 8 * TAU; r = 0.79 * DR
    pts.append((r * math.cos(a), r * math.sin(a), ZG + 0.06 + (HC - 0.06) * (DR - r) / (DR * 0.435) + 0.09))
for k in range(16):                   # giác gờ trên
    a = (k + 0.5) / 16 * TAU; r = 0.93 * DR
    pts.append((r * math.cos(a), r * math.sin(a), ZG + 0.06 + (HC - 0.06) * (DR - r) / (DR * 0.435) + 0.02))
for k in range(8):                    # mặt chính đáy
    a = (k + 0.5) / 8 * TAU; r = 0.52 * DR
    pts.append((r * math.cos(a), r * math.sin(a), ZG - 0.06 - (PD - 0.06) * (DR - r) / DR - 0.05))
for k in range(16):
    a = k / 16 * TAU; r = 0.85 * DR
    pts.append((r * math.cos(a), r * math.sin(a), ZG - 0.06 - (PD - 0.06) * (DR - r) / DR - 0.02))
pts.append((0, 0, ZG - PD))
S.hull(pts, 'diamond', DIA)

# ------------------------------------------------------------------ ổ 6 chấu + vòng đỡ
parts = []
for k in range(6):
    a = (k + 0.5) / 6 * TAU
    dvec = np.array([math.cos(a), math.sin(a), 0.0])
    base_z = RO + 0.1
    ctrl = [np.array([0, 0, base_z - 0.6]) + dvec * 1.3 + np.array([0, 0, 0]),
            np.array([0, 0, base_z + 1.0]) + dvec * 2.1,
            np.array([0, 0, ZG - 1.2]) + dvec * (DR + 0.05),
            np.array([0, 0, ZG]) + dvec * (DR + 0.32),
            np.array([0, 0, ZG + 0.55]) + dvec * (DR + 0.12),
            np.array([0, 0, ZG + 0.78]) + dvec * (DR - 0.42)]
    P = S.resample(S.catmull(np.array(ctrl), 12), step=0.12)
    parts.append(S.tube(P, 0.36, 12, scale_fn=lambda u: 1.0 - 0.18 * u))
    # đầu chấu tròn
    tip = P[-1]
    v, f = S.revolve([(0, 0.36), (0.22, 0.29), (0.31, 0.13), (0.31, -0.05), (0.22, -0.2), (0, -0.28)], 16)
    parts.append(([np.array(q) * np.array([1, 1, 1]) + tip for q in v], f))
parts.append(S.torus(2.35, 0.26, 48, 10, center=(0, 0, ZG - 1.55)))
parts.append(S.torus(1.55, 0.24, 40, 10, center=(0, 0, RO + 0.35)))
S.obj_from('head', *S.merge(parts), WHITE)

# nâng cả nhẫn để đai chạm đất (tâm nhẫn ở độ cao RO)
for ob in rig.children:
    ob.location.z += RO

# ------------------------------------------------------------------ studio: nền xám, nắng xiên qua rèm
GROUND = S.principled('backdrop', (0.235, 0.225, 0.21), rough=0.85, spec=0.25, bump=(0.4, 0.05, 0.3), rough_var=(0.15, 0.7, 0.9))
S.backdrop(GROUND, size=3000, sweep_back=(650, 250, 3000))
S.world((0.42, 0.41, 0.40), 0.55)
SUN_DIR = np.array([0.62, 0.42, -0.66])          # nắng chiếu từ trên-trái-trước xuống
S.sun('sun', SUN_DIR, 5.5, angle_deg=1.2, color=(1.0, 0.93, 0.84))
# rèm: các thanh chắn nắng đặt xa trên đường tia nắng, ngoài khung hình
slat = S.principled('slat', (0.1, 0.1, 0.1), rough=0.9)
c0 = -SUN_DIR / np.linalg.norm(SUN_DIR) * 420
side = np.cross(SUN_DIR, [0, 0, 1.0]); side /= np.linalg.norm(side)
upv = np.cross(side, SUN_DIR); upv /= np.linalg.norm(upv)
parts = []
for k in range(-14, 15):
    c = c0 + upv * k * 30 + side * (k * 4)
    q = [c + side * a + upv * b for a in (-600, 600) for b in (-8.5, 8.5)]
    parts.append((q, [(0, 1, 3, 2)]))
sl = S.obj_from('blinds', *S.merge(parts), slat, smooth=False, parent=None)
sl.visible_camera = False; sl.visible_glossy = False
# softbox + tấm hắt cho kim loại có cái để phản chiếu
S.area('key', (-120, -150, 160), 140, 3.2e5, (1.0, 0.97, 0.94), target=(0, 0, 10), size_y=90)
S.area('card', (170, -60, 50), 160, 1.4e5, (1.0, 1.0, 1.0), target=(0, 0, 12), size_y=110)
S.area('top', (0, 20, 220), 160, 1.8e5, target=(0, 0, 8), size_y=160)
S.area('rim', (40, 180, 70), 90, 1.0e5, (1.0, 0.95, 0.9), target=(0, 0, 12), size_y=40)
S.camera((0, 0, 13.0), 17, 118, lens=100, fstop=22)
S.render(bounces=dict(max=16, glossy=8, transmission=14, transparent=12, diffuse=2), threshold=0.015)
