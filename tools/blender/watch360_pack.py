"""Nén khung PNG của watch360.py thành WebP cho trình xem 360 (js/spin.js, chế độ turntable).

  python tools/blender/watch360_pack.py [--src tools/blender/out/watch360] [--q 88]
Ra img/real/watch-360/NNN.webp (bản lớn, tối đa 1000px) và img/real/watch-360/m/NNN.webp (720px cho điện thoại).
Render lại nét hơn (vd 1600px trên máy GPU) thì vẫn chạy lệnh này: bản lớn được thu về --big.
"""
import os, sys, glob, argparse
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument('--src', default=os.path.join(HERE, 'out', 'watch360'))
ap.add_argument('--dst', default=os.path.join(ROOT, 'img', 'real', 'watch-360'))
ap.add_argument('--big', type=int, default=1000)
ap.add_argument('--small', type=int, default=720)
ap.add_argument('--q', type=int, default=88)
a = ap.parse_args()

files = sorted(glob.glob(os.path.join(a.src, '[0-9][0-9][0-9].png')))
if not files:
    sys.exit('không thấy khung PNG trong ' + a.src)
os.makedirs(os.path.join(a.dst, 'm'), exist_ok=True)
tot = [0, 0]
for f in files:
    im = Image.open(f).convert('RGB')
    name = os.path.basename(f)[:-4] + '.webp'
    for k, (px, sub) in enumerate(((a.big, ''), (a.small, 'm'))):
        out = os.path.join(a.dst, sub, name)
        (im if im.width <= px else im.resize((px, px), Image.LANCZOS)).save(out, 'WEBP', quality=a.q - 4 * k, method=6)
        tot[k] += os.path.getsize(out)
print(f'{len(files)} khung · bản lớn {tot[0] / 1e6:.2f} MB · bản điện thoại {tot[1] / 1e6:.2f} MB')
