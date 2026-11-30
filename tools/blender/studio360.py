"""Dream Labs — phần dùng chung cho các bàn xoay 360° dựng bằng code (túi, giày, nhẫn, bộ dưỡng da).

Cùng chuẩn với watch360.py: Cycles + khử nhiễu, đèn softbox studio cố định, vật đặt trên bàn xoay (empty `rig`),
camera nghiêng xuống 15–20°, khung PNG NNN.png; khung đã có thì bỏ qua (chạy lại để render tiếp khi bị ngắt).
Mỗi kịch bản sản phẩm: `import studio360 as S`, gọi S.setup(...) rồi dựng mô hình con của S.rig, cuối cùng S.render().
Nén bằng watch360_pack.py --src <khung> --dst img/real/<tên>-360.
"""
import os, sys, math, time, argparse
import numpy as np
import bpy, bmesh, mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = math.tau
A = None
scn = None
rig = None


def args(name, size=1000, samples=128, frames=72, start=0.0, light=1.0):
    global A
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=size)
    ap.add_argument('--samples', type=int, default=samples)
    ap.add_argument('--frames', type=int, default=frames)
    ap.add_argument('--stills', default='')
    ap.add_argument('--start', type=float, default=start, help='góc của khung đầu (độ)')
    ap.add_argument('--out', default=os.path.join(HERE, 'out', name))
    ap.add_argument('--cpu', action='store_true')
    ap.add_argument('--light', type=float, default=light)
    ap.add_argument('--blend', default='')
    A = ap.parse_args(argv)
    A.name = name
    return A


def setup():
    global scn, rig
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    rig = bpy.data.objects.new('turntable', None)
    scn.collection.objects.link(rig)
    return scn, rig


# ------------------------------------------------------------------ hình học
def obj_from(name, verts, faces, mat=None, smooth=True, sharp=None, mats=None, mat_idx=None, parent='rig'):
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
    if parent == 'rig':
        parent = rig
    if parent:
        ob.parent = parent
    return ob


def revolve(profile, seg=160):
    """profile: [(r,h)] → mesh tròn xoay quanh trục z; điểm r=0 gộp thành 1 đỉnh."""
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


def loft(rings, closed_u=True, closed_v=False, cap=False):
    """rings: mảng (n_v, n_u, 3) → lưới tứ giác. closed_u: mỗi vòng khép kín."""
    R = np.asarray(rings, float)
    nv, nu = R.shape[:2]
    V = R.reshape(-1, 3)
    F = []
    for j in range(nv - 1 + (1 if closed_v else 0)):
        j2 = (j + 1) % nv
        for k in range(nu - (0 if closed_u else 1)):
            k2 = (k + 1) % nu
            F.append((j * nu + k, j * nu + k2, j2 * nu + k2, j2 * nu + k))
    if cap:
        F.append(tuple(range(nu - 1, -1, -1)))
        F.append(tuple((nv - 1) * nu + k for k in range(nu)))
    return V, F


def tube(P, r, n=12, closed=False, cap=True, scale_fn=None, up=None):
    """ống tròn theo đường P (m×3)."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    ref = np.array(up if up is not None else (0, 0, 1.0))
    rings = []
    prevN = None
    for i, (p, t) in enumerate(zip(P, T)):
        if prevN is None:
            a = ref if abs(np.dot(ref, t)) < 0.9 else np.array([1.0, 0, 0])
            N = np.cross(t, np.cross(a, t))
        else:
            N = prevN - np.dot(prevN, t) * t
        N /= np.linalg.norm(N); prevN = N
        B = np.cross(t, N)
        rr = r * (scale_fn(i / max(1, len(P) - 1)) if scale_fn else 1)
        rings.append([p + (N * math.cos(a) + B * math.sin(a)) * rr for a in np.linspace(0, TAU, n, endpoint=False)])
    V, F = loft(rings, closed_v=closed)
    if cap and not closed:
        V = list(V)
        m = len(rings)
        c0 = len(V); V.append(P[0]); c1 = len(V); V.append(P[-1])
        F += [(c0, (k + 1) % n, k) for k in range(n)]
        F += [(c1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n) for k in range(n)]
    return V, F


def torus(R, r, nu=48, nv=12, center=(0, 0, 0), axis='z'):
    V = []
    for i in range(nu):
        a = i / nu * TAU
        for j in range(nv):
            b = j / nv * TAU
            x, y, z = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)
            if axis == 'x':
                x, y, z = z, x, y
            elif axis == 'y':
                x, y, z = x, z, y
            V.append((x + center[0], y + center[1], z + center[2]))
    F = [(i * nv + j, i * nv + (j + 1) % nv, ((i + 1) % nu) * nv + (j + 1) % nv, ((i + 1) % nu) * nv + j) for i in range(nu) for j in range(nv)]
    return V, F


def box(cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    V = [(cx + x * hx, cy + y * hy, cz + z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F


def merge(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V += [tuple(x) for x in v]; F += [tuple(i + off for i in ff) for ff in f]; off += len(v)
    return V, F


def rrect2(w, h, r, n=6):
    """chữ nhật bo góc 2D (ngược chiều kim đồng hồ), tâm 0."""
    hw, hh = w / 2, h / 2
    r = min(r, hw - 1e-4, hh - 1e-4)
    pts = []
    for cx, cy, a0 in ((hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)):
        for j in range(n + 1):
            a = math.radians(a0 + 90 * j / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts)


def catmull(pts, n, closed=False):
    pts = np.asarray(pts, float)
    if closed:
        P = np.vstack([pts[-1], pts, pts[0], pts[1]])
        seg = len(pts)
    else:
        P = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
        seg = len(pts) - 1
    out = []
    for i in range(seg):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(pts[-1])
    return np.array(out)


def resample(P, n=None, step=None, closed=False):
    P = np.asarray(P, float)
    Q = np.vstack([P, P[:1]]) if closed else P
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    if n is None:
        n = max(2, int(round(d[-1] / step)) + (0 if closed else 1))
    s = np.linspace(0, d[-1], n, endpoint=not closed)
    return np.stack([np.interp(s, d, Q[:, k]) for k in range(Q.shape[1])], 1)


def modifier(ob, kind, **kw):
    md = ob.modifiers.new(kind.lower(), kind)
    for k, v in kw.items():
        setattr(md, k, v)
    return md


def bevel(ob, w, seg=2, angle=None):
    md = ob.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    if angle:
        md.angle_limit = math.radians(angle)
    return md


def hull(points, name, mat, smooth=False, parent='rig'):
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    ob.parent = rig if parent == 'rig' else parent
    if smooth:
        me.shade_smooth()
    return ob


def text_mesh(body, size, name='label', font='PlayfairDisplay-Regular.ttf', spacing=1.4, extrude=0.0005):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body
    try:
        cu.font = bpy.data.fonts.load(os.path.join(HERE, 'fonts', font))
    except Exception:
        pass
    cu.size = size; cu.space_character = spacing; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    tob = bpy.data.objects.new(name + '_tmp', cu); scn.collection.objects.link(tob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(dg))
    bpy.data.objects.remove(tob)
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ vật liệu
def node_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def principled(name, color, metal=0.0, rough=0.5, coat=0.0, coat_rough=0.1, bump=None, rough_var=None, spec=0.5,
               sss=0.0, sss_radius=(1, 0.6, 0.4), sss_scale=0.1, sheen=0.0, coords='Object', ret_nodes=False):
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
        b.inputs['Subsurface Radius'].default_value = sss_radius
        b.inputs['Subsurface Scale'].default_value = sss_scale
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    nt.links.new(b.outputs[0], out.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if bump:
        scale, strength = bump[:2]
        dist = bump[2] if len(bump) > 2 else 0.01
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs[coords], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if rough_var:
        sc, lo, hi = rough_var
        nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = sc
        nt.links.new(tc.outputs[coords], nz2.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        nt.links.new(nz2.outputs['Fac'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    if ret_nodes:
        return m, nt, b, tc
    return m


def shadow_pass_glass(name, ior, color=(1, 1, 1), rough=0.0):
    """kính: tia bóng đổ đi xuyên (không cần caustics) để bên trong vẫn sáng."""
    m, nt, out = node_mat(name)
    g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = ior; g.inputs['Roughness'].default_value = rough
    g.inputs['Color'].default_value = (*color, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*color, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
    nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


# ------------------------------------------------------------------ studio
def backdrop(mat, size=600, sweep_back=None):
    """sàn liền; sweep_back=(y, R, H): uốn cong lên thành phông phía sau (khuất khung)."""
    if not sweep_back:
        gv = [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)]
        return obj_from('backdrop', gv, [(0, 1, 2, 3)], mat, smooth=False, parent=None)
    y0, R, H = sweep_back
    prof = [(-size, 0)] + [(y0 + R * math.sin(a), R - R * math.cos(a)) for a in np.linspace(0, math.pi / 2, 16)] + [(y0 + R, H)]
    V = []
    for x in (-size, size):
        for y, z in prof:
            V.append((x, y, z))
    n = len(prof)
    F = [(k, n + k, n + k + 1, k + 1) for k in range(n - 1)]
    return obj_from('backdrop', V, F, mat, smooth=True, parent=None)


def world(color, strength):
    w = bpy.data.worlds.new('w'); scn.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    return w


def look(d):
    return mathutils.Vector(d).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, size, power, color=(1, 1, 1), target=(0, 0, 0), shape='RECTANGLE', size_y=None, spread=180, shadow_soft=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power * A.light; ld.color = color
    ld.shape = shape; ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld); scn.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = look(np.array(target) - np.array(loc))
    return ob


def sun(name, direction, strength, angle_deg=1.0, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = strength * A.light; ld.angle = math.radians(angle_deg); ld.color = color
    ob = bpy.data.objects.new(name, ld); scn.collection.objects.link(ob)
    ob.rotation_euler = look(np.array(direction, float))      # trục -Z của đèn = hướng tia nắng đi
    return ob


def camera(target, tilt_deg, dist, lens=90, fstop=11, shift_y=0.0):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
    cd.clip_start = dist * 0.05; cd.clip_end = dist * 50
    cd.dof.use_dof = fstop > 0
    if fstop > 0:
        cd.dof.aperture_fstop = fstop
    cd.shift_y = shift_y
    cam = bpy.data.objects.new('cam', cd); scn.collection.objects.link(cam); scn.camera = cam
    tgt = mathutils.Vector(target); tilt = math.radians(tilt_deg)
    cam.location = tgt + mathutils.Vector((0, -dist * math.cos(tilt), dist * math.sin(tilt)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = dist
    return cam


def render(bounces=None, look_name='AgX - Medium High Contrast', exposure=0.0, caustics=False, threshold=0.02):
    r = scn.render
    r.engine = 'CYCLES'
    r.resolution_x = r.resolution_y = A.size; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
    r.film_transparent = False
    cy = scn.cycles
    cy.samples = A.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = threshold
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    b = dict(max=8, diffuse=3, glossy=4, transmission=6, transparent=8)
    b.update(bounces or {})
    cy.max_bounces = b['max']; cy.diffuse_bounces = b['diffuse']; cy.glossy_bounces = b['glossy']
    cy.transmission_bounces = b['transmission']; cy.transparent_max_bounces = b['transparent']
    cy.caustics_reflective = caustics; cy.caustics_refractive = caustics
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
        scn.view_settings.look = look_name
    except Exception:
        pass
    scn.view_settings.exposure = exposure

    tag = f'[{A.name}]'
    print(f'{tag} thiết bị: {cy.device} · {A.size}px · {A.samples} sample · {A.frames} khung', flush=True)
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
        print(f'{tag} khung {i + 1}/{A.frames}: {el:.1f}s · còn ~{(len(todo) - n - 1) * el / 60:.0f} phút', flush=True)
    print(f'{tag} xong sau {(time.time() - t_all) / 60:.1f} phút', flush=True)
