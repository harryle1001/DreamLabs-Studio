/* Lớp chữ cho phim realcut: mỗi khối chữ là một PNG trong suốt kích thước khung (thiết kế ở 1920×1080 / 1080×1920, chụp ×2 → 4K).
   Chạy: node tools/realcut/overlays.mjs [tên-phim]   (cần playwright ở E:\CLAUDE CODE\node_modules (máy cũ: D:), PLAYWRIGHT_BROWSERS_PATH đặt sẵn) */
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
import { FILMS } from './films.mjs';

const require = createRequire(process.env.RC_REQUIRE || 'D:/CLAUDE CODE/package.json');
const { chromium } = require('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../..');
const WORK = process.env.RC_WORK || 'D:/ai-cache/dreamlabs-video/work';
const F = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'fonts', f)).toString('base64');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const CSS = (W, H) => `
@font-face{font-family:PFV;font-weight:400 900;src:url(${F('playfair-display-vietnamese-wght-normal.woff2')})}
@font-face{font-family:PFL;font-weight:400 900;src:url(${F('playfair-display-latin-wght-normal.woff2')})}
@font-face{font-family:PFVI;font-style:italic;font-weight:400 900;src:url(${F('playfair-display-vietnamese-wght-italic.woff2')})}
@font-face{font-family:PFLI;font-style:italic;font-weight:400 900;src:url(${F('playfair-display-latin-wght-italic.woff2')})}
@font-face{font-family:BV;font-weight:400;src:url(${F('be-vietnam-pro-vietnamese-400-normal.woff2')})}
@font-face{font-family:BVL;font-weight:400;src:url(${F('be-vietnam-pro-latin-400-normal.woff2')})}
@font-face{font-family:BV5;font-weight:500;src:url(${F('be-vietnam-pro-vietnamese-500-normal.woff2')})}
@font-face{font-family:BVL5;font-weight:500;src:url(${F('be-vietnam-pro-latin-500-normal.woff2')})}
:root{--linen:#F4EFE6;--paper:#FBF8F3;--night:#15121C;--lav:#BCA8E6;--peach:#F2C0A8;--mist:#AACBE0}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;background:transparent;overflow:hidden}
body{position:relative;color:var(--linen);-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
.disp{font-family:PFL,PFV,serif;font-weight:400;letter-spacing:-.01em;line-height:1.08}
.it{font-family:PFLI,PFVI,serif;font-style:italic;font-weight:400;line-height:1.08}
.sc{font-family:BVL5,BV5,sans-serif;font-weight:500;text-transform:uppercase;letter-spacing:.32em;font-size:13px;line-height:1.62}
.body{font-family:BVL,BV,sans-serif;font-weight:400}
.shade{position:absolute;inset:0}
`;

const V = (W, H) => H > W;

function hdr(f) {
  const { W, H } = f, pad = V(W, H) ? 42 : 42;
  return `<div class="shade" style="background:linear-gradient(180deg,rgba(21,18,28,.42),rgba(21,18,28,0) 178px)"></div>
  ${f.brand === 'Concept' ? `<div class="sc" style="position:absolute;left:${pad}px;top:${pad}px;opacity:.85">Concept · ${esc(f.line)}</div>`
    : `<div class="sc" style="position:absolute;left:${pad}px;top:${pad}px;opacity:.85">Concept · ${esc(f.brand)}</div>
  <div class="sc" style="position:absolute;right:${pad}px;top:${pad}px;opacity:.62">${esc(f.line)}</div>`}`;
}

function cap(f, [eb, line]) {
  const v = V(f.W, f.H), L = v ? 42 : 68, B = v ? 178 : 68;
  return `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.62),rgba(21,18,28,0) ${v ? 466 : 288}px)"></div>
  <div style="position:absolute;left:${L}px;bottom:${B}px;max-width:${v ? 996 : 1187}px">
    <div class="sc" style="color:var(--peach);display:flex;align-items:center;gap:16px"><i style="display:block;width:42px;height:1px;background:var(--lav)"></i>${esc(eb)}</div>
    <div class="it" style="font-size:42px;margin-top:10px">${esc(line)}</div>
  </div>`;
}

function title(f) {
  const v = V(f.W, f.H), t = f.title;
  if (v) return `<div class="shade" style="background:linear-gradient(0deg,rgba(21,18,28,.7),rgba(21,18,28,0) 61.8%)"></div>
  <div style="position:absolute;left:42px;right:42px;bottom:178px">
    <div class="sc" style="color:var(--peach)">${esc(t.eyebrow)}</div>
    <div class="disp" style="font-size:110px;margin-top:16px">${esc(t.name)}</div>
    <div class="it" style="font-size:42px;margin-top:16px;color:var(--paper);opacity:.9">${esc(t.sub)}</div>
    <i style="display:block;width:68px;height:1px;background:var(--lav);margin-top:26px"></i>
  </div>`;
  return `<div class="shade" style="background:linear-gradient(90deg,rgba(21,18,28,.66),rgba(21,18,28,.18) 38.2%,rgba(21,18,28,0) 61.8%)"></div>
  <div style="position:absolute;left:110px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;padding-top:110px">
    <div class="sc" style="color:var(--peach)">${esc(t.eyebrow)}</div>
    <div class="disp" style="font-size:110px;margin-top:16px">${esc(t.name)}</div>
    <div class="it" style="font-size:42px;margin-top:16px;color:var(--paper);opacity:.9">${esc(t.sub)}</div>
    <i style="display:block;width:68px;height:1px;background:var(--lav);margin-top:26px"></i>
  </div>`;
}

const LOGO = `<svg viewBox="0 0 26 26" width="26" height="26"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BCA8E6"/><stop offset=".618" stop-color="#F2C0A8"/><stop offset="1" stop-color="#AACBE0"/></linearGradient></defs><circle cx="13" cy="13" r="12" fill="url(#g)"/><path d="M17.3593 7.0000A7.4164 7.4164 0 1 0 20.0534 15.2918A4.5836 4.5836 0 0 1 17.3593 7.0000z" fill="#15121C" opacity=".85"/></svg>`;

function end(f) {
  const v = V(f.W, f.H), e = f.end;
  return `<div class="shade" style="background:radial-gradient(ellipse at 61.8% 38.2%,rgba(111,91,174,.42),rgba(21,18,28,0) 61.8%),radial-gradient(ellipse at 20% 90%,rgba(168,112,95,.22),rgba(21,18,28,0) 50%),#15121C"></div>
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:${v ? 110 : 42}px">
    <div class="disp" style="font-size:${v ? 110 : 68}px">${esc(e.name)}</div>
    <div class="sc" style="margin-top:16px;color:var(--peach)">${esc(e.sub)}</div>
    <i style="display:block;width:42px;height:1px;background:var(--lav);margin:42px 0 26px"></i>
    <div style="display:flex;align-items:center;gap:10px">${LOGO}<span class="disp" style="font-size:26px">Dream <span class="it" style="font-weight:300">Labs</span></span></div>
    <div class="sc" style="margin-top:10px;font-size:10px;opacity:.62">Phim mẫu concept · dreamlabs.vn</div>
  </div>`;
}

const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(FILMS);
const browser = await chromium.launch();
for (const name of names) {
  const f = FILMS[name], dir = path.join(WORK, name, 'ov');
  fs.mkdirSync(dir, { recursive: true });
  const page = await browser.newPage({ viewport: { width: f.W, height: f.H }, deviceScaleFactor: 2 });
  const shot = async (file, html) => {
    await page.setContent(`<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>${CSS(f.W, f.H)}</style></head><body>${html}</body></html>`);
    await page.evaluate(async () => { await document.fonts.ready; const need = ['400 20px PFL','400 20px PFV','italic 400 20px PFLI','italic 400 20px PFVI','500 13px BVL5','500 13px BV5','400 13px BVL','400 13px BV']; for (const n of need) await document.fonts.load(n, 'Aăâ'); if (!document.fonts.check('400 20px PFL')) throw new Error('font missing'); });
    await page.waitForTimeout(100);
    await page.screenshot({ path: path.join(dir, file), omitBackground: true });
  };
  await shot('hdr.png', hdr(f));
  await shot('title.png', title(f));
  await shot('end.png', end(f));
  for (const [i, s] of f.shots.entries()) if (s.cap) await shot(`cap${i}.png`, cap(f, s.cap));
  await page.close();
  console.log('overlays', name);
}
await browser.close();
