#!/usr/bin/env python3
"""Nhạc nền lounge chậm cho phim mẫu fine dining — tự tổng hợp bằng numpy, không dùng mẫu âm thanh ngoài (toàn quyền sử dụng).

  python3 tools/realcut/fine-dining-music.py <ra.wav> <độ dài giây> <điểm cắt, cách nhau dấu phẩy>

Mỗi điểm cắt hình là một lần đổi hợp âm: piano điện (FM) đánh hợp âm, bass tròn, pad nền chuyển hòa âm.
Giữa hai điểm cắt có nhịp chổi (brush) nhẹ chia đều; chuông celesta điểm vài nốt giai điệu. Vang phòng bằng convolution.
Fade và chuẩn hóa độ to làm ở fine-dining.mjs (ffmpeg loudnorm). Cùng hạt giống -> cùng kết quả.
"""
import sys, wave, numpy as np

SR = 48000
out, L, cuts = sys.argv[1], float(sys.argv[2]), [float(c) for c in sys.argv[3].split(',')]
N = int(SR * (L + 0.5))
t = np.arange(N) / SR
rng = np.random.default_rng(1618)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# Rê thứ: Dm9 → B♭maj7 → Gm9 → E♭maj7 → A7sus4 → Dm(add9) (mỗi đoạn hình một hợp âm)
CH = [[50, 57, 60, 64, 65], [46, 53, 57, 60, 62], [43, 50, 53, 57, 58], [39, 46, 50, 55, 58], [45, 52, 55, 59, 62], [38, 50, 57, 64, 65]]
starts = [0.0] + cuts
ends = cuts + [L + 0.5]


def pan(x, p):
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)])


def lp(x, fc):  # lọc thông thấp một cực, chạy trên từng kênh
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


mix = np.zeros((2, N))
# pad: chuyển hợp âm mượt (crossfade 0.424 s) quanh mỗi điểm cắt
for k, (s, e) in enumerate(zip(starts, ends)):
    env = np.clip((t - s + 0.212) / 0.424, 0, 1) * np.clip((e + 0.212 - t) / 0.424, 0, 1)
    env = env * env * (3 - 2 * env)
    for j, m in enumerate(CH[k][1:]):
        for d in (-0.6, 0, 0.6):
            f = mid(m + 12) + d
            ph = rng.uniform(0, 6.28)
            x = np.sin(2 * np.pi * f * t + ph) + 0.12 * np.sin(4 * np.pi * f * t + ph)
            mix += pan(x * env * 0.016 * (1 + 0.25 * np.sin(2 * np.pi * 0.21 * t + j)), (j - 1.5) / 2.5 + d / 2)


def add(at, x, p=0.0, g=1.0):
    i0 = int(at * SR); n = min(len(x), N - i0)
    if n > 0: mix[:, i0:i0 + n] += pan(x[:n] * g, p)


def epiano(f, dur=3.2, vel=1.0):  # piano điện kiểu Rhodes: FM tỉ lệ 1:1, chỉ số điều chế giảm dần
    tt = np.arange(int(dur * SR)) / SR
    idx = 1.6 * vel * np.exp(-tt / 0.35)
    x = np.sin(2 * np.pi * f * tt + idx * np.sin(2 * np.pi * f * tt)) + 0.18 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt / 0.08)
    return x * np.exp(-tt / 1.4) * (1 - np.exp(-tt / 0.004)) * vel


def bass(f, dur=2.6):
    tt = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt / 0.9) * (1 - np.exp(-tt / 0.01))


def bell(f, dur=2.4):
    tt = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt / 0.3)) * np.exp(-tt / 0.8) * (1 - np.exp(-tt / 0.002))


def brush(dur=0.18):
    n = int(dur * SR); x = rng.standard_normal(n)
    x = x - lp(x, 3500)  # chỉ giữ dải cao
    return x * np.exp(-np.arange(n) / SR / 0.045)


for k, s in enumerate(starts):
    c = CH[k]
    add(s, bass(mid(c[0] - 12 if c[0] > 45 else c[0])), 0, 0.30)
    for j, m in enumerate(c[1:]):  # rải hợp âm rất nhẹ (strum 26 ms)
        add(s + 0.026 * j, epiano(mid(m), vel=0.85), (j - 1.5) / 3, 0.055)
    # nhịp chổi giữa hai điểm cắt: chia đều theo phách ~0.55 s, phách lẻ nhỏ hơn
    seg = ends[k] - s; nb = max(2, round(seg / 0.5485)); bp = seg / nb
    for b in range(1, nb * 2):
        add(s + b * bp / 2, brush(), 0.35 if b % 2 else -0.2, 0.05 if b % 2 == 0 else 0.022)
    # giai điệu celesta: hai nốt trên mỗi đoạn, lấy từ hợp âm (quãng tám trên)
    if k < len(cuts):
        add(s + bp * 1.0, bell(mid(c[3] + 12)), -0.4, 0.05)
        add(s + bp * 1.5, bell(mid(c[4] + 12)), 0.4, 0.04)

# vang phòng: IR nhiễu giảm dần 2.6 s, lọc thấp, trộn 30%
irn = int(2.6 * SR); tir = np.arange(irn) / SR
wet = np.zeros_like(mix)
for ch in range(2):
    ir = rng.standard_normal(irn) * np.exp(-tir / 0.55); ir = lp(ir, 3000); ir /= np.sqrt((ir ** 2).sum())
    n2 = 1 << int(np.ceil(np.log2(N + irn)))
    wet[ch] = np.fft.irfft(np.fft.rfft(mix[ch], n2) * np.fft.rfft(ir, n2), n2)[:N]
y = 0.78 * mix + 0.3 * wet
y = y[:, :int(L * SR)]
y /= np.abs(y).max() / 0.7
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y.T * 32767).astype('<i2').tobytes())
print('music', out, round(L, 3), 's')
