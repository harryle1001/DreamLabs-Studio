/* Phim mẫu Edit Video "Concept · Nhà hàng fine dining" (Reels 9:16) — cùng phong cách realcut (films/overlays/cut),
   thêm speed ramp từng cảnh và nhạc nền tự tổng hợp nhấn đúng các điểm cắt (fine-dining-music.py).
   Không đặt tên hãng: chỉ ghi "Concept" + ngành.
     node tools/realcut/fine-dining.mjs            (RC_BASE: thư mục chứa src/<mã Pexels>.mp4; RC_CPU=1: mã hóa x264/x265 thay NVENC)
   Ra: <RC_BASE>/out/video-fine-dining-4k.mp4 (master 2160×3840 HEVC + nhạc) → media/sm-video-fine-dining.mp4 (1080×1920 H.264 + AAC)
   + media/sm-video-fine-dining.webp + img/sm-video-fine-dining.webp + img/sm-video-fine-dining-before.webp. Nguồn: media/CREDITS.md. */
import { execFileSync, spawnSync } from 'child_process';
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { T, S, X } from './films.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../..');
const BASE = process.env.RC_BASE || 'D:/ai-cache/dreamlabs-video';
const NAME = 'video-fine-dining', SRC = `${BASE}/src`, WORK = `${BASE}/work/${NAME}`, OUT = `${BASE}/out`;
const CPU = !!process.env.RC_CPU, FPS = 30, K = 2, W = 1080, H = 1920, MAXMB = 6;
const B = 1.618; // nhát ngắn

/* sp: speed ramp — chạy nhanh f (×) trong a giây nguồn đầu, rồi chậm s (×) */
const F = {
  title: { eyebrow: 'Thực đơn mùa thu', name: 'Bữa tối chậm', sub: 'Mỗi món, một khoảnh khắc.' },
  end: { name: 'Bữa tối chậm', sub: 'Đặt bàn mỗi tối từ 18:00' },
  shots: [
    { id: 39498949, ss: 0.5, d: T, mv: 'in', cx: 0.56, sp: { a: 0, f: 1, s: 0.809 } },
    { id: 39498949, ss: 8.2, d: B, mv: 'in', cx: 0.58, cap: ['01 — Bày món', 'Từng chi tiết, đặt bằng nhíp.'] },
    { id: 34129124, ss: 1.0, d: S, mv: 'out', cy: 0.4, sp: { a: 0.6, f: 1.618, s: 0.618 }, cap: ['02 — Lửa', 'Áp chảo lửa lớn, giữ trọn vị.'] },
    { id: 34174981, ss: 3.6, d: S, mv: 'in', sp: { a: 0, f: 1, s: 0.618 }, cap: ['03 — Rượu', 'Vang đỏ rót chậm cho món chính.'] },
    { id: 6839675, ss: 2.0, d: S, mv: 'in', cy: 0.5, cap: ['04 — Bàn tiệc', 'Ánh nến cho một tối trọn vẹn.'] },
  ],
};

const run = a => execFileSync('ffmpeg', ['-hide_banner', '-v', 'error', '-y', ...a], { stdio: ['ignore', 'inherit', 'inherit'] });
const probe = f => { const o = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).toString().trim().split(',');
  return { w: +o[0], h: +o[1] } };
const r3 = n => Math.round(n * 1000) / 1000;
const SEG = CPU ? ['-c:v', 'libx264', '-preset', 'medium', '-crf', '14'] : ['-c:v', 'h264_nvenc', '-preset', 'p6', '-rc', 'vbr', '-cq', '14', '-b:v', '0'];

/* màu sang: đen sâu, highlight ấm như ánh nến, bóng hơi tím; vignette mềm */
const GRADE = [
  'eq=contrast=1.06:saturation=0.88:gamma=0.97',
  'colorbalance=rs=-0.02:gs=-0.04:bs=0.05:rm=0.035:gm=0.005:bm=-0.03:rh=0.04:gh=0.02:bh=-0.035',
  "curves=r='0/0.02 0.5/0.51 1/0.985':g='0/0.015 0.5/0.49 1/0.97':b='0/0.04 0.5/0.47 1/0.94'",
  'vignette=angle=PI/4.5',
].join(',');

const need = s => s.sp ? s.sp.a + (s.d - s.sp.a / s.sp.f) * s.sp.s + 0.3 : s.d + 0.5;
function shotFilter(s, D, grade = true) {
  const Wk = W * K, Hk = H * K, src = probe(`${SRC}/${s.id}.mp4`), a = Wk / Hk;
  let cw = src.w, ch = src.h;
  if (src.w / src.h > a) cw = Math.round(src.h * a / 2) * 2; else ch = Math.round(src.w / a / 2) * 2;
  const cx = Math.round((src.w - cw) * (s.cx ?? 0.5)), cy = Math.round((src.h - ch) * (s.cy ?? 0.5));
  const p = `(t/${D})`, ease = `(${p}*${p}*(3-2*${p}))`, Z = 0.0618;
  const z = s.mv === 'out' ? `(1+${Z}-${Z}*${ease})` : `(1+${Z}*${ease})`;
  const sp = s.sp ? `setpts='(if(lt(T,${s.sp.a}),T/${s.sp.f},${s.sp.a}/${s.sp.f}+(T-${s.sp.a})/${s.sp.s}))/TB'` : 'setpts=PTS-STARTPTS';
  return ['setpts=PTS-STARTPTS', sp, `fps=${FPS}`, `crop=${cw}:${ch}:${cx}:${cy}`,
    `scale=w='2*trunc(${Wk}*${z}/2)':h='2*trunc(${Hk}*${z}/2)':eval=frame:flags=lanczos`,
    `crop=${Wk}:${Hk}:'(iw-${Wk})/2':'(ih-${Hk})/2'`, ...(grade ? [GRADE] : []), 'format=yuv420p'].join(',');
}

/* ---------- lớp chữ (PNG trong suốt, thiết kế 1080×1920, chụp ×2) ---------- */
async function overlays() {
  let req; try { req = createRequire(import.meta.url); req.resolve('playwright'); } catch { req = createRequire('D:/CLAUDE CODE/package.json'); }
  const { chromium } = req('playwright');
  const Fo = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'fonts', f)).toString('base64');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const CSS = `@font-face{font-family:PFV;font-weight:400 900;src:url(${Fo('playfair-display-vietnamese-wght-normal.woff2')})}
@font-face{font-family:PFL;font-weight:400 900;src:url(${Fo('playfair-display-latin-wght-normal.woff2')})}
@font-face{font-family:PFVI;font-style:italic;font-weight:400 900;src:url(${Fo('playfair-display-vietnamese-wght-italic.woff2')})}
@font-face{font-family:PFLI;font-style:italic;font-weight:400 900;src:url(${Fo('playfair-display-latin-wght-italic.woff2')})}
@font-face{font-family:BV5;font-weight:500;src:url(${Fo('be-vietnam-pro-vietnamese-500-normal.woff2')})}
@font-face{font-family:BVL5;font-weight:500;src:url(${Fo('be-vietnam-pro-latin-500-normal.woff2')})}
:root{--linen:#F4EFE6;--paper:#FBF8F3;--lav:#BCA8E6;--peach:#F2C0A8}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:${W}px;height:${H}px;background:transparent;overflow:hidden}
body{position:relative;color:var(--linen);-webkit-font-smoothing:antialiased}
.disp{font-family:PFL,PFV,serif;font-weight:400;letter-spacing:-.01em;line-height:1.08}
.it{font-family:PFLI,PFVI,serif;font-style:italic;font-weight:400;line-height:1.16}
.sc{font-family:BVL5,BV5,sans-serif;font-weight:500;text-transform:uppercase;letter-spacing:.32em;font-size:13px;line-height:1.62}
.shade{position:absolute;inset:0}`;
  const LOGO = `<svg viewBox="0 0 26 26" width="26" height="26"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BCA8E6"/><stop offset=".618" stop-color="#F2C0A8"/><stop offset="1" stop-color="#AACBE0"/></linearGradient></defs><circle cx="13" cy="13" r="12" fill="url(#g)"/><path d="M17.3593 7.0000A7.4164 7.4164 0 1 0 20.0534 15.2918A4.5836 4.5836 0 0 1 17.3593 7.0000z" fill="#15121C" opacity=".85"/></svg>`;
  const hdr = `<div class="shade" style="background:linear-gradient(180deg,rgba(21,18,28,.42),rgba(21,18,28,0) 178px)"></div>
  <div class="sc" style="position:absolute;left:42px;top:42px;opacity:.85">Concept · Nhà hàng fine dining</div>`;
  const t = F.title, e = F.end;
  const title = `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.72),rgba(21,18,28,0) 61.8%)"></div>
  <div style="position:absolute;left:42px;right:42px;bottom:178px">
    <div class="sc" style="color:var(--peach)">${esc(t.eyebrow)}</div>
    <div class="disp" style="font-size:110px;margin-top:16px">${esc(t.name)}</div>
    <div class="it" style="font-size:42px;margin-top:16px;color:var(--paper);opacity:.9">${esc(t.sub)}</div>
    <i style="display:block;width:68px;height:1px;background:var(--lav);margin-top:26px"></i></div>`;
  const cap = ([eb, line]) => `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.62),rgba(21,18,28,0) 466px)"></div>
  <div style="position:absolute;left:42px;bottom:178px;max-width:996px">
    <div class="sc" style="color:var(--peach);display:flex;align-items:center;gap:16px"><i style="display:block;width:42px;height:1px;background:var(--lav)"></i>${esc(eb)}</div>
    <div class="it" style="font-size:42px;margin-top:10px">${esc(line)}</div></div>`;
  const end = `<div class="shade" style="background:radial-gradient(ellipse at 61.8% 38.2%,rgba(111,91,174,.42),rgba(21,18,28,0) 61.8%),radial-gradient(ellipse at 20% 90%,rgba(168,112,95,.22),rgba(21,18,28,0) 50%),#15121C"></div>
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:110px">
    <div class="sc" style="color:var(--lav);opacity:.85">Concept · Nhà hàng fine dining</div>
    <div class="disp" style="font-size:110px;margin-top:26px">${esc(e.name)}</div>
    <div class="sc" style="margin-top:16px;color:var(--peach)">${esc(e.sub)}</div>
    <i style="display:block;width:42px;height:1px;background:var(--lav);margin:42px 0 26px"></i>
    <div style="display:flex;align-items:center;gap:10px">${LOGO}<span class="disp" style="font-size:26px">Dream <span class="it" style="font-weight:300">Labs</span></span></div>
    <div class="sc" style="margin-top:10px;font-size:10px;opacity:.62">Phim mẫu · thương hiệu concept · dreamlabs.vn</div></div>`;
  const dir = `${WORK}/ov`; fs.mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: K });
  const shot = async (file, html) => {
    await page.setContent(`<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>${CSS}</style></head><body>${html}</body></html>`);
    await page.evaluate(async () => { await document.fonts.ready; for (const n of ['400 20px PFL', '400 20px PFV', 'italic 400 20px PFLI', 'italic 400 20px PFVI', '500 13px BVL5', '500 13px BV5']) await document.fonts.load(n, 'Aăâ'); });
    await page.waitForTimeout(100);
    await page.screenshot({ path: `${dir}/${file}`, omitBackground: true });
  };
  await shot('hdr.png', hdr); await shot('title.png', title); await shot('end.png', end);
  for (const [i, s] of F.shots.entries()) if (s.cap) await shot(`cap${i}.png`, cap(s.cap));
  await browser.close();
}

/* ---------- cảnh + ghép ---------- */
function renderShot(i) {
  const s = F.shots[i], D = s.d, ov = `${WORK}/ov`, out = `${WORK}/seg${i}.mp4`;
  if (process.env.RC_REUSE && fs.existsSync(out)) return out; // RC_REUSE=1: dùng lại cảnh đã dựng
  const inputs = ['-ss', String(s.ss), '-t', String(r3(need(s))), '-i', `${SRC}/${s.id}.mp4`], lay = [];
  lay.push({ file: 'hdr.png', fin: i === 0 ? [0.262, 0.686] : null });
  if (i === 0) lay.push({ file: 'title.png', fin: [0.424, 0.686], fout: [D - X - 0.686, 0.424], slide: 26 * K });
  if (s.cap) lay.push({ file: `cap${i}.png`, fin: [0.262, 0.424], fout: [D - X - 0.424, 0.424], slide: 16 * K });
  let fc = `[0:v]${shotFilter(s, D)}[v0]`, last = 'v0';
  lay.forEach((L, k) => {
    inputs.push('-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${ov}/${L.file}`);
    const n = k + 1, fx = ['format=rgba'];
    if (L.fin) fx.push(`fade=t=in:st=${r3(L.fin[0])}:d=${L.fin[1]}:alpha=1`);
    if (L.fout) fx.push(`fade=t=out:st=${r3(L.fout[0])}:d=${L.fout[1]}:alpha=1`);
    const y = L.slide ? `'if(lt(t,${L.fin[0]}),${L.slide},${L.slide}*pow(max(0,1-(t-${L.fin[0]})/${L.fin[1] * 1.618}),2))'` : '0';
    fc += `;[${n}:v]${fx.join(',')}[o${n}];[${last}][o${n}]overlay=x=0:y=${y}:eval=frame:shortest=1[v${n}]`;
    last = `v${n}`;
  });
  fc += `;[${last}]format=yuv420p,trim=duration=${D}[out]`;
  run([...inputs, '-filter_complex', fc, '-map', '[out]', '-an', ...SEG, '-r', String(FPS), out]);
  return out;
}
function renderEnd() {
  const D = S, out = `${WORK}/seg-end.mp4`, z = `(1+0.0236*(t/${D}))`;
  run(['-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${WORK}/ov/end.png`, '-filter_complex',
    `[0:v]format=rgb24,scale=w='2*trunc(${W * K}*${z}/2)':h='2*trunc(${H * K}*${z}/2)':eval=frame:flags=lanczos,crop=${W * K}:${H * K},noise=alls=3:allf=t,format=yuv420p[out]`,
    '-map', '[out]', ...SEG, '-r', String(FPS), out]);
  return out;
}

if (!process.env.RC_REUSE) await overlays();
fs.mkdirSync(OUT, { recursive: true });
const segs = F.shots.map((_, i) => renderShot(i)), durs = F.shots.map(s => s.d);
segs.push(renderEnd()); durs.push(S);
let fc = '', last = '0:v', off = 0; const cuts = [];
for (let i = 1; i < segs.length; i++) {
  off += durs[i - 1] - X; cuts.push(r3(off + X / 2));
  const o = i === segs.length - 1 ? 'vout' : `x${i}`;
  fc += `${fc ? ';' : ''}[${last}][${i}:v]xfade=transition=fade:duration=${X}:offset=${r3(off)}[${o}]`; last = o;
}
const total = r3(durs.reduce((a, b) => a + b, 0) - X * (segs.length - 1));
// nhạc: tổng hợp theo điểm cắt, fade 0.262 vào / 1.11 ra, chuẩn hóa -16 LUFS (hai lượt loudnorm)
const wav = `${WORK}/music.wav`, wavn = `${WORK}/music-norm.wav`;
execFileSync('python3', [path.join(HERE, 'fine-dining-music.py'), wav, String(total), cuts.join(',')], { stdio: 'inherit' });
const af = `afade=t=in:d=0.262,afade=t=out:st=${r3(total - 1.11)}:d=1.11`;
const m = JSON.parse(spawnSync('ffmpeg', ['-hide_banner', '-i', wav, '-af', `${af},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json`, '-f', 'null', '-']).stderr.toString().match(/\{[^{}]*\}\s*$/)[0]);
run(['-i', wav, '-af', `${af},loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,aresample=48000`, wavn]);
const master = `${OUT}/${NAME}-4k.mp4`;
run([...segs.flatMap(s => ['-i', s]), '-i', wavn, '-filter_complex', fc, '-map', '[vout]', '-map', `${segs.length}:a`,
  ...(CPU ? ['-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-x265-params', 'log-level=error'] : ['-c:v', 'hevc_nvenc', '-preset', 'p7', '-rc', 'vbr', '-cq', '17', '-b:v', '0']),
  '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', master]);
const web = `${ROOT}/media/sm-${NAME}.mp4`;
for (const crf of [22, 24, 26, 28]) {
  run(['-i', master, '-vf', `scale=${W}:${H}:flags=lanczos,format=yuv420p`, '-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf),
    '-profile:v', 'high', '-level', '4.1', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', web]);
  if (fs.statSync(web).size / 1048576 < MAXMB) break;
}
const tp = r3(durs[0] * 0.62);
run(['-ss', String(tp), '-i', master, '-frames:v', '1', '-vf', `scale=${W}:${H}:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/media/sm-${NAME}.webp`]);
run(['-ss', '4.7', '-i', master, '-frames:v', '1', '-vf', `crop=iw:iw*791/1280:0:(ih-iw*791/1280)*0.36,scale=1280:791:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}.webp`]);
const s0 = F.shots[0]; // trước / sau: cùng khung, màu phẳng chưa grade, chưa chữ
run(['-ss', String(s0.ss), '-t', String(r3(need(s0))), '-i', `${SRC}/${s0.id}.mp4`, '-vf', `${shotFilter(s0, s0.d, false)},scale=${W}:${H}:flags=lanczos`, '-ss', String(tp), '-frames:v', '1', '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}-before.webp`]);
const mb = n => (fs.statSync(n).size / 1048576).toFixed(2);
console.log(`${NAME}: ${total}s · cắt ở ${cuts.join(', ')} s · master ${mb(master)} MB · web ${mb(web)} MB`);
