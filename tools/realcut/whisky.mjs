/* Phim mẫu "video-whisky" (Reels 9:16, concept Rượu mạnh / whisky) — bản dựng realcut chạy được trên máy không GPU (libx264/libx265).
   Cùng ngôn ngữ dựng với films.mjs / overlays.mjs / cut.mjs, thêm: speed ramp (nhanh → slow-motion) và lớp khói thật (Pexels) hòa trộn screen,
   nhạc nền tổng hợp bằng code (tools/realcut/whisky-music.mjs), cắt cảnh rơi đúng nhịp phách mạnh của nhạc.
   Chạy:  RC_BASE=<thư mục làm việc> node tools/realcut/whisky.mjs
   Cần sẵn <RC_BASE>/src/<mã Pexels>.mp4 (link ở media/CREDITS.md). Ra: <RC_BASE>/out/video-whisky-4k.mp4 (master 4K HEVC + AAC)
   → media/sm-video-whisky.mp4 (1080×1920 H.264 + AAC, faststart) · media/sm-video-whisky.webp · img/sm-video-whisky.webp · img/sm-video-whisky-before.webp */
import { execFileSync } from 'child_process';
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { T, S, X } from './films.mjs';
import { music } from './whisky-music.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const require = createRequire(path.join(ROOT, 'package.json'));
const BASE = process.env.RC_BASE || 'D:/ai-cache/dreamlabs-video';
const NAME = 'video-whisky', SRC = `${BASE}/src`, WORK = `${BASE}/work/${NAME}`, OUT = `${BASE}/out`;
const FPS = 30, K = 2, MAXMB = 6;

export const FILM = {
  W: 1080, H: 1920, brand: 'Concept', line: 'Rượu mạnh / whisky', tag: 'Hổ Phách',
  title: { eyebrow: 'Concept · Rượu mạnh / whisky', name: 'Hổ Phách', sub: 'Rót chậm, uống chậm.' },
  end: { name: 'Hổ Phách', sub: 'Concept · Rượu mạnh / whisky' }, cover: { t: 9.3, y: 0.42 },
  smoke: { id: 7122120, ss: 1.2 },
  shots: [
    // ramp: [giây nguồn chạy nhanh, hệ số nhanh, hệ số chậm] → dòng rượu vào slow-motion
    { id: 6769786, ss: 20, d: T, mv: 'in', cx: 0.43, ramp: [1.618, 1.618, 0.618], smoke: 0.26 },
    { id: 5537824, ss: 1, d: S, mv: 'out', cap: ['01 — Thùng sồi', 'Mười hai năm nằm yên trong bóng tối.'] },
    { id: 9210108, ss: 22, d: S, mv: 'in', cx: 0.15, ramp: [0.618, 1.618, 0.618], cap: ['02 — Rót', 'Chậm thôi, để hương kịp mở.'] },
    { id: 6270171, ss: 4, d: S, mv: 'in', cap: ['03 — Hổ phách', 'Vani, gỗ sồi và một chút khói.'], smoke: 0.2 },
  ],
};

const run = args => execFileSync('ffmpeg', ['-hide_banner', '-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const probe = f => { const o = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).toString().trim().split('\n')[0].split(','); return { w: +o[0], h: +o[1] } };
const r3 = n => Math.round(n * 1000) / 1000;

/* grade hổ phách: bóng hơi lạnh, trung tính ấm, highlight mật ong; tương phản mềm, vignette */
const GRADE = [
  'eq=contrast=1.06:saturation=0.94:gamma=0.98',
  'colorbalance=rs=-0.02:gs=-0.01:bs=0.035:rm=0.04:gm=0.01:bm=-0.04:rh=0.05:gh=0.02:bh=-0.05',
  "curves=r='0/0.025 1/0.99':g='0/0.02 1/0.965':b='0/0.035 1/0.9'",
  'vignette=angle=PI/4.5',
].join(',');

function shotFilter(s, D, grade = true) {
  const f = FILM, W = f.W * K, H = f.H * K, src = probe(`${SRC}/${s.id}.mp4`), a = W / H;
  let cw = src.w, ch = src.h;
  if (src.w / src.h > a) cw = Math.round(src.h * a / 2) * 2; else ch = Math.round(src.w / a / 2) * 2;
  const cx = Math.round((src.w - cw) * (s.cx ?? 0.5)), cy = Math.round((src.h - ch) * (s.cy ?? 0.5));
  const p = `(t/${D})`, ease = `(${p}*${p}*(3-2*${p}))`, Z = 0.0618;
  const z = s.mv === 'out' ? `(1+${Z}-${Z}*${ease})` : `(1+${Z}*${ease})`;
  const ramp = s.ramp ? (([A, fa, sl]) => [`setpts='(if(lt(T,${A}),T/${fa},${A}/${fa}+(T-${A})/${sl}))/TB'`, `framerate=fps=${FPS}`])(s.ramp) : ['setpts=PTS-STARTPTS', `fps=${FPS}`];
  return [
    'setpts=PTS-STARTPTS', ...ramp, `crop=${cw}:${ch}:${cx}:${cy}`,
    `scale=w='2*trunc(${W}*${z}/2)':h='2*trunc(${H}*${z}/2)':eval=frame:flags=lanczos`,
    `crop=${W}:${H}:'(iw-${W})/2':'(ih-${H})/2'`,
    ...(grade ? [GRADE] : []), 'format=yuv420p',
  ].join(',');
}

/* khói thật (Pexels, nền đen) → nhuộm hổ phách, hòa trộn screen trong RGB */
const smokeIn = (D, ss) => ['-ss', String(ss), '-t', String(D + 0.5), '-i', `${SRC}/${FILM.smoke.id}.mp4`];
const smokeChain = (n, D, op) => `[${n}:v]setpts=PTS-STARTPTS,fps=${FPS},crop=ih*9/16:ih,scale=${FILM.W * K}:${FILM.H * K}:flags=bicubic,format=gbrp,colorchannelmixer=rr=1:gg=0.78:bb=0.52,trim=duration=${D}[sm]`;
const screen = (base, op, out) => `[${base}]format=gbrp[bb];[bb][sm]blend=all_mode=screen:all_opacity=${op}:shortest=1,format=yuv420p[${out}]`;

const ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', String(FPS)];

function renderShot(i) {
  const s = FILM.shots[i], D = s.d, ov = `${WORK}/ov`, out = `${WORK}/seg${i}.mp4`;
  const inputs = ['-ss', String(s.ss), '-t', String(D * 1.618 + 1), '-i', `${SRC}/${s.id}.mp4`];
  let fc = `[0:v]${shotFilter(s, D)}[v0]`, last = 'v0', n = 1;
  if (s.smoke) { inputs.push(...smokeIn(D, FILM.smoke.ss + i * 2.618)); fc += `;${smokeChain(n, D)};${screen(last, s.smoke, 'vs')}`; last = 'vs'; n++; }
  const lay = [{ file: 'hdr.png', fin: i === 0 ? [0.262, 0.686] : null }];
  if (i === 0) lay.push({ file: 'title.png', fin: [0.424, 0.686], fout: [D - X - 0.686, 0.424], slide: 26 * K });
  if (s.cap) lay.push({ file: `cap${i}.png`, fin: [0.262, 0.424], fout: [D - X - 0.424, 0.424], slide: 16 * K });
  for (const L of lay) {
    inputs.push('-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${ov}/${L.file}`);
    const fx = ['format=rgba'];
    if (L.fin) fx.push(`fade=t=in:st=${r3(L.fin[0])}:d=${L.fin[1]}:alpha=1`);
    if (L.fout) fx.push(`fade=t=out:st=${r3(L.fout[0])}:d=${L.fout[1]}:alpha=1`);
    const y = L.slide && L.fin ? `'if(lt(t,${L.fin[0]}),${L.slide},${L.slide}*pow(max(0,1-(t-${L.fin[0]})/${L.fin[1] * 1.618}),2))'` : '0';
    fc += `;[${n}:v]${fx.join(',')}[o${n}];[${last}][o${n}]overlay=x=0:y=${y}:eval=frame:shortest=1[v${n}]`;
    last = `v${n}`; n++;
  }
  fc += `;[${last}]format=yuv420p,trim=duration=${D}[out]`;
  run([...inputs, '-filter_complex', fc, '-map', '[out]', '-an', ...ENC, out]);
  return out;
}

function renderEnd() {
  const W = FILM.W * K, H = FILM.H * K, D = S, out = `${WORK}/seg-end.mp4`, z = `(1+0.0236*(t/${D}))`;
  const fc = `[0:v]format=rgb24,scale=w='2*trunc(${W}*${z}/2)':h='2*trunc(${H}*${z}/2)':eval=frame:flags=lanczos,crop=${W}:${H},noise=alls=3:allf=t,format=yuv420p[e];`
    + `${smokeChain(1, D)};${screen('e', 0.34, 'out')}`;
  run(['-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${WORK}/ov/end.png`, ...smokeIn(D, FILM.smoke.ss + 6), '-filter_complex', fc, '-map', '[out]', ...ENC, out]);
  return out;
}

/* ---------- lớp chữ (cùng hệ chữ với overlays.mjs) ---------- */
const FNT = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'fonts', f)).toString('base64');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const CSS = (W, H) => `
@font-face{font-family:PFV;font-weight:400 900;src:url(${FNT('playfair-display-vietnamese-wght-normal.woff2')})}
@font-face{font-family:PFL;font-weight:400 900;src:url(${FNT('playfair-display-latin-wght-normal.woff2')})}
@font-face{font-family:PFVI;font-style:italic;font-weight:400 900;src:url(${FNT('playfair-display-vietnamese-wght-italic.woff2')})}
@font-face{font-family:PFLI;font-style:italic;font-weight:400 900;src:url(${FNT('playfair-display-latin-wght-italic.woff2')})}
@font-face{font-family:BV5;font-weight:500;src:url(${FNT('be-vietnam-pro-vietnamese-500-normal.woff2')})}
@font-face{font-family:BVL5;font-weight:500;src:url(${FNT('be-vietnam-pro-latin-500-normal.woff2')})}
:root{--linen:#F4EFE6;--paper:#FBF8F3;--lav:#BCA8E6;--peach:#F2C0A8;--amber:#E9B872}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:transparent;overflow:hidden}
body{position:relative;color:var(--linen);-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
.disp{font-family:PFL,PFV,serif;font-weight:400;letter-spacing:-.01em;line-height:1.08}
.it{font-family:PFLI,PFVI,serif;font-style:italic;font-weight:400;line-height:1.08}
.sc{font-family:BVL5,BV5,sans-serif;font-weight:500;text-transform:uppercase;letter-spacing:.32em;font-size:13px;line-height:1.62}
.shade{position:absolute;inset:0}`;

const LOGO = `<svg viewBox="0 0 26 26" width="26" height="26"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BCA8E6"/><stop offset=".618" stop-color="#F2C0A8"/><stop offset="1" stop-color="#AACBE0"/></linearGradient></defs><circle cx="13" cy="13" r="12" fill="url(#g)"/><path d="M17.3593 7.0000A7.4164 7.4164 0 1 0 20.0534 15.2918A4.5836 4.5836 0 0 1 17.3593 7.0000z" fill="#15121C" opacity=".85"/></svg>`;
const OV = {
  hdr: f => `<div class="shade" style="background:linear-gradient(180deg,rgba(21,18,28,.42),rgba(21,18,28,0) 178px)"></div>
  <div class="sc" style="position:absolute;left:42px;top:42px;opacity:.85">${esc(f.brand)} · ${esc(f.line)}</div>
  <div class="sc" style="position:absolute;right:42px;top:42px;opacity:.62">${esc(f.tag)}</div>`,
  title: f => `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.72),rgba(21,18,28,0) 61.8%)"></div>
  <div style="position:absolute;left:42px;right:42px;bottom:178px">
    <div class="sc" style="color:var(--amber)">${esc(f.title.eyebrow)}</div>
    <div class="disp" style="font-size:110px;margin-top:16px">${esc(f.title.name)}</div>
    <div class="it" style="font-size:42px;margin-top:16px;color:var(--paper);opacity:.9">${esc(f.title.sub)}</div>
    <i style="display:block;width:68px;height:1px;background:var(--amber);margin-top:26px"></i>
  </div>`,
  cap: ([eb, line]) => `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.62),rgba(21,18,28,0) 466px)"></div>
  <div style="position:absolute;left:42px;bottom:178px;max-width:996px">
    <div class="sc" style="color:var(--amber);display:flex;align-items:center;gap:16px"><i style="display:block;width:42px;height:1px;background:var(--amber)"></i>${esc(eb)}</div>
    <div class="it" style="font-size:42px;margin-top:10px">${esc(line)}</div>
  </div>`,
  end: f => `<div class="shade" style="background:radial-gradient(ellipse at 61.8% 38.2%,rgba(168,112,52,.36),rgba(21,18,28,0) 61.8%),radial-gradient(ellipse at 20% 90%,rgba(111,91,174,.2),rgba(21,18,28,0) 50%),#15121C"></div>
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:110px">
    <div class="disp" style="font-size:110px">${esc(f.end.name)}</div>
    <div class="sc" style="margin-top:16px;color:var(--amber)">${esc(f.end.sub)}</div>
    <i style="display:block;width:42px;height:1px;background:var(--amber);margin:42px 0 26px"></i>
    <div style="display:flex;align-items:center;gap:10px">${LOGO}<span class="disp" style="font-size:26px">Dream <span class="it" style="font-weight:300">Labs</span></span></div>
    <div class="sc" style="margin-top:10px;font-size:10px;opacity:.62">Phim mẫu · concept · dreamlabs.vn</div>
  </div>`,
};

async function overlays() {
  const { chromium } = require('playwright'), f = FILM, dir = `${WORK}/ov`;
  fs.mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: f.W, height: f.H }, deviceScaleFactor: K });
  const shot = async (file, html) => {
    await page.setContent(`<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>${CSS(f.W, f.H)}</style></head><body>${html}</body></html>`);
    await page.evaluate(async () => { for (const n of ['400 20px PFL', '400 20px PFV', 'italic 400 20px PFLI', 'italic 400 20px PFVI', '500 13px BVL5', '500 13px BV5']) await document.fonts.load(n, 'Aăâổ'); await document.fonts.ready; });
    await page.waitForTimeout(100);
    await page.screenshot({ path: `${dir}/${file}`, omitBackground: true });
  };
  await shot('hdr.png', OV.hdr(f)); await shot('title.png', OV.title(f)); await shot('end.png', OV.end(f));
  for (const [i, s] of f.shots.entries()) if (s.cap) await shot(`cap${i}.png`, OV.cap(s.cap));
  await browser.close();
}

async function film() {
  fs.mkdirSync(WORK, { recursive: true }); fs.mkdirSync(OUT, { recursive: true });
  await overlays();
  const segs = FILM.shots.map((_, i) => renderShot(i)), durs = FILM.shots.map(s => s.d);
  segs.push(renderEnd()); durs.push(S);
  let fc = '', last = '0:v', off = 0;
  for (let i = 1; i < segs.length; i++) {
    off += durs[i - 1] - X;
    const o = i === segs.length - 1 ? 'vout' : `x${i}`;
    fc += `${fc ? ';' : ''}[${last}][${i}:v]xfade=transition=fade:duration=${X}:offset=${r3(off)}[${o}]`;
    last = o;
  }
  const total = r3(durs.reduce((a, b) => a + b, 0) - X * (segs.length - 1));
  // nhạc: phách mạnh rơi vào điểm bắt đầu mỗi chuyển cảnh (offset xfade)
  const cuts = []; { let o = 0; for (let i = 0; i < durs.length - 1; i++) { o += durs[i] - X; cuts.push(r3(o)); } }
  const wav = `${WORK}/music.wav`; music(wav, total, cuts);
  const aud = `${WORK}/music-16lufs.wav`;
  const pre = `aecho=0.8:0.62:61|97|157:0.22|0.16|0.1,afade=t=in:st=0:d=0.262,afade=t=out:st=${r3(total - 1.11)}:d=1.11`;
  const meas = JSON.parse(execFileSync('bash', ['-c', `ffmpeg -hide_banner -i "${wav}" -af "${pre},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p'`]).toString());
  run(['-i', wav, '-af', `${pre},loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=${meas.input_i}:measured_TP=${meas.input_tp}:measured_LRA=${meas.input_lra}:measured_thresh=${meas.input_thresh}:offset=${meas.target_offset}:linear=true,aresample=48000,atrim=duration=${total}`, '-c:a', 'pcm_s16le', aud]);
  const master = `${OUT}/${NAME}-4k.mp4`;
  run([...segs.flatMap(s => ['-i', s]), '-i', aud, '-filter_complex', fc, '-map', '[vout]', '-map', `${segs.length}:a`, '-c:v', 'libx265', '-preset', 'medium', '-crf', '17', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-x265-params', 'log-level=error', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', master]);
  const web = `${ROOT}/media/sm-${NAME}.mp4`;
  for (const crf of [22, 24, 26, 28]) {
    run(['-i', master, '-vf', `scale=${FILM.W}:${FILM.H}:flags=lanczos,format=yuv420p`, '-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf), '-profile:v', 'high', '-level', '4.1', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', web]);
    if (fs.statSync(web).size / 1048576 < MAXMB) break;
  }
  const tp = r3(durs[0] * 0.62);
  run(['-ss', String(tp), '-i', master, '-frames:v', '1', '-vf', `scale=${FILM.W}:${FILM.H}:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/media/sm-${NAME}.webp`]);
  run(['-ss', String(FILM.cover.t ?? tp), '-i', master, '-frames:v', '1', '-vf', `crop=iw:iw*791/1280:0:(ih-iw*791/1280)*${FILM.cover.y},scale=1280:791:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}.webp`]);
  const s = FILM.shots[0]; // trước / sau: cùng khung, chưa grade, chưa chữ, chưa khói
  run(['-ss', String(s.ss), '-t', String(s.d * 1.618 + 1), '-i', `${SRC}/${s.id}.mp4`, '-vf', `${shotFilter(s, s.d, false)},scale=${FILM.W}:${FILM.H}:flags=lanczos,trim=start=${tp},setpts=PTS-STARTPTS`, '-frames:v', '1', '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${NAME}-before.webp`]);
  const mb = n => (fs.statSync(n).size / 1048576).toFixed(2);
  console.log(`${NAME}: ${total}s · cắt ${cuts.join(' / ')} · master ${mb(master)} MB · web ${mb(web)} MB`);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) await film();
