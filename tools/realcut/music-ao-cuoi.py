"""Nhạc nền tự tổng hợp cho phim realcut video-ao-cuoi (piano + dây + bass, D trưởng, chậm).
Hợp âm đổi đúng điểm giữa mỗi lần chuyển cảnh của phim (13,012 s). Không dùng mẫu âm thanh nào: toàn bộ sinh bằng numpy.
python3 tools/realcut/music-ao-cuoi.py <out.wav>   → rồi ffmpeg fade 0,262 / 1,11 s + loudnorm -16 LUFS (xem media/CREDITS.md)."""
import sys, wave, numpy as np
SR = 48000
T, S, X = 4.236, 2.618, 0.424
cuts = []; t = 0
for d in [T, S, S, S]:
    t += d - X; cuts.append(t + X / 2)
total = T + 4 * S - 4 * X
edges = [0] + cuts + [total]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# Dmaj9 | Bm11 | Gmaj7 | A6sus | Dmaj9 (kết)
chords = [[50, 57, 62, 66, 69, 76], [47, 54, 62, 64, 66, 73], [43, 55, 59, 62, 66, 71], [45, 52, 57, 59, 62, 66], [50, 57, 62, 66, 69, 76]]
arps = [[62, 66, 69, 73, 76, 73, 69, 66], [59, 62, 66, 69, 73, 69, 66, 62], [55, 59, 62, 66, 71, 66, 62, 59], [57, 59, 64, 66, 69, 66, 64, 59], [62, 66, 69, 74, 78, 74]]
N = int((total + 3) * SR); L = np.zeros(N); Rr = np.zeros(N)
rng = np.random.default_rng(7)

def piano(f, dur, vel):
    n = int(dur * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k in range(1, 8):
        fk = f * k * (1 + 0.0004 * k * k)
        y += np.sin(2 * np.pi * fk * tt) * vel / k ** 1.6 * np.exp(-tt * (0.9 + 0.7 * k))
    y *= np.minimum(1, tt / 0.004)
    return y

def pad(f, dur, vel):
    n = int(dur * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for det in (-0.12, 0.0, 0.13):
        ff = f * 2 ** (det / 12)
        for k in range(1, 5):
            y += np.sin(2 * np.pi * ff * k * tt + rng.random() * 6.28) / k ** 2
    env = np.minimum(1, tt / 0.686) * np.minimum(1, (dur - tt) / 0.686).clip(0)
    vib = 1 + 0.08 * np.sin(2 * np.pi * 4.8 * tt)
    return y * env * vib * vel / 3

def add(sig, at, pan):
    i = int(at * SR); j = min(N, i + len(sig)); sig = sig[: j - i]
    L[i:j] += sig * (1 - pan) ** 0.5; Rr[i:j] += sig * (1 + pan) ** 0.5

for ci in range(5):
    a, b = edges[ci], edges[ci + 1]; seg = b - a
    for m in chords[ci][1:]:
        add(pad(hz(m), seg + 0.424, 0.05), max(0, a - 0.2), rng.uniform(-0.5, 0.5))
    add(piano(hz(chords[ci][0] - 12), 3.2, 0.32), a, 0)                     # bass
    add(piano(hz(chords[ci][-1] + 12), 2.6, 0.09), a, 0.4)                   # chuông nhẹ ở mỗi lần đổi cảnh
    p = 2.194 / 8; k = 0
    notes = arps[ci]
    while a + k * p < b - 0.05 and (ci < 4 or k < len(notes)):
        v = 0.17 if k % 4 == 0 else 0.11
        add(piano(hz(notes[k % len(notes)]), 2.2, v * (0.9 + 0.2 * rng.random())), a + k * p + rng.uniform(0, 0.008), (k % 2 - 0.5) * 0.5)
        k += 1
# reverb: IR nhiễu tắt dần
def ir(seed):
    r = np.random.default_rng(seed); n = int(2.6 * SR); tt = np.arange(n) / SR
    h = r.standard_normal(n) * np.exp(-tt / 0.55); h[: int(0.012 * SR)] = 0
    return h / np.sqrt((h ** 2).sum())
def conv(x, h):
    n = len(x) + len(h); F = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(h, F), F)[: len(x)]
wl, wr = conv(L, ir(1)), conv(Rr, ir(2))
outL, outR = L + 0.42 * wl, Rr + 0.42 * wr
n = int(total * SR); out = np.stack([outL[:n], outR[:n]], 1)
out /= np.abs(out).max() / 0.7
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('music', round(total, 3), 's, cuts', [round(c, 3) for c in cuts])
