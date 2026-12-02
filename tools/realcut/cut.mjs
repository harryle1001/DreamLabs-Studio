/* Dựng phim realcut bằng ffmpeg (FFmpeg 9, NVENC). Cần chạy overlays.mjs trước.
   node tools/realcut/cut.mjs [tên-phim ...]
   Nguồn: D:/ai-cache/dreamlabs-video/src/<id>.mp4 (Pexels) → work/<phim>/seg*.mp4 → out/<phim>-4k.mp4 (master 4K HEVC)
   → media/sm-<phim>.mp4 (1080p H.264, không tiếng, faststart) + media/sm-<phim>.webp (poster) + img/sm-<phim>.webp (bìa 1280×791)
   + img/sm-<phim>-before.webp (phim edit-video: cùng khung hình chưa chỉnh màu, chưa có chữ). */
import { execFileSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { FILMS, X, S } from './films.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const BASE = process.env.RC_BASE || 'D:/ai-cache/dreamlabs-video';
const SRC = `${BASE}/src`, WORK = `${BASE}/work`, OUT = `${BASE}/out`;
const FPS = 30, K = +(process.env.RC_K || 2); // ×2: thiết kế 1920 → master 3840 (RC_K=1: master 1080p cho máy không GPU)
const MAXMB = 6;
/* RC_CPU=1: máy không có GPU (phiên cloud) → libx264/libx265 thay NVENC */
const CPU = !!process.env.RC_CPU;
const ENC_SEG = CPU ? ['-c:v', 'libx264', '-preset', 'medium', '-crf', '12'] : ['-c:v', 'h264_nvenc', '-preset', 'p6', '-rc', 'vbr', '-cq', '14', '-b:v', '0'];
const ENC_MASTER = CPU ? ['-c:v', 'libx265', '-preset', 'medium', '-crf', '18', '-x265-params', 'log-level=error'] : ['-c:v', 'hevc_nvenc', '-preset', 'p7', '-rc', 'vbr', '-cq', '17', '-b:v', '0'];
const ENC_WEB = crf => CPU ? ['-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf - 2)] : ['-c:v', 'h264_nvenc', '-preset', 'p6', '-cq', String(crf), '-b:v', '0'];

const run = (args, quiet = true) => execFileSync('ffmpeg', ['-hide_banner', '-v', quiet ? 'error' : 'info', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const probe = f => { const o = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f]).toString().trim().split('\n')[0].split(','); return { w: +o[0], h: +o[1] } };
const r3 = n => Math.round(n * 1000) / 1000;

/* màu: linen ấm, bóng tím nhẹ, highlight kem; vignette mềm */
const GRADE = [
  'eq=contrast=1.04:saturation=0.9',
  'colorbalance=rs=-0.03:gs=-0.05:bs=0.06:rm=0.03:gm=0.005:bm=-0.025:rh=0.035:gh=0.02:bh=-0.03',
  "curves=r='0/0.03 1/0.985':g='0/0.02 1/0.975':b='0/0.05 1/0.955'",
  'vignette=angle=PI/5',
].join(',');

function shotFilter(f, s, D, grade = true) {
  const W = f.W * K, H = f.H * K, src = probe(`${SRC}/${s.id}.mp4`), a = W / H;
  let cw = src.w, ch = src.h;
  if (src.w / src.h > a) cw = Math.round(src.h * a / 2) * 2; else ch = Math.round(src.w / a / 2) * 2;
  if (s.zm) { cw = Math.round(cw / s.zm / 2) * 2; ch = Math.round(ch / s.zm / 2) * 2; }
  const cx = Math.round((src.w - cw) * (s.cx ?? 0.5)), cy = Math.round((src.h - ch) * (s.cy ?? 0.5));
  const p = `(t/${D})`, ease = `(${p}*${p}*(3-2*${p}))`, Z = 0.0618;
  const z = s.mv === 'out' ? `(1+${Z}-${Z}*${ease})` : s.mv === 'in' ? `(1+${Z}*${ease})` : `${1 + Z}`;
  const xs = s.mv === 'right' ? `(iw-${W})*${ease}` : s.mv === 'left' ? `(iw-${W})*(1-${ease})` : `(iw-${W})/2`;
  return [
    'setpts=PTS-STARTPTS', `crop=${cw}:${ch}:${cx}:${cy}`,
    ...(s.ramp ? ['minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1', `setpts='if(lt(T,${s.ramp}),T/1.618,${s.ramp}/1.618+(T-${s.ramp})*2)/TB'`] : []),
    // rampK: [k, R] → R giây nguồn đầu chạy nhanh ×k rồi về tốc độ thật (video-resort-bien)
    ...(s.rampK ? [`setpts='(if(lt(T,${s.rampK[1]}),T/${s.rampK[0]},${r3(s.rampK[1] / s.rampK[0])}+(T-${s.rampK[1]})))/TB'`] : []),
    `fps=${FPS}`,
    `scale=w='2*trunc(${W}*${z}/2)':h='2*trunc(${H}*${z}/2)':eval=frame:flags=lanczos`,
    `crop=${W}:${H}:'${xs}':'(ih-${H})/2'`,
    ...(grade ? [GRADE] : []), 'format=yuv420p',
  ].join(',');
}

function renderShot(name, f, i) {
  const s = f.shots[i], D = s.d, ov = `${WORK}/${name}/ov`, out = `${WORK}/${name}/seg${i}.mp4`;
  const need = s.ramp ? s.ramp + (D - s.ramp / 1.618) / 2 : s.rampK ? D + s.rampK[1] * (1 - 1 / s.rampK[0]) : D; // giây nguồn cần cho D giây ra
  const inputs = ['-ss', String(s.ss), '-t', String(r3(need + 0.5)), '-i', `${SRC}/${s.id}.mp4`];
  const lay = [];
  lay.push({ file: 'hdr.png', fin: i === 0 ? [0.262, 0.686] : null, fout: null, slide: 0 });
  if (i === 0) lay.push({ file: 'title.png', fin: [0.424, 0.686], fout: [D - X - 0.686, 0.424], slide: 26 * K });
  if (s.cap) lay.push({ file: `cap${i}.png`, fin: [0.262, 0.424], fout: [D - X - 0.424, 0.424], slide: 16 * K });
  let fc = `[0:v]${shotFilter(f, s, D)}[v0]`, last = 'v0';
  lay.forEach((L, k) => {
    inputs.push('-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${ov}/${L.file}`);
    const n = k + 1, fx = ['format=rgba'];
    if (L.fin) fx.push(`fade=t=in:st=${r3(L.fin[0])}:d=${L.fin[1]}:alpha=1`);
    if (L.fout) fx.push(`fade=t=out:st=${r3(L.fout[0])}:d=${L.fout[1]}:alpha=1`);
    const y = L.slide && L.fin ? `'if(lt(t,${L.fin[0]}),${L.slide},${L.slide}*pow(max(0,1-(t-${L.fin[0]})/${L.fin[1] * 1.618}),2))'` : '0';
    fc += `;[${n}:v]${fx.join(',')}[o${n}];[${last}][o${n}]overlay=x=0:y=${y}:eval=frame:shortest=1[v${n}]`;
    last = `v${n}`;
  });
  fc += `;[${last}]format=yuv420p,trim=duration=${D}[out]`;
  run([...inputs, '-filter_complex', fc, '-map', '[out]', '-an', ...ENC_SEG, '-r', String(FPS), out]);
  return out;
}

function renderEnd(name, f) {
  const W = f.W * K, H = f.H * K, D = S, out = `${WORK}/${name}/seg-end.mp4`;
  const z = `(1+0.0236*(t/${D}))`;
  run(['-loop', '1', '-framerate', String(FPS), '-t', String(D), '-i', `${WORK}/${name}/ov/end.png`, '-filter_complex',
    `[0:v]format=rgb24,scale=w='2*trunc(${W}*${z}/2)':h='2*trunc(${H}*${z}/2)':eval=frame:flags=lanczos,crop=${W}:${H},noise=alls=3:allf=t,format=yuv420p[out]`,
    '-map', '[out]', ...ENC_SEG, '-r', String(FPS), out]);
  return out;
}

function coverImg(name, f, master, tp) { // bìa 1280×791; phim dọc: chọn khung + vị trí cắt trong films.mjs (cover: { t, y })
  const vert = f.H > f.W, t = f.cover?.t ?? tp, y = f.cover?.y ?? 0.382;
  run(['-ss', String(t), '-i', master, '-frames:v', '1', '-vf', vert ? `crop=iw:iw*791/1280:0:(ih-iw*791/1280)*${y},scale=1280:791:flags=lanczos` : `crop=ih*1280/791:ih:(iw-ih*1280/791)/2:0,scale=1280:791:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${name}.webp`]);
}

function film(name) {
  const f = FILMS[name];
  fs.mkdirSync(`${WORK}/${name}`, { recursive: true }); fs.mkdirSync(OUT, { recursive: true });
  const segs = f.shots.map((_, i) => renderShot(name, f, i)), durs = f.shots.map(s => s.d);
  segs.push(renderEnd(name, f)); durs.push(S);
  // xfade chain
  const inputs = segs.flatMap(s => ['-i', s]);
  let fc = '', last = '0:v', off = 0;
  for (let i = 1; i < segs.length; i++) {
    off += durs[i - 1] - X;
    const o = i === segs.length - 1 ? 'out' : `x${i}`;
    fc += `${fc ? ';' : ''}[${last}][${i}:v]xfade=transition=fade:duration=${X}:offset=${r3(off)}[${o}]`;
    last = o;
  }
  const total = r3(durs.reduce((a, b) => a + b, 0) - X * (segs.length - 1));
  const master = `${OUT}/${name}-4k.mp4`;
  /* nhạc nền (nếu có): ${BASE}/music/<music>.m4a — đã fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS, dài đúng phim */
  const mus = f.music && `${BASE}/music/${f.music}.m4a`, A = mus && fs.existsSync(mus) ? ['-i', mus] : [];
  const AM = n => A.length ? ['-map', `${n}:a`, '-c:a', 'aac', '-b:a', '128k', '-shortest'] : ['-an'];
  run([...inputs, ...A, '-filter_complex', fc, '-map', '[out]', ...AM(segs.length), ...ENC_MASTER, '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', master]);
  // web
  const vert = f.H > f.W, web = `${ROOT}/media/sm-${name}.mp4`;
  for (const crf of [24, 26, 28, 30]) {
    run(['-i', master, '-vf', `scale=${f.W}:${f.H}:flags=lanczos,format=yuv420p`, ...(A.length ? ['-c:a', 'aac', '-b:a', '128k'] : ['-an']), ...ENC_WEB(crf), '-profile:v', 'high', '-level', '4.1', '-movflags', '+faststart', web]);
    if (fs.statSync(web).size / 1048576 < MAXMB) break;
  }
  // poster + bìa: khung có thẻ tiêu đề
  const tp = r3(durs[0] * 0.62);
  run(['-ss', String(tp), '-i', master, '-frames:v', '1', '-vf', `scale=${f.W}:${f.H}:flags=lanczos`, '-c:v', 'libwebp', '-quality', '80', `${ROOT}/media/sm-${name}.webp`]);
  coverImg(name, f, master, tp);
  if (name.startsWith('video-')) { // trước / sau: cùng khung, chưa grade, chưa chữ
    const s = f.shots[0];
    run(['-ss', String(s.ss), '-t', String(s.d), '-i', `${SRC}/${s.id}.mp4`, '-vf', `${shotFilter(f, s, s.d, false)},scale=${f.W}:${f.H}:flags=lanczos`, '-ss', String(tp), '-frames:v', '1', '-c:v', 'libwebp', '-quality', '80', `${ROOT}/img/sm-${name}-before.webp`]);
  }
  const mb = n => (fs.statSync(n).size / 1048576).toFixed(2);
  console.log(`${name}: ${total}s · master ${mb(master)} MB · web ${mb(web)} MB`);
}

const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(FILMS);
for (const n of names) process.env.RC_COVERS ? coverImg(n, FILMS[n], `${OUT}/${n}-4k.mp4`, r3(FILMS[n].shots[0].d * 0.62)) : film(n);
