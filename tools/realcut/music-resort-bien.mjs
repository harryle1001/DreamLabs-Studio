/* Nhạc nền tự tổng hợp bằng code cho video-resort-bien (không dùng mẫu âm thanh bên ngoài → không vướng bản quyền).
   Pad hợp âm + piano rải + bass + tiếng "swell" đón mỗi lần chuyển cảnh, đổi hợp âm đúng điểm cắt.
   node tools/realcut/music-resort-bien.mjs <out.wav>   (fade + -16 LUFS rồi lưu ${RC_BASE}/music/resort-bien.m4a, xem media/CREDITS.md) */
import fs from 'fs';
const SR = 48000, DUR = 14.6, N = Math.ceil(SR * DUR);
const L = new Float32Array(N), R = new Float32Array(N);
const hz = m => 440 * 2 ** ((m - 69) / 12);
// điểm cắt = giữa mỗi lần hòa cảnh (films.mjs: T, S, S, 1.618, S + thẻ kết; hòa 0.424 s)
const CUT = [4.024, 6.218, 8.412, 9.606, 11.8];
const SEG = [0, ...CUT, DUR];
const CH = [ // [bass, ...voicing] (MIDI)
  [38, 62, 66, 69, 73, 76], // Dmaj9
  [35, 59, 62, 66, 69, 73], // Bm9
  [31, 55, 59, 62, 66, 73], // Gmaj7#11
  [40, 55, 59, 62, 66, 71], // Em9
  [33, 57, 61, 64, 71, 76], // A add9
  [38, 62, 66, 69, 73, 78], // Dmaj9 (kết)
];
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const add = (i, l, r) => { if (i >= 0 && i < N) { L[i] += l; R[i] += r; } };
const env = (t, a, d) => Math.min(1, t / a) * Math.min(1, Math.max(0, d - t) / 0.4);

for (let k = 0; k < CH.length; k++) {
  const t0 = SEG[k], t1 = SEG[k + 1] + 0.6, [bass, ...v] = CH[k];
  // pad: mỗi nốt 2 dao động lệch nhẹ, hài âm mềm
  v.forEach((m, j) => {
    const f = hz(m), pan = (j / (v.length - 1)) * 1.2 - 0.6, amp = 0.032;
    for (let i = Math.floor(t0 * SR); i < t1 * SR && i < N; i++) {
      const t = i / SR - t0, e = env(t, 0.686, t1 - t0) * (0.82 + 0.18 * Math.sin(2 * Math.PI * 0.18 * (i / SR) + j));
      const s = Math.sin(2 * Math.PI * f * 1.0015 * t + j) + Math.sin(2 * Math.PI * f * 0.9985 * t) + 0.22 * Math.sin(4 * Math.PI * f * t) + 0.08 * Math.sin(6 * Math.PI * f * t);
      add(i, s * e * amp * (1 - pan) * 0.5, s * e * amp * (1 + pan) * 0.5);
    }
  });
  // bass
  const fb = hz(bass);
  for (let i = Math.floor(t0 * SR); i < t1 * SR && i < N; i++) {
    const t = i / SR - t0, e = env(t, 0.162, t1 - t0) * Math.exp(-t * 0.25);
    const s = (Math.sin(2 * Math.PI * fb * t) + 0.3 * Math.sin(4 * Math.PI * fb * t)) * e * 0.16;
    add(i, s, s);
  }
  // piano rải: chia đều đoạn, nốt đầu rơi đúng điểm cắt
  const notes = [...v, v[2] + 12, v[1] + 12], len = SEG[k + 1] - t0, n = Math.max(3, Math.round(len / 0.3));
  for (let q = 0; q < n; q++) {
    const m = notes[(q * 3 + k) % notes.length], f = hz(m), ts = t0 + (q * len) / n, vel = q === 0 && k > 0 ? 0.11 : 0.055 + 0.02 * rnd(), pan = rnd() * 0.8 - 0.4;
    for (let i = Math.floor(ts * SR), c = 0; c < SR * 2.2; i++, c++) {
      const t = c / SR, e = Math.min(1, t / 0.004) * Math.exp(-t * 2.2);
      const s = (Math.sin(2 * Math.PI * f * t) + 0.42 * Math.sin(4 * Math.PI * f * t) * Math.exp(-t * 3) + 0.16 * Math.sin(6 * Math.PI * f * t) * Math.exp(-t * 5)) * e * vel;
      add(i, s * (1 - pan), s * (1 + pan));
    }
  }
}
// swell trước mỗi điểm cắt: tiếng gió lọc (noise) tăng dần 0.686 s rồi tắt ngay tại điểm cắt
for (const c of CUT) {
  let lp = 0, lp2 = 0;
  for (let i = Math.floor((c - 0.686) * SR); i < c * SR; i++) {
    const p = (i / SR - (c - 0.686)) / 0.686, a = 0.02 + 0.2 * p * p, w = rnd() * 2 - 1;
    lp += a * (w - lp); lp2 += a * (lp - lp2);
    const s = lp2 * p * p * 0.5; add(i, s, s * 0.9);
  }
}
// reverb: 4 comb + phản hồi chéo trái/phải
const rv = (X, Y, ds, g, mix) => { const out = new Float32Array(N); for (const d of ds) { const D = Math.floor(d * SR / 1000), b = new Float32Array(N); for (let i = 0; i < N; i++) { b[i] = X[i] + (i >= D ? b[i - D] * g : 0) ; out[i] += (i >= D ? b[i - D] : 0) / ds.length; } } for (let i = 0; i < N; i++) Y[i] = X[i] + out[i] * mix; };
const L2 = new Float32Array(N), R2 = new Float32Array(N);
rv(L, L2, [42.3, 51.7, 61.9, 77.1], 0.78, 0.55); rv(R, R2, [44.9, 55.3, 64.1, 81.7], 0.78, 0.55);
let pk = 0; for (let i = 0; i < N; i++) pk = Math.max(pk, Math.abs(L2[i]), Math.abs(R2[i]));
const buf = Buffer.alloc(44 + N * 4); const g = 0.89 / pk;
buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22);
buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { buf.writeInt16LE(Math.round(Math.tanh(L2[i] * g) * 32000), 44 + i * 4); buf.writeInt16LE(Math.round(Math.tanh(R2[i] * g) * 32000), 46 + i * 4); }
fs.writeFileSync(process.argv[2] || 'video-resort-bien.wav', buf);
console.log('music ok', DUR, 's');
