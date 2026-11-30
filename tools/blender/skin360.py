"""Dream Labs — bộ dưỡng da "Bạch Liên Privé" xoay 360° (mẫu skin-white trong Phòng mẫu).

Dựng bằng code: hai chai vuông nhựa trắng mờ (thân bo góc, vai tròn, cổ ren, vòi nhấn có ống xả), chai lớn đặt
trên khối đá xám rỗ, hộp giấy trắng nhỏ phía sau. Nhãn để trống, chỉ in chữ CONCEPT nhỏ.
Phông trắng ấm hơi hồng, nắng mềm như ảnh chụp gốc.

  python3.11 tools/blender/skin360.py -- [--size 1000] [--samples 64] [--frames 72] [--stills 0,9,18]
Khung ra tools/blender/out/skin360/; nén: watch360_pack.py --src tools/blender/out/skin360 --dst img/real/skin-white-360
Đơn vị: 1 = 1 cm.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import studio360 as S
from studio360 import TAU

A = S.args('skin360', size=1000, samples=64, frames=72, start=-25.0)
scn, rig = S.setup()

# ------------------------------------------------------------------ vật liệu
PLASTIC = S.principled('matte_white', (0.78, 0.77, 0.75), rough=0.48, spec=0.45, sss=0.25, sss_radius=(1.0, 0.8, 0.6),
                       sss_scale=0.25, bump=(220, 0.03, 0.002))
PUMP = S.principled('pump_white', (0.85, 0.84, 0.82), rough=0.32, spec=0.5, sss=0.2, sss_scale=0.15)
PRINT = S.principled('print', (0.30, 0.29, 0.28), rough=0.5)
PAPER = S.principled('paper_box', (0.80, 0.79, 0.77), rough=0.8, spec=0.2, bump=(80, 0.05, 0.003))


def stone_mat():
    m, nt, b, tc = S.principled('stone', (0.08, 0.078, 0.075), rough=0.9, spec=0.25, ret_nodes=True)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5.5
    try:
        vo.feature = 'F1'
    except Exception:
        pass
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value = 16.0
    nt.links.new(tc.outputs['Object'], vo2.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5; nz.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    # lỗ rỗ: chỗ khoảng cách voronoi nhỏ → lõm sâu và tối
    pit1 = nt.nodes.new('ShaderNodeMapRange'); pit1.inputs['From Min'].default_value = 0.0; pit1.inputs['From Max'].default_value = 0.2
    pit1.inputs['To Min'].default_value = 0.0; pit1.inputs['To Max'].default_value = 1.0
    nt.links.new(vo.outputs['Distance'], pit1.inputs['Value'])
    pit2 = nt.nodes.new('ShaderNodeMapRange'); pit2.inputs['From Min'].default_value = 0.0; pit2.inputs['From Max'].default_value = 0.18
    nt.links.new(vo2.outputs['Distance'], pit2.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MINIMUM'
    nt.links.new(pit1.outputs[0], mul.inputs[0]); nt.links.new(pit2.outputs[0], mul.inputs[1])
    h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; h.inputs[1].default_value = 0.35
    nt.links.new(nz.outputs['Fac'], h.inputs[0]); nt.links.new(mul.outputs[0], h.inputs[2])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.15
    nt.links.new(h.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.008, 0.008, 0.0075, 1); cr.color_ramp.elements[1].color = (0.075, 0.072, 0.068, 1)
    cr.color_ramp.elements[0].position = 0.15; cr.color_ramp.elements[1].position = 0.9
    nt.links.new(h.outputs[0], cr.inputs['Fac']); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    return m


STONE = stone_mat()


# ------------------------------------------------------------------ chai vuông có vòi nhấn
def rounded_block(w, d, H, rc, rb, rt, n_rc=6, top_hole=0.0):
    """khối hộp bo: góc đứng rc, mép đáy rb, mép vai rt. Trả (V, F) có nắp đáy/đỉnh."""
    prof = []
    for a in np.linspace(0, math.pi / 2, 7):                 # mép đáy
        prof.append((rb * (1 - math.sin(a)), rb * (1 - math.cos(a))))
    prof.append((0.0, H * 0.5))
    for a in np.linspace(0, math.pi / 2, 9):                 # vai
        prof.append((rt * (1 - math.cos(a)), H - rt + rt * math.sin(a)))
    rings = []
    for inset, z in prof:
        pts = S.rrect2(w - 2 * inset, d - 2 * inset, max(0.05, rc - inset * 0.7), n_rc)
        rings.append([(x, y, z) for x, y in pts])
    V, F = S.loft(rings, closed_u=True)
    V = [tuple(v) for v in V]
    nu = len(rings[0])
    c0 = len(V); V.append((0, 0, 0)); c1 = len(V); V.append((0, 0, H))
    F += [(c0, (k + 1) % nu, k) for k in range(nu)]
    top = (len(rings) - 1) * nu
    F += [(c1, top + k, top + (k + 1) % nu) for k in range(nu)]
    return V, F


def ribbed(profile, ribs=0, depth=0.0, seg=144):
    V, F = S.revolve(profile, seg)
    if ribs:
        V2 = []
        for x, y, z in V:
            r = math.hypot(x, y)
            if r > 1e-6:
                a = math.atan2(y, x)
                k = 1 + depth * max(0.0, math.cos(ribs * a)) ** 0.3 / max(r, 1e-6)
                V2.append((x * k, y * k, z))
            else:
                V2.append((x, y, z))
        V = V2
    return V, F


def bottle(name, w, H, loc, rot_deg, label=False):
    root = bpy.data.objects.new(name, None); scn.collection.objects.link(root); root.parent = rig
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_deg))
    S.obj_from(name + '_body', *rounded_block(w, w, H, 0.85, 0.35, 0.75), PLASTIC, parent=root)
    z = H
    # cổ + nắp ren
    S.obj_from(name + '_neck', *S.revolve([(0, z - 0.1), (1.2, z - 0.1), (1.2, z + 0.45), (0, z + 0.45)], 64), PLASTIC, sharp=50, parent=root)
    v, f = ribbed([(0, z + 0.4), (1.5, z + 0.4), (1.58, z + 0.48), (1.58, z + 1.55), (1.5, z + 1.65), (0.5, z + 1.7), (0, z + 1.7)], ribs=48, depth=0.035)
    S.obj_from(name + '_collar', v, f, PUMP, sharp=50, parent=root)
    # thân vòi + đầu nhấn
    S.obj_from(name + '_stem', *S.revolve([(0, z + 1.6), (0.36, z + 1.6), (0.36, z + 2.6), (0, z + 2.6)], 32), PUMP, sharp=50, parent=root)
    hz = z + 2.55
    S.obj_from(name + '_head', *S.revolve([(0, hz), (0.95, hz), (1.0, hz + 0.08), (1.0, hz + 1.25), (0.9, hz + 1.38), (0.3, hz + 1.42), (0, hz + 1.42)], 64),
               PUMP, sharp=45, parent=root)
    # ống xả nằm ngang, đầu hơi chúc xuống
    P = np.array([(0.6, 0, hz + 0.95), (1.6, 0, hz + 0.98), (2.5, 0, hz + 0.93), (3.05, 0, hz + 0.72), (3.15, 0, hz + 0.5)])
    P = S.resample(S.catmull(P, 10), step=0.06)
    v, f = S.tube(P, 0.33, 20, scale_fn=lambda u: 1 - 0.18 * u)
    S.obj_from(name + '_spout', v, f, PUMP, parent=root)
    S.obj_from(name + '_hole', *S.revolve([(0, 0), (0.16, 0), (0.16, -0.05), (0, -0.05)], 16), PRINT, parent=root).location = (3.16, 0, hz + 0.47)
    if label:
        t = S.text_mesh('CONCEPT', 0.46, name + '_label', spacing=1.9)
        t.parent = root; t.data.materials.append(PRINT)
        t.rotation_euler = (math.radians(90), 0, 0)
        t.location = (0, -w / 2 - 0.004, H * 0.5)
        sub = S.text_mesh('— ESSENCE —', 0.22, name + '_label2', spacing=1.6)
        sub.parent = root; sub.data.materials.append(PRINT)
        sub.rotation_euler = (math.radians(90), 0, 0)
        sub.location = (0, -w / 2 - 0.004, H * 0.5 - 0.75)
    return root


# khối đá xám rỗ (bo nhẹ, hơi méo như đá thật)
st = S.obj_from('stone', *S.box(0, 0, 4.25, 8.6, 8.6, 8.5), STONE, smooth=False)
st.location = (-3.6, 1.2, 0); st.rotation_euler = (0, 0, math.radians(12))
S.bevel(st, 0.35, 3)
dsp_tex = bpy.data.textures.new('stone_disp', 'CLOUDS'); dsp_tex.noise_scale = 2.2
sd = st.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 2; sd.subdivision_type = 'SIMPLE'
dm = st.modifiers.new('disp', 'DISPLACE'); dm.texture = dsp_tex; dm.strength = 0.22; dm.mid_level = 0.5
st.data.shade_smooth()

bottle('tall', 5.9, 13.2, (-3.6, 1.2, 8.5 + 0.05 * 0), 12 + 180, label=True)
bottle('short', 5.0, 9.2, (4.3, -1.6, 0), -14 + 180, label=True)
# hộp giấy trắng phía sau
bx = S.obj_from('box', *S.box(0, 0, 2.4, 4.8, 4.8, 4.8), PAPER, smooth=False)
bx.location = (3.6, 5.2, 0); bx.rotation_euler = (0, 0, math.radians(-22))
S.bevel(bx, 0.05, 2)

# ------------------------------------------------------------------ studio: phông trắng ấm
GROUND = S.principled('backdrop', (0.80, 0.735, 0.71), rough=0.95, spec=0.12)
S.backdrop(GROUND, size=900, sweep_back=(420, 150, 900))
S.world((0.96, 0.90, 0.88), 1.1)
S.area('key', (-85, -70, 95), 120, 3.0e5, (1.0, 0.95, 0.90), target=(0, 0, 9), size_y=90)
S.area('fill', (100, -55, 40), 120, 1.1e5, (0.98, 0.96, 0.96), target=(0, 0, 9), size_y=90)
S.area('top', (0, 10, 150), 100, 1.8e5, target=(0, 0, 0), size_y=100)
S.area('rim', (45, 100, 60), 60, 1.0e5, (1.0, 0.94, 0.9), target=(0, 0, 12), size_y=30)
S.area('bg', (0, 55, 50), 150, 2.4e5, (1.0, 0.96, 0.95), target=(0, 170, 40), size_y=80)
S.camera((0, 0, 10.6), 18, 90, lens=85, fstop=14)
S.render(bounces=dict(glossy=4, diffuse=3), exposure=-0.55)
