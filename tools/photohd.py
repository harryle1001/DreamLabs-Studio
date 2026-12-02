#!/usr/bin/env python3
"""Bản nét cao (2560px) cho ảnh demo cũ trong img/photo/ (ảnh Pexels, tên file chứa mã ảnh).
   python tools/photo4k.py [thư mục tải ảnh gốc] [tên…]
   Mỗi ảnh: tải ảnh gốc Pexels, dò đúng khung cắt của ảnh cũ trên ảnh gốc (so khớp mẫu nhiều tỷ lệ),
   cắt lại khung đó từ ảnh gốc và xuất <tên>-hd.webp (cạnh dài tối đa 2560px, không phóng to quá ảnh gốc).
   Ảnh cũ giữ nguyên. Bỏ qua ảnh khớp kém (đã chỉnh màu / ghép) hoặc ảnh gốc không lớn hơn đáng kể.
   Kết quả ghi img/photo/hd.json: {tên: [rộng, cao]} để tools/photohd.js gắn srcset."""
import sys, os, re, json, subprocess
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, 'img', 'photo')
CACHE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.cache/dreamlabs-pexels')
ONLY = set(sys.argv[2:])
os.makedirs(CACHE, exist_ok=True)
OUTJ = os.path.join(PH, 'hd.json')
done = json.load(open(OUTJ)) if os.path.exists(OUTJ) else {}

def fetch(pid):
    p = os.path.join(CACHE, f'{pid}.jpg')
    if not os.path.exists(p) or os.path.getsize(p) < 10000:
        subprocess.run(['curl', '-sSfL', '--retry', '3', '-o', p,
                        f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg'], check=True)
    return p

def gray(im, w):
    k = w / im.size[0]
    return cv2.cvtColor(np.asarray(im.convert('RGB').resize((w, max(1, round(im.size[1] * k))), Image.LANCZOS)), cv2.COLOR_RGB2GRAY)

def locate(orig, old):
    """Tìm khung (x, y, w, h) của ảnh cũ trên ảnh gốc, theo toạ độ ảnh gốc. Trả về (score, box, flipped)."""
    W0 = 900; G = gray(orig, W0); k0 = orig.size[0] / W0
    best = (-1, None, False)
    for flip in (False, True):
        o = old.transpose(Image.FLIP_LEFT_RIGHT) if flip else old
        for frac in np.linspace(.25, 1.0, 61):
            tw = int(W0 * frac); th = round(tw * old.size[1] / old.size[0])
            if th > G.shape[0] or tw < 40: continue
            T = gray(o, tw)
            r = cv2.matchTemplate(G, T, cv2.TM_CCOEFF_NORMED); _, s, _, loc = cv2.minMaxLoc(r)
            if s > best[0]: best = (s, (loc[0] * k0, loc[1] * k0, tw * k0, th * k0), flip)
        if best[0] > .97: break
    # tinh chỉnh ở độ phân giải cao hơn quanh kết quả thô
    s, (x, y, w, h), flip = best
    W1 = 2000; k1 = orig.size[0] / W1
    if orig.size[0] > W1:
        G1 = gray(orig, W1); o = old.transpose(Image.FLIP_LEFT_RIGHT) if flip else old
        for d in np.linspace(-.03, .03, 13):
            tw = int(w / k1 * (1 + d)); th = round(tw * old.size[1] / old.size[0])
            if tw < 40 or th > G1.shape[0] or tw > G1.shape[1]: continue
            T = gray(o, tw); r = cv2.matchTemplate(G1, T, cv2.TM_CCOEFF_NORMED); _, s1, _, loc = cv2.minMaxLoc(r)
            if s1 >= s: s, x, y, w, h = s1, loc[0] * k1, loc[1] * k1, tw * k1, th * k1
    return s, (x, y, w, h), flip

def match_old(out, old):
    """Đưa ảnh mới về đúng tông màu ảnh cũ (khớp histogram từng kênh) và làm mờ lại những vùng ảnh cũ đã làm mờ (logo, chữ)."""
    small = np.asarray(out.resize(old.size, Image.LANCZOS), np.float32); ref = np.asarray(old, np.float32)
    a = np.asarray(out, np.float32); res = np.empty_like(a)
    for c in range(3):
        sv = np.sort(small[..., c].ravel()); rv = np.sort(ref[..., c].ravel())
        q = np.linspace(0, 1, 257); src_q = np.quantile(sv, q); ref_q = np.quantile(rv, q)
        src_q, idx = np.unique(src_q, return_index=True); ref_q = ref_q[idx]
        res[..., c] = np.interp(a[..., c], src_q, ref_q)
        small[..., c] = np.interp(small[..., c], src_q, ref_q)
    # vùng ảnh cũ bị làm mờ: chi tiết (Laplacian) của ảnh cũ thấp hơn hẳn ảnh mới
    lap = lambda x: cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.CV_32F)), (0, 0), 6)
    eo, en = lap(ref), lap(small)
    m = ((eo < .35 * en) & (en > 6)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    nb = int(m.sum())
    if nb > 200:
        m = cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32)
        M = cv2.GaussianBlur(cv2.resize(m, out.size, interpolation=cv2.INTER_LINEAR), (0, 0), out.size[0] / 300)[..., None]
        bl = cv2.GaussianBlur(res, (0, 0), out.size[0] / 120)
        res = res * (1 - M) + bl * M
    else: nb = 0
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)), nb

names = sorted(f[:-5] for f in os.listdir(PH) if f.endswith('.webp') and not f.endswith('-hd.webp'))
for n in names:
    if ONLY and n not in ONLY: continue
    if n in done: continue
    m = re.search(r'-(\d{4,})(?:-|$)', n)
    if not m: print('SKIP (không có mã Pexels)', n); continue
    old = Image.open(os.path.join(PH, n + '.webp')).convert('RGB')
    try: orig = Image.open(fetch(m.group(1))); orig = orig.convert('RGB')
    except Exception as e: print('SKIP (tải lỗi)', n, e); continue
    from PIL import ImageOps
    orig = ImageOps.exif_transpose(orig)
    s, (x, y, w, h), flip = locate(orig, old)
    if s < .85: print(f'SKIP (khớp kém {s:.3f})', n); continue
    x0, y0 = max(0, round(x)), max(0, round(y)); x1, y1 = min(orig.size[0], round(x + w)), min(orig.size[1], round(y + h))
    crop = orig.crop((x0, y0, x1, y1))
    if flip: crop = crop.transpose(Image.FLIP_LEFT_RIGHT)
    k = min(1, 2560 / max(crop.size)); out = crop.resize((round(crop.size[0] * k), round(crop.size[1] * k)), Image.LANCZOS)
    # giữ đúng tỷ lệ khung ảnh cũ
    tw = out.size[0]; th = round(tw * old.size[1] / old.size[0]); out = out.resize((tw, th), Image.LANCZOS)
    if tw < old.size[0] * 1.3: print(f'SKIP (gốc không lớn hơn: {tw} so với {old.size[0]})', n); continue
    out, nb = match_old(out, old)
    out.save(os.path.join(PH, n + '-hd.webp'), quality=80, method=6)
    done[n] = [tw, th]; json.dump(done, open(OUTJ, 'w'), indent=0, sort_keys=True)
    print(f'OK {n}: {old.size[0]}x{old.size[1]} -> {tw}x{th}  khớp {s:.3f}{" lật" if flip else ""}{f"  LÀM MỜ {nb}px" if nb else ""}', flush=True)
print('xong', len(done))
