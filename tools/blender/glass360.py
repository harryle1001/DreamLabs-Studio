"""Dream Labs — chai/lọ thủy tinh xoay 360° cho Phòng mẫu (cùng chuẩn với watch360.py).

Năm sản phẩm, dựng hoàn toàn bằng code (không tải mô hình), không logo hay tên hãng:
  perfume-amber  chai nước hoa chữ nhật đáy dày, nước hoa hổ phách, nắp thép bóng, ống hút trong   (đối xứng 180°)
  perfume-pink   chai mài giác 9 mặt, nước hoa hồng nhạt, vòng cổ thép khía, đầu xịt               (đối xứng 120°)
  bottle-frost   chai thủy tinh mờ phun cát, nút pha lê cắt vát, vòng cổ thép                       (đối xứng 180°)
  decanter       bình pha lê vuông đáy dày, rượu cognac, đặt trên đá granite đen                   (đối xứng 90°)
  candle-green   cốc nến thủy tinh xanh rêu, nắp gỗ óc chó, nhãn giấy "CONCEPT", đế đá cẩm thạch xanh
Vật đối xứng xoay: chỉ render phần khung trong một chu kỳ đối xứng rồi chép ra đủ vòng (ảnh giống hệt nhau).
Camera nghiêng xuống ~17°, tiêu cự 90mm, softbox cố định, nền liền mạch, bóng mềm dưới vật.

  python tools/blender/glass360.py -- --item perfume-amber [--size 1000] [--samples 96] [--frames 72] [--stills 0,9]
Khung PNG ra tools/blender/out/<item>/NNN.png, rồi:
  python tools/blender/watch360_pack.py --src tools/blender/out/<item> --dst img/real/<item>-360
Khung đã có thì bỏ qua (chạy lại để render tiếp khi bị ngắt). Đơn vị cảnh: 1 = 1 cm.
"""
import os, sys, math, time, shutil, argparse
import numpy as np
import bpy
import bmesh
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = ('perfume-amber', 'perfume-pink', 'bottle-frost', 'decanter', 'candle-green')

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--item', required=True, choices=ITEMS)
ap.add_argument('--size', type=int, default=0, help='mặc định 1000 (72 khung) hoặc 900 (36 khung)')
ap.add_argument('--samples', type=int, default=96)
ap.add_argument('--frames', type=int, default=0)
ap.add_argument('--stills', default='')
ap.add_argument('--start', type=float, default=-30.0)
ap.add_argument('--out', default='')
ap.add_argument('--blend', default='')
A = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
TAU = math.tau


# ------------------------------------------------------------------ hình học
def obj_from(name, verts, faces, mat=None, smooth=True, sharp=None, parent=None, uv=None, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    me.validate(clean_customdata=False)
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
    if uv is not None:
        lay = me.uv_layers.new(name='UV')
        lay.data.foreach_set('uv', np.asarray([uv[li.vertex_index] for li in me.loops], dtype=np.float32).ravel())
    if smooth:
        me.shade_smooth()
        if sharp:
            me.set_sharp_from_angle(angle=math.radians(sharp))
    else:
        me.shade_flat()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def rr_ring(w, d, r, z, nc=10, ns=4):
    """vòng chữ nhật bo góc (rộng w theo x, sâu d theo y), số điểm luôn = 4*(nc+ns) để nối các vòng với nhau."""
    r = max(1e-4, min(r, w / 2 - 1e-4, d / 2 - 1e-4))
    cx, cy = w / 2 - r, d / 2 - r
    cs = [(cx, cy), (-cx, cy), (-cx, -cy), (cx, -cy)]
    P = []
    for q in range(4):
        ox, oy = cs[q]
        for k in range(nc + 1):
            a = (q + k / nc) * math.pi / 2
            P.append((ox + r * math.cos(a), oy + r * math.sin(a), z))
        a = (q + 1) * math.pi / 2
        p0 = np.array((ox + r * math.cos(a), oy + r * math.sin(a)))
        nx_, ny_ = cs[(q + 1) % 4]
        p1 = np.array((nx_ + r * math.cos(a), ny_ + r * math.sin(a)))
        for k in range(1, ns):
            p = p0 + (p1 - p0) * k / ns
            P.append((p[0], p[1], z))
    return np.array(P)


def circ_ring(r, z, n, rot=0.0):
    return np.array([(r * math.cos(rot + k / n * TAU), r * math.sin(rot + k / n * TAU), z) for k in range(n)])


def loft(rings, tri=False):
    """rings: mảng (N,3) cùng N, hoặc ('pt', (x,y,z)) để khép thành một đỉnh. Trả (V, F)."""
    V, F, idx = [], [], []
    for rg in rings:
        if isinstance(rg, tuple) and rg[0] == 'pt':
            idx.append([len(V)]); V.append(rg[1])
        else:
            idx.append(list(range(len(V), len(V) + len(rg)))); V.extend(map(tuple, rg))
    for a, b in zip(idx[:-1], idx[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1:
                F.append((a[0], b[k], b[k2]))
            elif len(b) == 1:
                F.append((a[k], b[0], a[k2]))
            elif tri:
                F.append((a[k], b[k], b[k2])); F.append((a[k], b[k2], a[k2]))
            else:
                F.append((a[k], b[k], b[k2], a[k2]))
    return V, F


def revolve(profile, seg=128):
    return loft([('pt', (0, 0, h)) if r < 1e-6 else circ_ring(r, h, seg) for r, h in profile])


def rr_loft(secs, nc=10, ns=4):
    """secs: [(w, d, r, z)] hoặc ('pt', z)."""
    return loft([('pt', (0, 0, s[1])) if s[0] == 'pt' else rr_ring(*s, nc=nc, ns=ns) for s in secs])


# ------------------------------------------------------------------ vật liệu
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def principled(name, color, metal=0.0, rough=0.5, coat=0.0, coat_rough=0.1, bump=None, rough_var=None, spec=0.5,
               sss=0.0, sss_r=(1, 0.6, 0.4)):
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
        b.inputs['Subsurface Scale'].default_value = 0.4
    nt.links.new(b.outputs[0], out.inputs[0])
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
    return m, nt, b


def glass(name, tint=(1, 1, 1), ior=1.5, rough=0.0, shadow=0.82, frost=None):
    """thủy tinh khúc xạ thật; tia bóng đổ đi xuyên qua có pha màu (thay cho caustics) để bóng chai trong và sáng như ảnh chụp."""
    m, nt, out = node_mat(name)
    g = nt.nodes.new('ShaderNodeBsdfPrincipled')
    g.inputs['Base Color'].default_value = (*tint, 1)
    g.inputs['Transmission Weight'].default_value = 1.0
    g.inputs['IOR'].default_value = ior
    g.inputs['Roughness'].default_value = rough
    if frost:                                    # phun cát: nhám thay đổi nhẹ theo hạt
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 4
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = frost[0]; mr.inputs['To Max'].default_value = frost[1]
        nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], g.inputs['Roughness'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], g.inputs['Normal'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value = (*[shadow * c for c in tint], 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
    nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def liquid(name, tint, ior=1.36, shadow=0.75, absorb=None):
    """chất lỏng: khúc xạ ở mặt + hấp thụ thể tích (chỗ dày màu đậm hơn, như rượu/nước hoa thật)."""
    m = glass(name, tint, ior, 0.0, shadow)
    if absorb:
        nt = m.node_tree
        va = nt.nodes.new('ShaderNodeVolumeAbsorption')
        va.inputs['Color'].default_value = (*absorb[0], 1); va.inputs['Density'].default_value = absorb[1]
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        nt.links.new(va.outputs[0], out.inputs['Volume'])
    return m


STEEL = principled('steel', (0.86, 0.86, 0.87), metal=1, rough=0.06)[0]
STEEL_B = principled('steel_brushed', (0.80, 0.80, 0.81), metal=1, rough=0.22, rough_var=(80, 0.17, 0.28))[0]
DARK = principled('dark', (0.02, 0.02, 0.02), rough=0.5)[0]

# ------------------------------------------------------------------ bàn xoay
rig = bpy.data.objects.new('turntable', None); scn.collection.objects.link(rig)

C = dict(bg=(0.4, 0.4, 0.4), world=0.05, dist=36.0, tgt=4.5, lens=90, sym=1, frames=72, light=1.0, exposure=0.0)


def cap_cyl(r, z0, h, bev=0.05, seg=128, top_dimple=0.0):
    pr = [(0, z0), (r - bev, z0), (r - bev * 0.3, z0 + bev * 0.3), (r, z0 + bev), (r, z0 + h - bev),
          (r - bev * 0.3, z0 + h - bev * 0.3), (r - bev, z0 + h)]
    if top_dimple:
        pr += [(r * 0.55, z0 + h), (r * 0.45, z0 + h - top_dimple), (0, z0 + h - top_dimple)]
    else:
        pr += [(0, z0 + h)]
    return revolve(pr, seg)


# ================================================================== 1) chai hổ phách chữ nhật
def build_perfume_amber():
    W, D, H, R, T, BASE = 5.4, 3.3, 7.0, 0.32, 0.30, 1.05
    G = glass('glass_amber', (0.985, 0.99, 0.985))
    L = liquid('juice_amber', (1.0, 0.8, 0.55), shadow=0.6, absorb=((1.0, 0.80, 0.22), 1.3))
    b = 0.07
    v, f = rr_loft([('pt', 0.0), (W - 2 * b, D - 2 * b, R - b, 0.0), (W - b * 0.6, D - b * 0.6, R - b * 0.3, b * 0.3),
                    (W, D, R, b), (W, D, R, H - b), (W - b * 0.6, D - b * 0.6, R - b * 0.3, H - b * 0.3),
                    (W - 2 * b, D - 2 * b, R - b, H),
                    (1.55, 1.55, 0.775, H), (1.5, 1.5, 0.75, H + 0.04), (1.5, 1.5, 0.75, H + 0.55),
                    (0.84, 0.84, 0.42, H + 0.55), (0.84, 0.84, 0.42, H - 0.30),
                    (W - 2 * T - 0.25, D - 2 * T - 0.25, 0.12, H - T - 0.02),
                    (W - 2 * T, D - 2 * T, R * 0.45, H - T - 0.12), (W - 2 * T, D - 2 * T, R * 0.45, BASE + 0.12),
                    (W - 2 * T - 0.24, D - 2 * T - 0.24, 0.12, BASE), ('pt', BASE)])
    obj_from('bottle', v, f, G, sharp=40, parent=rig)
    e = 0.012
    lvl = H - 1.15
    v, f = rr_loft([('pt', BASE + e), (W - 2 * T - 0.24 - 2 * e, D - 2 * T - 0.24 - 2 * e, 0.12, BASE + e),
                    (W - 2 * T - 2 * e, D - 2 * T - 2 * e, R * 0.45, BASE + 0.12 + e),
                    (W - 2 * T - 2 * e, D - 2 * T - 2 * e, R * 0.45, lvl), ('pt', lvl)])
    obj_from('juice', v, f, L, sharp=40, parent=rig)
    # ống hút nhựa trong
    v, f = revolve([(0, BASE + 0.08), (0.075, BASE + 0.08), (0.075, H + 0.5), (0, H + 0.5)], 24)
    obj_from('tube', v, f, glass('tube', (0.97, 0.97, 0.97), 1.49), parent=rig)
    # vòng bấm cổ + nắp trụ thép bóng
    v, f = cap_cyl(0.92, H + 0.02, 0.62, 0.04)
    obj_from('collar', v, f, STEEL_B, sharp=50, parent=rig)
    v, f = cap_cyl(1.18, H + 0.66, 2.55, 0.06)
    obj_from('cap', v, f, STEEL, sharp=50, parent=rig)
    v, f = revolve([(1.185, H + 0.70), (1.19, H + 0.70), (1.19, H + 0.735), (1.185, H + 0.735)], 128)   # khe viền
    obj_from('capline', v, f, DARK, parent=rig)
    C.update(bg=(0.33, 0.43, 0.38), world=0.06, dist=37.0, tgt=5.0, sym=2, frames=72)


# ================================================================== 2) chai mài giác hồng
def facet_rings(prof, n=9, inset=0.0, zoff=0.0):
    rings = []
    pat = (1.0, 0.93, 0.965)
    for j, (r, z) in enumerate(prof):
        if r < 1e-6:
            rings.append(('pt', (0, 0, z + zoff))); continue
        rot = (j % 2) * (TAU / n / 2)
        pts = []
        for k in range(n):
            a = rot + k / n * TAU
            rr = max(0.05, r * pat[k % 3] - inset)
            pts.append((rr * math.cos(a), rr * math.sin(a), z + zoff))
        rings.append(np.array(pts))
    return rings


def build_perfume_pink():
    G = glass('glass_pink', (0.99, 0.985, 0.985))
    L = liquid('juice_pink', (1.0, 0.9, 0.88), shadow=0.8, absorb=((1.0, 0.80, 0.78), 0.9))
    outer = [(0, 0), (1.35, 0), (1.55, 0.12), (1.95, 1.4), (2.15, 3.6), (1.95, 5.7), (1.45, 7.2), (0.95, 7.9)]
    rings = facet_rings(outer)
    rings += [circ_ring(0.62, 7.95, 9), circ_ring(0.62, 8.25, 9), circ_ring(0.36, 8.25, 9), circ_ring(0.36, 7.6, 9)]
    inner = [(1.05, 7.15), (1.55, 5.6), (1.72, 3.6), (1.55, 1.55), (1.0, 0.85), (0, 0.85)]
    rings += facet_rings([(r, z) for r, z in inner])
    v, f = loft(rings, tri=True)
    obj_from('bottle', v, f, G, smooth=False, parent=rig)
    lvl = 6.3
    e = 0.015
    jr = [(0, 0.85 + e), (1.0 - e, 0.85 + e), (1.55 - e, 1.55), (1.72 - e, 3.6), (1.55 - e, 5.6), (1.32, lvl), (0, lvl)]
    v, f = loft(facet_rings(jr), tri=True)
    obj_from('juice', v, f, L, smooth=False, parent=rig)
    v, f = revolve([(0, 0.9), (0.06, 0.9), (0.06, 8.4), (0, 8.4)], 18)
    obj_from('tube', v, f, glass('tube', (0.97, 0.97, 0.97), 1.49), parent=rig)
    # vòng cổ thép có khía dọc + đầu xịt
    nk, seg = 36, 216
    prof = [(0, 7.88), (0.7, 7.88), (0.74, 7.92), (0.74, 8.9), (0.70, 8.95), (0.5, 8.95), (0.5, 8.98), (0, 8.98)]
    V, F, idx = [], [], []
    for r, z in prof:
        if r < 1e-6:
            idx.append([len(V)]); V.append((0, 0, z)); continue
        ring = []
        for k in range(seg):
            a = k / seg * TAU
            rr = r - (0.018 * (0.5 + 0.5 * math.cos(a * nk)) if 7.95 < z < 8.92 else 0)
            ring.append(len(V)); V.append((rr * math.cos(a), rr * math.sin(a), z))
        idx.append(ring)
    for a, b in zip(idx[:-1], idx[1:]):
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(a) == 1:
                F.append((a[0], b[k], b[k2]))
            elif len(b) == 1:
                F.append((a[k], b[0], a[k2]))
            else:
                F.append((a[k], b[k], b[k2], a[k2]))
    obj_from('ferrule', V, F, STEEL_B, sharp=60, parent=rig)
    v, f = cap_cyl(0.47, 8.98, 0.72, 0.05, top_dimple=0.06)
    obj_from('actuator', v, f, STEEL, sharp=50, parent=rig)
    C.update(bg=(0.58, 0.63, 0.58), world=0.07, dist=36.0, tgt=4.6, sym=3, frames=72)


# ================================================================== 3) chai thủy tinh mờ
def build_bottle_frost():
    W, D, H, R, T, BASE = 4.8, 3.0, 6.0, 0.22, 0.32, 0.9
    G = glass('frost', (0.94, 0.945, 0.955), 1.5, frost=(0.30, 0.40), shadow=0.6)
    L = liquid('juice_clear', (0.985, 0.98, 0.95), shadow=0.9)
    b = 0.06
    v, f = rr_loft([('pt', 0.0), (W - 2 * b, D - 2 * b, R - b, 0.0), (W - b * 0.6, D - b * 0.6, R - b * 0.3, b * 0.3),
                    (W, D, R, b), (W, D, R, H - b), (W - b * 0.6, D - b * 0.6, R - b * 0.3, H - b * 0.3),
                    (W - 2 * b, D - 2 * b, R - b, H),
                    (1.45, 1.45, 0.725, H), (1.4, 1.4, 0.7, H + 0.05), (1.4, 1.4, 0.7, H + 0.5),
                    (0.8, 0.8, 0.4, H + 0.5), (0.8, 0.8, 0.4, H - 0.3),
                    (W - 2 * T - 0.2, D - 2 * T - 0.2, 0.1, H - T),
                    (W - 2 * T, D - 2 * T, R * 0.4, H - T - 0.1), (W - 2 * T, D - 2 * T, R * 0.4, BASE + 0.1),
                    (W - 2 * T - 0.2, D - 2 * T - 0.2, 0.1, BASE), ('pt', BASE)])
    obj_from('bottle', v, f, G, sharp=40, parent=rig)
    e, lvl = 0.012, H - 0.9
    v, f = rr_loft([('pt', BASE + e), (W - 2 * T - 0.2 - 2 * e, D - 2 * T - 0.2 - 2 * e, 0.1, BASE + e),
                    (W - 2 * T - 2 * e, D - 2 * T - 2 * e, R * 0.4, BASE + 0.1 + e), (W - 2 * T - 2 * e, D - 2 * T - 2 * e, R * 0.4, lvl), ('pt', lvl)])
    obj_from('juice', v, f, L, sharp=40, parent=rig)
    # vòng cổ thép
    v, f = cap_cyl(0.86, H + 0.03, 0.5, 0.04)
    obj_from('collar', v, f, STEEL, sharp=50, parent=rig)
    # nút pha lê: khối chữ nhật cắt vát 8 cạnh, mặt phẳng sắc
    z0 = H + 0.53
    cw, cd, ch, cv = 2.5, 1.55, 1.75, 0.38
    secs = [('pt', z0), (0.9, 0.9, 0.45, z0), (0.9, 0.9, 0.45, z0 + 0.12),
            (cw - 2 * cv, cd - 2 * cv, 0.001, z0 + 0.12), (cw, cd, cv * 0.999, z0 + 0.12 + cv),
            (cw, cd, cv * 0.999, z0 + ch - cv), (cw - 2 * cv, cd - 2 * cv, 0.001, z0 + ch), ('pt', z0 + ch)]
    v, f = rr_loft(secs, nc=1, ns=1)
    obj_from('stopper', v, f, glass('crystal', (0.985, 0.99, 1.0), 1.55, shadow=0.85), smooth=False, parent=rig)
    C.update(bg=(0.06, 0.08, 0.095), world=0.05, dist=33.0, tgt=4.35, sym=2, frames=72, light=1.15)


# ================================================================== 4) bình decanter vuông
def build_decanter():
    G = glass('crystal', (0.99, 0.992, 0.995), 1.52)
    L = liquid('cognac', (0.97, 0.85, 0.7), shadow=0.5, absorb=((0.96, 0.62, 0.28), 0.45))
    W, R, H, T, BASE = 8.4, 0.75, 10.6, 0.32, 1.35
    secs = [('pt', 0.0), (W - 0.2, W - 0.2, R - 0.1, 0.0), (W - 0.06, W - 0.06, R - 0.03, 0.03), (W, W, R, 0.1),
            (W, W, R, H), (W - 0.12, W - 0.12, R + 0.1, H + 0.45), (W - 0.5, W - 0.5, R + 0.5, H + 0.95),
            (W - 1.5, W - 1.5, 1.7, H + 1.45), (5.0, 5.0, 2.2, H + 1.85), (3.4, 3.4, 1.7, H + 2.15),
            (2.75, 2.75, 1.375, H + 2.45), (2.6, 2.6, 1.3, H + 2.9), (2.6, 2.6, 1.3, H + 4.4),
            (3.3, 3.3, 1.65, H + 4.55), (3.3, 3.3, 1.65, H + 4.95), (3.0, 3.0, 1.5, H + 5.1), (2.0, 2.0, 1.0, H + 5.1),
            (1.95, 1.95, 0.975, H + 2.8), (2.2, 2.2, 1.1, H + 2.15), (4.2, 4.2, 2.0, H + 1.6),
            (W - 2 * T - 1.4, W - 2 * T - 1.4, 1.6, H + 1.15), (W - 2 * T - 0.4, W - 2 * T - 0.4, R + 0.3, H + 0.6),
            (W - 2 * T, W - 2 * T, R - 0.1, H), (W - 2 * T, W - 2 * T, R - 0.1, BASE + 0.25),
            (W - 2 * T - 0.5, W - 2 * T - 0.5, 0.3, BASE), ('pt', BASE + 0.12)]
    v, f = rr_loft(secs, nc=12, ns=6)
    obj_from('decanter', v, f, G, sharp=50, parent=rig)
    e, lvl = 0.015, 5.4
    v, f = rr_loft([('pt', BASE + 0.12 + e), (W - 2 * T - 0.5 - 2 * e, W - 2 * T - 0.5 - 2 * e, 0.3, BASE + e),
                    (W - 2 * T - 2 * e, W - 2 * T - 2 * e, R - 0.1, BASE + 0.25 + e),
                    (W - 2 * T - 2 * e, W - 2 * T - 2 * e, R - 0.1, lvl), ('pt', lvl)], nc=12, ns=6)
    obj_from('cognac', v, f, L, sharp=50, parent=rig)
    # bệ đá granite đen (đứng yên, tròn)
    gm, nt, b = principled('granite', (0.02, 0.02, 0.02), rough=0.22, spec=0.6)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 9.0
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40.0; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.008, 0.008, 0.009, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (0.12, 0.115, 0.11, 1)
    el = cr.color_ramp.elements.new(0.93); el.color = (0.03, 0.029, 0.028, 1)
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 0.6
    nt.links.new(nz.outputs['Fac'], mx.inputs[0]); nt.links.new(vo.outputs['Distance'], mx.inputs[2])
    nt.links.new(mx.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    v, f = revolve([(0, -2.2), (10.8, -2.2), (10.8, -0.06), (10.77, -0.015), (10.72, 0.0), (0, 0.0)], 192)
    obj_from('plinth', v, f, gm, sharp=50)
    C.update(bg=(0.006, 0.006, 0.006), world=0.0, dist=60.0, tgt=7.2, sym=4, frames=72, light=1.0, exposure=0.2)


# ================================================================== 5) cốc nến xanh rêu
def label_png(path, px=640):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (px, px), (236, 233, 224))
    dr = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(os.path.join(HERE, 'fonts', 'PlayfairDisplay-Regular.ttf'), int(px * 0.085))
    f2 = ImageFont.truetype(os.path.join(HERE, 'fonts', 'PlayfairDisplay-Italic.ttf'), int(px * 0.05))
    ink = (52, 58, 48)
    dr.rectangle([px * 0.06, px * 0.06, px * 0.94, px * 0.94], outline=(150, 146, 134), width=max(1, px // 320))
    for txt, fnt, y in (('CONCEPT', f1, 0.40), ('hand-poured soy candle', f2, 0.54)):
        tw = dr.textlength(txt, font=fnt)
        dr.text(((px - tw) / 2, px * y), txt, font=fnt, fill=ink)
    dr.line([px * 0.42, px * 0.51, px * 0.58, px * 0.51], fill=(150, 146, 134), width=max(1, px // 400))
    im.save(path)
    return path


def build_candle_green():
    Rg, Hg, T, BASE = 3.55, 8.6, 0.3, 0.75
    G = glass('green_glass', (0.04, 0.12, 0.06), 1.5, shadow=0.2)
    bv = 0.25
    pr = [(0, 0.04), (Rg - bv - 0.2, 0.0), (Rg - bv * 0.35, bv * 0.2), (Rg, bv), (Rg, Hg - 0.06), (Rg - 0.03, Hg),
          (Rg - T + 0.03, Hg), (Rg - T, Hg - 0.06), (Rg - T, BASE + 0.25), (Rg - T - 0.2, BASE), (0, BASE + 0.05)]
    v, f = revolve(pr, 160)
    obj_from('tumbler', v, f, G, sharp=60, parent=rig)
    wax, _, _ = principled('wax', (0.92, 0.88, 0.78), rough=0.45, sss=0.6, sss_r=(1.0, 0.8, 0.55))
    e, top = 0.015, 7.2
    v, f = revolve([(0, BASE + 0.05 + e), (Rg - T - 0.2 - e, BASE + e), (Rg - T - e, BASE + 0.25), (Rg - T - e, top + 0.05),
                    (Rg - T - 0.25, top), (0, top - 0.12)], 128)
    obj_from('wax', v, f, wax, parent=rig)
    # nắp gỗ óc chó: vân gỗ bằng wave texture, chốt gỗ lọt vào miệng cốc
    wm, nt, b = principled('walnut', (0.12, 0.06, 0.03), rough=0.42, coat=0.25, coat_rough=0.3)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 6, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 7
    wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 1.4
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.075, 0.037, 0.018, 1); cr.color_ramp.elements[1].color = (0.15, 0.08, 0.04, 1)
    nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    Rl, z0, hl = Rg + 0.08, Hg + 0.01, 1.35
    v, f = revolve([(0, Hg - 0.9), (Rg - T - 0.03, Hg - 0.9), (Rg - T - 0.03, z0), (Rl - 0.1, z0), (Rl - 0.03, z0 + 0.03),
                    (Rl, z0 + 0.1), (Rl, z0 + hl - 0.14), (Rl - 0.04, z0 + hl - 0.04), (Rl - 0.14, z0 + hl), (0, z0 + hl)], 160)
    obj_from('lid', v, f, wm, sharp=50, parent=rig)
    # nhãn giấy cong theo thân cốc
    png = label_png(os.path.join(A.out, '_label.png'))
    lm, nt, b = principled('label', (1, 1, 1), rough=0.8, spec=0.25, bump=(180, 0.05))
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png)
    nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    rl, hw, z1, z2, nu, nv = Rg + 0.012, 3.5 / 2, 2.45, 5.95, 48, 2
    a0 = -math.pi / 2 - hw / rl
    V, UV, F = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = a0 + (i / nu) * (2 * hw / rl)
            V.append((rl * math.cos(a), rl * math.sin(a), z1 + (z2 - z1) * j / nv)); UV.append((i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            k = j * (nu + 1) + i
            F.append((k, k + 1, k + nu + 2, k + nu + 1))
    obj_from('label', V, F, lm, parent=rig, uv=UV, recalc=False)
    # đế đá cẩm thạch xanh
    mm, nt, b = principled('marble', (0.1, 0.16, 0.13), rough=0.18, coat=0.3, coat_rough=0.08)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 10
    nz.inputs['Distortion'].default_value = 1.2
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.6; wv.inputs['Distortion'].default_value = 12
    wv.inputs['Detail'].default_value = 8
    nt.links.new(nz.outputs['Color'], wv.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.16, 0.22, 0.19, 1)
    cr.color_ramp.elements[1].position = 0.09; cr.color_ramp.elements[1].color = (0.03, 0.055, 0.042, 1)
    nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    Rc, hc = 4.75, 0.95
    v, f = revolve([(0, 0), (Rc - 0.1, 0), (Rc - 0.02, 0.03), (Rc, 0.1), (Rc, hc - 0.1), (Rc - 0.02, hc - 0.03), (Rc - 0.1, hc), (0, hc)], 192)
    obj_from('coaster', v, f, mm, sharp=50, parent=rig).location.z = -hc
    for ob in rig.children:
        if ob.name != 'coaster':
            ob.location.z += 0.0
    C.update(bg=(0.45, 0.455, 0.47), world=0.06, dist=46.0, tgt=4.6, sym=1, frames=36, light=1.0)


# ------------------------------------------------------------------ dựng
A.out = A.out or os.path.join(HERE, 'out', A.item)
os.makedirs(A.out, exist_ok=True)
{'perfume-amber': build_perfume_amber, 'perfume-pink': build_perfume_pink, 'bottle-frost': build_bottle_frost,
 'decanter': build_decanter, 'candle-green': build_candle_green}[A.item]()
FR = A.frames or C['frames']
SIZE = A.size or (1000 if FR >= 72 else 900)

# ------------------------------------------------------------------ studio
GROUND = principled('backdrop', C['bg'], rough=0.85, spec=0.25, bump=(3, 0.03))[0]
obj_from('backdrop', [(-9000, -9000, 0), (9000, -9000, 0), (9000, 9000, 0), (-9000, 9000, 0)], [(0, 1, 2, 3)], GROUND, smooth=False).location.z = -2.2 if A.item == 'decanter' else (-0.95 if A.item == 'candle-green' else 0)
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bgn = world.node_tree.nodes['Background']; bgn.inputs[0].default_value = (*[min(1, c * 1.4) for c in C['bg']], 1)
bgn.inputs[1].default_value = C['world']


def area(name, loc, size, power, color=(1, 1, 1), target=(0, 0, 4), size_y=None, spread=180):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
    ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size_y or size
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld); scn.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = mathutils.Vector(np.array(target) - np.array(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


K = 0.085 * C['light']
t = (0, 0, C['tgt'])
if A.item == 'decanter':                    # nền đen: chỉ dải sáng viền hai bên + đèn đỉnh mềm cho rượu sáng lên
    area('stripL', (-34, 14, 20), 7, 2.6e5 * K, (1, 0.97, 0.93), t, size_y=60)
    area('stripR', (34, 14, 20), 7, 2.6e5 * K, (1, 0.97, 0.93), t, size_y=60)
    area('back', (0, 46, 14), 40, 1.2e5 * K, (1, 0.9, 0.78), t, size_y=24)
    area('top', (0, -6, 70), 40, 3.0e5 * K, (1, 0.98, 0.95), t, size_y=30)
    area('kick', (-26, -40, 12), 10, 6e4 * K, (1, 1, 1), t, size_y=40)
else:
    area('key', (-38, -34, 52), 60, 1.15e6 * K, (1.0, 0.97, 0.93), t, size_y=42)       # softbox chính trên-trái-trước
    area('fill', (52, -30, 16), 70, 3.2e5 * K, (0.95, 0.97, 1.0), t, size_y=50)         # tấm hắt phải
    area('top', (0, 6, 70), 50, 6.5e5 * K, (1, 1, 1), t, size_y=50)                     # đèn đỉnh: bóng mềm dưới vật
    area('rim', (16, 48, 28), 30, 3.4e5 * K, (1.0, 0.95, 0.9), t, size_y=14)            # viền sau
    area('stripL', (-40, 8, 18), 6, 1.6e5 * K, (1, 1, 1), t, size_y=50)                 # dải sáng dọc phản trên thủy tinh
    area('stripR', (38, 16, 18), 5, 1.1e5 * K, (1, 1, 1), t, size_y=50)
    area('back', (0, 320, 160), 260, 3.0e6 * K, (1, 1, 1), (0, 120, 0), size_y=160)     # sáng phông xa phía sau: chai trong có nền sáng để khúc xạ

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = C['lens']; cam_d.sensor_width = 36
cam_d.clip_start = 1; cam_d.clip_end = 3000
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 11
cam = bpy.data.objects.new('cam', cam_d); scn.collection.objects.link(cam); scn.camera = cam
tgt = mathutils.Vector(t); tilt = math.radians(17); dist = C['dist']
cam.location = tgt + mathutils.Vector((0, -dist * math.cos(tilt), dist * math.sin(tilt)))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.focus_distance = dist

# ------------------------------------------------------------------ render
r = scn.render
r.engine = 'CYCLES'
r.resolution_x = r.resolution_y = SIZE; r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
cy = scn.cycles
cy.samples = A.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try:
    cy.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
cy.max_bounces = 16; cy.diffuse_bounces = 3; cy.glossy_bounces = 6; cy.transmission_bounces = 14; cy.transparent_max_bounces = 16
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 0.5
cy.device = 'CPU'
if not '--cpu' in sys.argv:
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
scn.view_settings.exposure = C['exposure']

sym = max(1, C['sym'])
if FR % sym:
    sym = 1
N = FR // sym
print(f'[glass360] {A.item}: {SIZE}px · {A.samples} sample · {FR} khung (render {N}, đối xứng {sym})', flush=True)
if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend))

todo = [int(x) for x in A.stills.split(',') if x.strip()] if A.stills else list(range(N))
t_all = time.time()
for n, i in enumerate(todo):
    fp = os.path.join(A.out, f'{i + 1:03d}.png')
    if os.path.exists(fp) and not A.stills:
        continue
    rig.rotation_euler = (0, 0, math.radians(A.start + i * 360.0 / FR))
    r.filepath = fp
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    el = time.time() - t0
    print(f'[glass360] khung {i + 1}/{N}: {el:.1f}s · còn ~{(len(todo) - n - 1) * el / 60:.0f} phút', flush=True)
if not A.stills:
    for i in range(N, FR):                   # chép khung đối xứng (giống hệt về hình học, đèn, bóng)
        shutil.copyfile(os.path.join(A.out, f'{i % N + 1:03d}.png'), os.path.join(A.out, f'{i + 1:03d}.png'))
print(f'[glass360] xong sau {(time.time() - t_all) / 60:.1f} phút', flush=True)
