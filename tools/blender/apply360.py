"""Chuyển một mẫu trong js/samples-product.js sang trình xoay 360° (turntable) và cập nhật i18n/en.json, ja.json.

  python3 tools/blender/apply360.py <id mẫu> <thư mục khung> <file mô tả json>
File mô tả: {"<id>": {"vi": "...", "en": "...", "ja": "..."}}. Ảnh chụp thật cũ giữ ở hàng ảnh phụ (variants), ảnh bìa giữ nguyên.
"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sid, d, descf = sys.argv[1:4]
if not d.startswith('img/'):
    d = 'img/real/' + d.strip('/') + '/'
D = json.load(open(descf, encoding='utf-8'))[sid]
p = os.path.join(ROOT, 'js', 'samples-product.js')
s = open(p, encoding='utf-8').read()
i = s.index(f"id: '{sid}'")
j = s.index('\n }', i)
blk = s[i:j]
old_desc = re.search(r"desc: '((?:[^'\\]|\\.)*)'", blk).group(1)
tone = re.search(r"tone: '(\w+)'", blk).group(1)
nb = blk.replace(f"desc: '{old_desc}'", "desc: '" + D['vi'].replace("'", "\\'") + "'")
nb = re.sub(r"tags: \[[^\]]*\]", "tags: ['Xoay 360°', 'Dựng 3D', 'Ảnh chụp thật']", nb)
nb = re.sub(r"spin: \{.*", f"spin: {{dir: '{d}', frames: 72, turntable: true, small: 'm/', tone: '{tone}'}},", nb, count=1)
s = s[:i] + nb + s[j:]
open(p, 'w', encoding='utf-8').write(s)
for L in ('en', 'ja'):
    q = os.path.join(ROOT, 'i18n', L + '.json')
    t = open(q, encoding='utf-8').read()
    k = json.dumps(old_desc, ensure_ascii=False)
    if k in t:
        a = t.index(k); b = t.index('\n', a)
        t = t[:a] + json.dumps(D['vi'], ensure_ascii=False) + ': ' + json.dumps(D[L], ensure_ascii=False) + (',' if t[b - 1] == ',' else '') + t[b:]
    else:
        print('không thấy chuỗi cũ trong', q)
    open(q, 'w', encoding='utf-8').write(t)
print('ok', sid, tone)
