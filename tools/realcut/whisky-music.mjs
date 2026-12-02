/* Nhạc nền cho video-whisky: tự tổng hợp bằng code (không dùng mẫu âm thanh bên ngoài → không vướng bản quyền).
   Lounge jazz chậm cung Rê thứ: piano điện (FM, tremolo), contrabass gảy, chổi trống, pad nền. Ô nhịp dài đúng bằng khoảng giữa hai lần cắt
   nên mỗi chuyển cảnh rơi vào phách mạnh. Xuất WAV 48 kHz stereo; fade, vang và chuẩn hóa -16 LUFS làm ở whisky.mjs. */
import fs from 'fs';

const SR = 48000, TAU = Math.PI * 2;
const hz = m => 440 * 2 ** ((m - 69) / 12);
// hợp âm (MIDI) — Dm9 · Gm9 · B♭maj7 · A7sus4→A7(♭9) · Dm9
const CH = { Dm9: [50, 53, 57, 60, 64], Gm9: [55, 58, 62, 65, 69], Bbmaj7: [58, 62, 65, 69, 74], A7sus: [57, 62, 64, 67, 71], A7: [57, 61, 64, 67, 70], Dadd9: [50, 57, 62, 65, 64 + 12] };
const BASS = { Dm9: [38, 45], Gm9: [43, 50], Bbmaj7: [46, 41], A7sus: [45, 40], A7: [45, 44], Dadd9: [38, 38] };

export function music(file, total, cuts) {
  const bar = cuts[1] - cuts[0], beat = bar / 4;
  const t0 = cuts[0] - bar * Math.ceil(cuts[0] / bar); // ô nhịp đầu tiên (có thể âm: phần mở đầu là nhịp lấy đà)
  const N = Math.ceil((total + 0.5) * SR), L = new Float32Array(N), R = new Float32Array(N);
  const add = (t, fn, dur, pan = 0) => { const i0 = Math.max(0, Math.round(t * SR)), n = Math.min(N - i0, Math.round(dur * SR)); const gl = Math.cos((pan + 1) * Math.PI / 4), gr = Math.sin((pan + 1) * Math.PI / 4); for (let k = 0; k < n; k++) { const v = fn(k / SR, t + k / SR); L[i0 + k] += v * gl; R[i0 + k] += v * gr; } };

  // piano điện: sóng sin + partial chuông FM, tắt dần, tremolo nhẹ
  const ep = (m, vel, dur, det = 0) => { const f = hz(m) * (1 + det); return (t, T) => { const env = Math.min(1, t / 0.006) * Math.exp(-t / 1.6) * (t > dur ? Math.exp(-(t - dur) / 0.12) : 1); const I = 1.2 * Math.exp(-t / 0.35); return vel * env * (Math.sin(TAU * f * t + I * Math.sin(TAU * f * t)) + 0.18 * Math.sin(TAU * 2 * f * t) + 0.06 * Math.sin(TAU * 7 * f * t) * Math.exp(-t / 0.08)) * (1 + 0.12 * Math.sin(TAU * 4.2 * T)); }; };
  const bass = (m, vel) => { const f = hz(m); return t => vel * Math.min(1, t / 0.004) * Math.exp(-t / 0.55) * (Math.sin(TAU * f * t) + 0.35 * Math.sin(TAU * 2 * f * t) * Math.exp(-t / 0.15)); };
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
  const brush = (vel, len) => { let lp = 0, hp = 0, prev = 0; return t => { const x = rnd(); lp += 0.35 * (x - lp); hp = 0.92 * (hp + lp - prev); prev = lp; return vel * hp * Math.min(1, t / (len * 0.4)) * Math.exp(-Math.max(0, t - len * 0.4) / (len * 0.3)); }; };
  const pad = (ms, dur) => t => { const e = Math.min(1, t / 0.9) * Math.min(1, Math.max(0, (dur - t) / 0.6)); let v = 0; for (const m of ms) v += Math.sin(TAU * hz(m) * t) + 0.5 * Math.sin(TAU * hz(m) * 1.003 * t + 1); return 0.018 * e * v; };

  const prog = ['Dm9', 'Gm9', 'Bbmaj7', 'A7sus', 'Dm9', 'Dadd9'];
  // mở đầu (nhịp lấy đà): pad + một nốt piano
  add(0, pad(CH.Dm9.slice(0, 3), t0 + bar + 0.3), t0 + bar + 0.3);
  add(0.05, ep(69, 0.08, 1.2), 2.2, 0.2);
  for (let b = 0; b < prog.length; b++) {
    const tb = t0 + (b + 1) * bar; if (tb > total) break;
    const name = prog[b], c = CH[name], last = b === prog.length - 1 || tb + bar > total;
    add(tb, pad(c.slice(0, 3).map(m => m - 12 * (m > 55)), bar + 0.4), bar + 0.4);
    // piano: hợp âm rải nhẹ ở phách 1, nhắc lại trên phách "&" của 2 (swing)
    c.forEach((m, k) => add(tb + k * 0.018, ep(m, 0.06, beat * 1.6, (k % 2 ? 1 : -1) * 0.0008), 3, (k - 2) * 0.22));
    if (!last) c.slice(2).forEach((m, k) => add(tb + beat * 1.66 + k * 0.012, ep(m, 0.04, beat * 0.9), 2, 0.3 - k * 0.2));
    if (name === 'A7sus') CH.A7.slice(1).forEach((m, k) => add(tb + beat * 2 + k * 0.015, ep(m, 0.05, beat * 1.6), 2.4, (k - 1) * 0.2));
    // contrabass
    const [r, fi] = BASS[name];
    add(tb, bass(r, 0.32), 1.6);
    if (!last) { add(tb + beat * 2, bass(fi, 0.24), 1.2); add(tb + beat * 3.66, bass(r + 12, 0.12), 0.6); }
    // chổi trống: quẹt dài phách 2 và 4, chạm nhẹ trên "&" (swing 2/3)
    if (b >= 1 && !last) for (let q = 0; q < 4; q++) {
      if (q % 2) add(tb + q * beat, brush(0.05, 0.32), 0.5, -0.3);
      add(tb + q * beat + beat * 0.66, brush(0.022, 0.09), 0.2, 0.35);
    }
    if (last) { add(tb, ep(81, 0.05, 2.5), 3, 0.4); add(tb + beat, ep(86, 0.035, 2.5), 3, -0.3); }
  }
  // xuất WAV 16-bit
  let pk = 0; for (let i = 0; i < N; i++) pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i]));
  const g = 0.7 / (pk || 1), buf = Buffer.alloc(44 + N * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22);
  buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
  for (let i = 0; i < N; i++) { buf.writeInt16LE(Math.round(Math.tanh(L[i] * g) * 32000), 44 + i * 4); buf.writeInt16LE(Math.round(Math.tanh(R[i] * g) * 32000), 46 + i * 4); }
  fs.writeFileSync(file, buf);
  return { bar, beat, t0 };
}
