# Nguồn cảnh quay — phim mẫu "realcut"

Các phim dưới đây dựng từ cảnh quay **thật** (không có cảnh CG/AI) tải từ Pexels, giấy phép Pexels
(https://www.pexels.com/license/): dùng thương mại và chỉnh sửa được, không bắt buộc ghi công. Ghi lại để tra nguồn.
Tên thương hiệu trong phim (Ophélise, Clémora, Hiên Mộc, Lysève, Sương Mộc, Hiên Lam, Clos Mérandis) là concept do Dream Labs đặt.
Không clip nào có logo hay tên hãng thật trong khung hình (đã loại các clip đồng hồ có logo hãng).

Tác giả: trang video Pexels chặn truy cập tự động (Cloudflare) trong phiên dựng nên ghi "cộng tác viên Pexels" kèm mã clip;
mở link để xem tên tác giả. Bản gốc lưu ở `D:\ai-cache\dreamlabs-video\src\<mã>.mp4`, master 4K ở `D:\ai-cache\dreamlabs-video\out\`.
Dựng lại: `node tools/realcut/overlays.mjs` rồi `node tools/realcut/cut.mjs [tên-phim]`.

| Phim (media/sm-….mp4) | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| motion-ophelise | [6262754](https://www.pexels.com/video/6262754/) · [6263486](https://www.pexels.com/video/6263486/) · [6262753](https://www.pexels.com/video/6262753/) · [6263491](https://www.pexels.com/video/6263491/) · [6761622](https://www.pexels.com/video/6761622/) | 3840×2160 (6263491: 2560×1440) | cộng tác viên Pexels |
| motion-clemora | [8798366](https://www.pexels.com/video/8798366/) · [8798371](https://www.pexels.com/video/8798371/) · [8798286](https://www.pexels.com/video/8798286/) · [8798094](https://www.pexels.com/video/8798094/) | 2160×4096 / 1440×2732 | cộng tác viên Pexels |
| motion-hienmoc | [40807450](https://www.pexels.com/video/40807450/) · [40807458](https://www.pexels.com/video/40807458/) · [38413576](https://www.pexels.com/video/38413576/) | 3840×2160 / 2160×3840 | cộng tác viên Pexels |
| motion-lyseve | [12326425](https://www.pexels.com/video/12326425/) · [8141586](https://www.pexels.com/video/8141586/) · [6812954](https://www.pexels.com/video/6812954/) · [7505441](https://www.pexels.com/video/7505441/) | 3840×2160 / 4096×2160 / 4096×1974 / 2560×1440 | cộng tác viên Pexels |
| video-suongmoc | [7930824](https://www.pexels.com/video/7930824/) · [40047525](https://www.pexels.com/video/40047525/) · [15033362](https://www.pexels.com/video/15033362/) · [4794521](https://www.pexels.com/video/4794521/) | 2160×3840 (4794521: 2732×1440, cắt dọc) | cộng tác viên Pexels |
| video-hienlam | [30093012](https://www.pexels.com/video/30093012/) · [29897831](https://www.pexels.com/video/29897831/) · [31030570](https://www.pexels.com/video/31030570/) · [34639660](https://www.pexels.com/video/34639660/) | 3840×2160 (31030570: 2160×3840, cắt ngang) | cộng tác viên Pexels |
| video-merandis | [7102288](https://www.pexels.com/video/7102288/) · [20243314](https://www.pexels.com/video/20243314/) · [19826636](https://www.pexels.com/video/19826636/) · [10163756](https://www.pexels.com/video/10163756/) | 3840×2160 (7102288, 19826636: 1920×1080) | cộng tác viên Pexels |

Các phim mẫu khác (orvele, valmere, calvente, navelia, lamky, belmora, nere, halden, vandinh, serac): nguồn ở `tools/reel3/CREDITS.md`.

## Nhạc nền (thêm 2026-11-30)

Nhạc từ thư viện nhạc miễn phí bản quyền của HeyGen (Astral Generated Music), dùng qua tài khoản HyperFrames. Đã cắt theo độ dài clip, fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.

| Video | Bản nhạc |
|---|---|
| sm-motion-ophelise | Astral Generated Music: df9d4a8f (elegant minimal piano) |
| sm-motion-clemora | Astral Generated Music: 88ceb18d (minimal chic fashion ambient) |
| sm-motion-hienmoc | Astral Generated Music: 5842dac9 (calm light ambient) |
| sm-motion-lyseve | Astral Generated Music: 351644da (botanical cosmetics ambient) |
| sm-video-suongmoc | Astral Generated Music: b1220701 (acoustic lo-fi café) |
| sm-video-hienlam | Astral Generated Music: 4decfd93 (relaxing tropical chill) |
| sm-video-merandis | Astral Generated Music: 7fac4336 (elegant lounge jazz) |
