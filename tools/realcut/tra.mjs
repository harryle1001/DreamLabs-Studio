/* Phim mẫu "video-tra" (Concept · Trà cao cấp), khung vuông 1:1, dựng bằng ffmpeg CPU (phiên cloud, không NVENC) theo cùng ngôn ngữ với cut.mjs:
   cùng grade, cùng chuyển động máy, chữ Playfair + Be Vietnam Pro, chuyển cảnh 0.424 s, thời lượng cảnh 4.236 / 2.618, thẻ kết 1.618.
   Có speed ramp ở cảnh rót trà (nhanh 1.618× rồi về 1×) và nhạc nền tự tổng hợp bằng code (pad + gảy dây ngũ cung, nhấn đúng mỗi điểm cắt).
   Chạy: RC_BASE=<thư mục làm việc> node tools/realcut/tra.mjs   (nguồn Pexels ở $RC_BASE/src/<mã>.mp4, xem media/CREDITS.md)
   Ra: $RC_BASE/out/video-tra-4k.mp4 (master 2160×2160) · media/sm-video-tra.mp4 (1080×1080 + AAC) · media/sm-video-tra.webp · img/sm-video-tra.webp · img/sm-video-tra-before.webp */
import { execFileSync, spawnSync } from 'child_process';
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const BASE = process.env.RC_BASE || 'D:/ai-cache/dreamlabs-video';
const NAME = 'video-tra', SRC = `${BASE}/src`, WORK = `${BASE}/work/${NAME}`, OUT = `${BASE}/out`, OV = `${WORK}/ov`;
const W = 1080, H = 1080, K = 2, FPS = 30, MAXMB = 6;
const T = 4.236, S = 2.618, X = 0.424, E = 1.618;

const FILM = { // cả phim dùng MỘT buổi quay trên Pexels (cùng tác giả, cùng phòng, cùng bộ ấm chén) để màu và ánh sáng liền mạch
  title: { eyebrow: 'Phim mẫu', name: 'Nghệ thuật pha trà', sub: 'Nước sôi rót chậm, búp trà nở.' },
  end: { name: 'Nghệ thuật pha trà', sub: 'Concept · Trà cao cấp' },
  shots: [
    { id: 8295360, ss: 2, d: T, mv: 'in', cy: 0.66 },
    { id: 8296123, ss: 0.8, d: S, mv: 'in', cy: 0.5, cap: ['01 — Chén men', 'Trà ngấm dần, hương dịu lại.'] },
    { id: 8298059, ss: 2.6, d: S, mv: 'out', cy: 0.55, ramp: { a: 0.686, k: 1.618 }, cap: ['02 — Rót trà', 'Màu hổ phách, trong và ấm.'] },
    { id: 8296117, ss: 0.3, d: S, mv: 'in', cy: 0.5, cap: ['03 — Mời', 'Một chén cho buổi chiều chậm.'] },
  ],
};

const run = args => execFileSync('ffmpeg', ['-hide_banner', '-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const probe = f => { const o = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).toString().trim().split('\n')[0].split(','); return { w: +o[0], h: +o[1] } };
const r3 = n => Math.round(n * 1000) / 1000;
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const F = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'fonts', f)).toString('base64');

/* ---------- lớp chữ (PNG trong suốt, thiết kế 1080, chụp ×2) ---------- */
const CSS = `
@font-face{font-family:PFV;font-weight:400 900;src:url(${F('playfair-display-vietnamese-wght-normal.woff2')})}
@font-face{font-family:PFL;font-weight:400 900;src:url(${F('playfair-display-latin-wght-normal.woff2')})}
@font-face{font-family:PFVI;font-style:italic;font-weight:400 900;src:url(${F('playfair-display-vietnamese-wght-italic.woff2')})}
@font-face{font-family:PFLI;font-style:italic;font-weight:400 900;src:url(${F('playfair-display-latin-wght-italic.woff2')})}
@font-face{font-family:BV5;font-weight:500;src:url(${F('be-vietnam-pro-vietnamese-500-normal.woff2')})}
@font-face{font-family:BVL5;font-weight:500;src:url(${F('be-vietnam-pro-latin-500-normal.woff2')})}
:root{--linen:#F4EFE6;--paper:#FBF8F3;--night:#15121C;--lav:#BCA8E6;--peach:#F2C0A8}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:transparent;overflow:hidden}
body{position:relative;color:var(--linen);-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
.disp{font-family:PFL,PFV,serif;font-weight:400;letter-spacing:-.01em;line-height:1.08}
.it{font-family:PFLI,PFVI,serif;font-style:italic;font-weight:400;line-height:1.08}
.sc{font-family:BVL5,BV5,sans-serif;font-weight:500;text-transform:uppercase;letter-spacing:.32em;font-size:13px;line-height:1.62}
.shade{position:absolute;inset:0}`;

const hdr = () => `<div class="shade" style="background:linear-gradient(180deg,rgba(21,18,28,.42),rgba(21,18,28,0) 178px)"></div>
  <div class="sc" style="position:absolute;left:42px;top:42px;opacity:.85">Concept · Trà cao cấp</div>`;

const cap = ([eb, line]) => `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.62),rgba(21,18,28,0) 412px)"></div>
  <div style="position:absolute;left:68px;bottom:110px;max-width:667px">
    <div class="sc" style="color:var(--peach);display:flex;align-items:center;gap:16px"><i style="display:block;width:42px;height:1px;background:var(--lav)"></i>${esc(eb)}</div>
    <div class="it" style="font-size:42px;margin-top:10px">${esc(line)}</div>
  </div>`;

const title = t => `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.72),rgba(21,18,28,0) 61.8%)"></div>
  <div style="position:absolute;left:68px;right:68px;bottom:110px">
    <div class="sc" style="color:var(--peach)">${esc(t.eyebrow)}</div>
    <div class="disp" style="font-size:68px;margin-top:16px;max-width:667px">${esc(t.name)}</div>
    <div class="it" style="font-size:26px;margin-top:16px;color:var(--paper);opacity:.9">${esc(t.sub)}</div>
    <i style="display:block;width:68px;height:1px;background:var(--lav);margin-top:26px"></i>
  </div>`;

const LOGO = `<svg viewBox="0 0 26 26" width="26" height="26"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BCA8E6"/><stop offset=".618" stop-color="#F2C0A8"/><stop offset="1" stop-color="#AACBE0"/></linearGradient></defs><circle cx="13" cy="13" r="12" fill="url(#g)"/><path d="M17.3593 7.0000A7.4164 7.4164 0 1 0 20.0534 15.2918A4.5836 4.5836 0 0 1 17.3593 7.0000z" fill="#15121C" opacity=".85"/></svg>`;
const end = e => `<div class="shade" style="background:radial-gradient(ellipse at 61.8% 38.2%,rgba(111,91,174,.42),rgba(21,18,28,0) 61.8%),radial-gradient(ellipse at 20% 90%,rgba(120,140,95,.22),rgba(21,18,28,0) 50%),#15121C"></div>
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:68px">
    <div class="disp" style="font-size:68px">${esc(e.name)}</div>
    <div class="sc" style="margin-top:16px;color:var(--peach)">${esc(e.sub)}</div>
    <i style="display:block;width:42px;height:1px;background:var(--lav);margin:42px 0 26px"></i>
    <div style="display:flex;align-items:center;gap:10px">${LOGO}<span class="disp" style="font-size:26px">Dream <span class="it" style="font-weight:300">Labs</span></span></div>
    <div class="sc" style="margin-top:10px;font-size:10px;opacity:.62">Phim mẫu · thương hiệu concept · dreamlabs.vn</div>
  </div>`;

async function overlays() {
  fs.mkdirSync(OV, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: K });
  const shot = async (file, html) => {
    await page.setContent(`<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>${CSS}</style></head><body>${html}</body></html>`);
    await page.evaluate(async () => { await document.fonts.ready; for (const n of ['400 20px PFL', '400 20px PFV', 'italic 400 20px PFLI', 'italic 400 20px PFVI', '500 13px BVL5', '500 13px BV5']) await document.fonts.load(n, 'Aăâệ'); if (!document.fonts.check('400 20px PFV')) throw new Error('font missing'); });
    await page.waitForTimeout(100);
    await page.screenshot({ path: `${OV}/${file}`, omitBackground: true });
  };
  await shot('hdr.png', hdr());
  await shot('title.png', title(FILM.title));
  await shot('end.png', end(FILM.end));
  for (const [i, s] of FILM.shots.entries()) if (s.cap) await shot(`cap${i}.png`, cap(s.cap));
  await browser.close();
}

/* ---------- hình (cùng grade với cut.mjs) ---------- */
const GRADE = [
  'eq=contrast=1.04:saturation=0.9',
  'colorbalance=rs=-0.03:gs=-0.05:bs=0.06:rm=0.03:gm=0.005:bm=-0.025:rh=0.035:gh=0.02:bh=-0.03',
  "curves=r='0/0.03 1/0.985':g='0/0.02 1/0.975':b='0/0.05 1/0.955'",
  'vignette=angle=PI/5',
].join(',');

function shotFilter(s, D, grade = true) {
  const OW = W * K, OH = H * K, src = probe(`${SRC}/${s.id}.mp4`), a = OW / OH;
  let cw = src.w, ch = src.h;
  if (src.w / src.h > a) cw = Math.round(src.h * a / 2) * 2; else ch = Math.round(src.w / a / 2) * 2;
  const cx = Math.round((src.w - cw) * (s.cx ?? 0.5)), cy = Math.round((src.h - ch) * (s.cy ?? 0.5));
  const p = `(t/${D})`, ease = `(${p}*${p}*(3-2*${p}))`, Z = 0.0618;
  const z = s.mv === 'out' ? `(1+${Z}-${Z}*${ease})` : `(1+${Z}*${ease})`;
  const ramp = s.ramp ? [`setpts='(if(lt(T,${r3(s.ramp.a * s.ramp.k)}),T/${s.ramp.k},T-${r3(s.ramp.a * s.ramp.k)}+${s.ramp.a}))/TB'`] : [];
  return [
    'setpts=PTS-STARTPTS', ...ramp, `fps=${FPS}`, `crop=${cw}:${ch}:${cx}:${cy}`,
    `scale=w='2*trunc(${OW}*${z}/2)':h='2*trunc(${OH}*${z}/2)':eval=frame:flags=lanczos`,
    `crop=${OW}:${OH}:'(iw-${OW})/2':'(ih-${OH})/2'`,
    ...(grade ? [GRADE] : []), 'format=yuv420p',
  ].join(',');
}

const ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', String(FPS)];

function renderShot(i) {
  const s = FILM.shots[i], D = s.d, out = `${WORK}/seg${i}.mp4`;
  const inputs = ['-ss', String(s.ss), '-t', String(D + 1.5), '-i', `${SRC}/${s.id}.mp4`];
  const lay = [{ file: 'hdr.png', fin: i === 0 ? [0.262, 0.686] : null, slide: 0 }];
  if (i === 0) lay.push({ file: 'title.png', fin: [0.424, 0.686], fout: [D - X - 0.686, 0.424], slide: 26 * K });
  if (s.cap) lay.push({ file: `cap${i}.png`, fin: [0.262, 0.424], fout: [D - X - 0.424, 0.424], slide: 16 * K });
  let fc = `[0:v]${shotFilter(s, D)}[v0]`, last = 'v0';
  lay.forEach((L, k) => {
    inputs.push('-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${OV}/${L.file}`);
    const n = k + 1, fx = ['format=rgba'];
    if (L.fin) fx.push(`fade=t=in:st=${r3(L.fin[0])}:d=${L.fin[1]}:alpha=1`);
    if (L.fout) fx.push(`fade=t=out:st=${r3(L.fout[0])}:d=${L.fout[1]}:alpha=1`);
    const y = L.slide && L.fin ? `'if(lt(t,${L.fin[0]}),${L.slide},${L.slide}*pow(max(0,1-(t-${L.fin[0]})/${L.fin[1] * 1.618}),2))'` : '0';
    fc += `;[${n}:v]${fx.join(',')}[o${n}];[${last}][o${n}]overlay=x=0:y=${y}:eval=frame:shortest=1[v${n}]`;
    last = `v${n}`;
  });
  fc += `;[${last}]format=yuv420p,trim=duration=${D}[out]`;
  run([...inputs, '-filter_complex', fc, '-map', '[out]', '-an', ...ENC, out]);
  return out;
}

function renderEnd() {
  const OW = W * K, OH = H * K, D = E, out = `${WORK}/seg-end.mp4`, z = `(1+0.0236*(t/${D}))`;
  run(['-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${OV}/end.png`, '-filter_complex',
    `[0:v]format=rgb24,scale=w='2*trunc(${OW}*${z}/2)':h='2*trunc(${OH}*${z}/2)':eval=frame:flags=lanczos,crop=${OW}:${OH},noise=alls=3:allf=t,format=yuv420p[out]`,
    '-map', '[out]', ...ENC, out]);
  return out;
}

/* ---------- nhạc: tổng hợp bằng code (không cần thư viện) ---------- */
function music(cuts, total, file) {
  const SR = 48000, N = Math.ceil((total + 0.5) * SR), L = new Float32Array(N), R = new Float32Array(N);
  const hz = m => 440 * 2 ** ((m - 69) / 12);
  const add = (buf, i, v) => { if (i >= 0 && i < N) buf[i] += v; };
  // pad: hợp âm D – Bm – G – A (giọng Rê, nhẹ, ấm), mỗi hợp âm theo một đoạn cắt
  const chords = [[50, 57, 62, 66], [47, 54, 62, 66], [43, 55, 59, 62], [45, 57, 61, 64], [50, 57, 62, 69]];
  const bounds = [0, ...cuts, total + 0.5];
  for (let c = 0; c < bounds.length - 1; c++) {
    const t0 = bounds[c], t1 = bounds[c + 1], ch = chords[Math.min(c, chords.length - 1)];
    for (let i = Math.floor(t0 * SR); i < Math.min(N, Math.ceil((t1 + 0.6) * SR)); i++) {
      const t = i / SR, u = t - t0, env = Math.min(1, u / 0.6) * (t > t1 ? Math.max(0, 1 - (t - t1) / 0.6) : 1);
      let v = 0;
      ch.forEach((m, k) => { const f = hz(m); v += (Math.sin(2 * Math.PI * f * t) + 0.18 * Math.sin(4 * Math.PI * f * t + 0.3) + 0.06 * Math.sin(6 * Math.PI * f * t)) * (k ? 0.7 : 1) * (1 + 0.08 * Math.sin(2 * Math.PI * (0.31 + 0.07 * k) * t)); });
      v *= 0.045 * env;
      L[i] += v * 0.92; R[i] += v;
    }
  }
  // gảy dây (Karplus–Strong), thang ngũ cung Rê; nhấn mạnh + bass trầm ở mỗi điểm cắt, giữa các cắt gảy theo phách
  const pluck = (t, m, amp, pan) => {
    const f = hz(m), P = Math.round(SR / f), dur = 2.6, n = Math.floor(dur * SR), buf = new Float32Array(P);
    let seed = m * 9301 + Math.round(t * 1000); const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
    for (let k = 0; k < P; k++) buf[k] = rnd();
    const i0 = Math.floor(t * SR);
    for (let k = 0, j = 0; k < n; k++, j = (j + 1) % P) {
      const v = buf[j]; buf[j] = 0.996 * 0.5 * (buf[j] + buf[(j + 1) % P]);
      add(L, i0 + k, v * amp * (1 - pan)); add(R, i0 + k, v * amp * (1 + pan));
    }
  };
  const bass = (t, m, amp) => { const f = hz(m), i0 = Math.floor(t * SR); for (let k = 0; k < 2.4 * SR; k++) { const u = k / SR, v = Math.sin(2 * Math.PI * f * u) * Math.exp(-u * 1.6) * Math.min(1, u / 0.01) * amp; add(L, i0 + k, v); add(R, i0 + k, v); } };
  const PENT = [62, 64, 66, 69, 71, 74, 76, 78, 81];
  const beat = (cuts[1] - cuts[0]) / 4;
  const roots = [38, 35, 31, 33, 38];
  cuts.forEach((c, ci) => { pluck(c, PENT[[5, 4, 3, 4, 5][ci] ?? 5] + 12 * (ci === cuts.length - 1 ? 0 : 0), 0.32, 0); bass(c, roots[Math.min(ci + 1, 4)], 0.22); });
  bass(0.05, roots[0], 0.18);
  const motif = [3, 5, 4, 2, 3, 1, 2, 0];
  let k = 0;
  for (let t = cuts[0] - 6 * beat; t < total - 0.8; t += beat) {
    if (t < 0.2 || cuts.some(c => Math.abs(c - t) < beat * 0.3)) { k++; continue; }
    pluck(t, PENT[motif[k++ % motif.length]], 0.16, (k % 2 ? -0.3 : 0.3));
  }
  // vang: comb + allpass đơn giản
  const rev = (src, dl) => { const out = new Float32Array(N); for (const [d, g] of dl) { const D = Math.round(d * SR); const b = new Float32Array(N); for (let i = 0; i < N; i++) { b[i] = src[i] + (i >= D ? b[i - D] * g : 0); out[i] += b[i] * 0.18; } } return out; };
  const rl = rev(L, [[0.0297, 0.8], [0.0371, 0.78], [0.0411, 0.76], [0.0437, 0.74]]), rr = rev(R, [[0.0313, 0.8], [0.0367, 0.78], [0.0419, 0.76], [0.0447, 0.74]]);
  const pcm = Buffer.alloc(N * 4);
  for (let i = 0; i < N; i++) {
    const l = Math.tanh((L[i] + rl[i] * 0.5) * 1.2), r = Math.tanh((R[i] + rr[i] * 0.5) * 1.2);
    pcm.writeInt16LE(Math.round(l * 30000), i * 4); pcm.writeInt16LE(Math.round(r * 30000), i * 4 + 2);
  }
  const hdrb = Buffer.alloc(44);
  hdrb.write('RIFF', 0); hdrb.writeUInt32LE(36 + pcm.length, 4); hdrb.write('WAVEfmt ', 8); hdrb.writeUInt32LE(16, 16); hdrb.writeUInt16LE(1, 20); hdrb.writeUInt16LE(2, 22);
  hdrb.writeUInt32LE(SR, 24); hdrb.writeUInt32LE(SR * 4, 28); hdrb.writeUInt16LE(4, 32); hdrb.writeUInt16LE(16, 34); hdrb.write('data', 36); hdrb.writeUInt32LE(pcm.length, 40);
  fs.writeFileSync(file, Buffer.concat([hdrb, pcm]));
}

function master_audio(raw, total, out) {
  const pre = `atrim=0:${total},afade=t=in:st=0:d=0.262,afade=t=out:st=${r3(total - 1.11)}:d=1.11`;
  const j = spawnSync('ffmpeg', ['-hide_banner', '-i', raw, '-af', `${pre},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json`, '-f', 'null', '-']).stderr.toString();
  const m = JSON.parse(j.slice(j.lastIndexOf('{'), j.lastIndexOf('}') + 1));
  run(['-i', raw, '-af', `${pre},loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,aresample=48000`, '-c:a', 'pcm_s16le', out]);
}

/* ---------- dựng ---------- */
fs.mkdirSync(WORK, { recursive: true }); fs.mkdirSync(OUT, { recursive: true });
if (!process.env.RC_SKIP_OV) await overlays();
const segs = FILM.shots.map((_, i) => renderShot(i)), durs = FILM.shots.map(s => s.d);
segs.push(renderEnd()); durs.push(E);
let fc = '', last = '0:v', off = 0; const cuts = [];
for (let i = 1; i < segs.length; i++) {
  off += durs[i - 1] - X; cuts.push(r3(off + X / 2));
  const o = i === segs.length - 1 ? 'vout' : `x${i}`;
  fc += `${fc ? ';' : ''}[${last}][${i}:v]xfade=transition=fade:duration=${X}:offset=${r3(off)}[${o}]`;
  last = o;
}
const total = r3(durs.reduce((a, b) => a + b, 0) - X * (segs.length - 1));
music(cuts, total, `${WORK}/music-raw.wav`);
master_audio(`${WORK}/music-raw.wav`, total, `${WORK}/music.wav`);
const master = `${OUT}/${NAME}-4k.mp4`;
run([...segs.flatMap(s => ['-i', s]), '-i', `${WORK}/music.wav`, '-filter_complex', fc, '-map', '[vout]', '-map', `${segs.length}:a`,
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', String(total), '-movflags', '+faststart', master]);
const web = `${ROOT}/media/sm-${NAME}.mp4`;
for (const crf of [23, 25, 27, 29]) {
  run(['-i', master, '-vf', `scale=${W}:${H}:flags=lanczos,format=yuv420p`, '-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf), '-profile:v', 'high', '-level', '4.1',
    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', web]);
  if (fs.statSync(web).size / 1048576 < MAXMB) break;
}
const tp = r3(durs[0] * 0.62);
run(['-ss', String(tp), '-i', master, '-frames:v', '1', '-vf', `scale=${W}:${H}:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/media/sm-${NAME}.webp`]);
run(['-ss', String(tp), '-i', master, '-frames:v', '1', '-vf', `crop=iw:iw*791/1280:0:(ih-iw*791/1280)*0.382,scale=1280:791:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}.webp`]);
{ const s = FILM.shots[0]; run(['-ss', String(s.ss), '-t', String(s.d), '-i', `${SRC}/${s.id}.mp4`, '-vf', `${shotFilter(s, s.d, false)},scale=${W}:${H}:flags=lanczos`, '-ss', String(tp), '-frames:v', '1', '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}-before.webp`]); }
const mb = n => (fs.statSync(n).size / 1048576).toFixed(2);
console.log(`${NAME}: ${total}s · cuts ${cuts.join(', ')} · master ${mb(master)} MB · web ${mb(web)} MB`);
