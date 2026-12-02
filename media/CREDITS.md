# Nguồn cảnh quay — phim mẫu "realcut"

Các phim dưới đây dựng từ cảnh quay **thật** (không có cảnh CG/AI) tải từ Pexels, giấy phép Pexels
(https://www.pexels.com/license/): dùng thương mại và chỉnh sửa được, không bắt buộc ghi công. Ghi lại để tra nguồn.
Phim không dùng tên thương hiệu: chữ trong khung hình là CONCEPT + ngành (đổi ngày 02/12; bản dựng lại tải lại nguồn theo mã Pexels bên dưới).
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
| video-ao-cuoi | [8776998](https://www.pexels.com/video/8776998/) · [8775893](https://www.pexels.com/video/8775893/) · [8462340](https://www.pexels.com/video/8462340/) · [5104031](https://www.pexels.com/video/5104031/) | 2160×3840 / 3840×2160 / 4096×2160 (5104031: 1440×2560) | Pavel Danilyuk (8776998, 8775893), MART PRODUCTION (8462340), Gustavo Fring (5104031) |
| video-spa (thêm 2026-12-02) | [6629946](https://www.pexels.com/video/6629946/) · [6768508](https://www.pexels.com/video/6768508/) · [6629947](https://www.pexels.com/video/6629947/) · [6811826](https://www.pexels.com/video/6811826/) | 4096×2160 (cắt dọc 9:16) | Kaboompics (6629946, 6629947), Katrin Bolovtsova (6768508), cộng tác viên Pexels (6811826) |
| video-golf | [4475017](https://www.pexels.com/video/4475017/) · [8065880](https://www.pexels.com/video/8065880/) · [6573525](https://www.pexels.com/video/6573525/) · [7901676](https://www.pexels.com/video/7901676/) | 3840×2160 (6573525: 1920×1080, bản lớn nhất Pexels có) | cộng tác viên Pexels (6573525: Kindel Media) |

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
| sm-video-ao-cuoi | Tự tổng hợp bằng code (`tools/realcut/music-ao-cuoi.py`, piano + dây, không dùng mẫu âm thanh ngoài) — của Dream Labs, dùng thương mại tự do |
| sm-video-spa | Dream Labs tự tổng hợp bằng code (`tools/music/gen.py`, bản "am": drone 432 Hz + bát hát), toàn quyền dùng thương mại, không dùng mẫu âm thanh ngoài; đoạn từ 0,4 s để tiếng bát hát rơi đúng nhịp cắt |
| sm-video-golf | Tự tổng hợp bằng code (numpy, hàm của `tools/music/gen.py`): pad ấm Fa trưởng 7 + đàn điện rải hợp âm, bát hát trầm đúng mỗi điểm chuyển cảnh. Dream Labs giữ toàn quyền, không dùng mẫu âm thanh ngoài. Dựng trong phiên cloud bằng libx264/libx265 (master 4K HEVC lưu ngoài repo) |

## video-du-thuyen (thêm 2026-12-02)

Cảnh quay thật từ Pexels, giấy phép Pexels (https://www.pexels.com/license/), tải bản 4K từ CDN videos.pexels.com. Phim không đặt tên hãng: chỉ ghi "Concept · Du thuyền". Không có logo, tên hãng hay người nhìn thẳng ống kính trong khung.

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-du-thuyen | [2711239](https://www.pexels.com/video/2711239/) (flycam du thuyền rẽ sóng) · [16067627](https://www.pexels.com/video/16067627/) (boong tàu) · [5668626](https://www.pexels.com/video/5668626/) (vịnh lúc chiều) · [5664596](https://www.pexels.com/video/5664596/) (du thuyền lúc hoàng hôn) · [8530513](https://www.pexels.com/video/8530513/) (nâng ly) | 3840×2160 (5668626: 4096×2160) | cộng tác viên Pexels |

Nhạc nền sm-video-du-thuyen: tự tổng hợp bằng code (pad hợp âm Rê trưởng, rhodes rải nốt 109 BPM, bass trầm, điểm nhấn đúng nhát cắt), không dùng mẫu âm thanh của bên thứ ba, Dream Labs giữ toàn quyền. Fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.

## video-whisky (thêm 2026-12-02)

Cảnh quay thật từ Pexels (giấy phép Pexels, dùng thương mại miễn phí, không cần ghi công). Không có logo/tên hãng trong khung, không ai nhìn thẳng ống kính.
Dựng lại: tải nguồn về `<RC_BASE>/src/<mã>.mp4` rồi `RC_BASE=<thư mục> node tools/realcut/whisky.mjs` (libx264/libx265, không cần GPU).

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-whisky | [6769786](https://www.pexels.com/video/6769786/) (rót rượu) · [5537824](https://www.pexels.com/video/5537824/) (thùng gỗ sồi) · [9210108](https://www.pexels.com/video/9210108/) (bình pha lê, cottonbro studio) · [6270171](https://www.pexels.com/video/6270171/) (cận ly) · [7122120](https://www.pexels.com/video/7122120/) (khói trên nền đen) | 3840×2160 / 2160×4096 / 4096×2160 (6270171: 1440×2732) | cộng tác viên Pexels |

Nhạc nền sm-video-whisky: tự tổng hợp bằng code (`tools/realcut/whisky-music.mjs` — piano điện, contrabass, chổi trống, pad; lounge jazz chậm cung Rê thứ),
không dùng bản ghi hay mẫu âm thanh của bên thứ ba → Dream Labs giữ toàn quyền, dùng thương mại tự do. Ô nhịp khớp điểm cắt cảnh; fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.


## video-resort-bien (thêm 2026-12-02, dựng ở phiên cloud)

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-resort-bien | [4387815](https://www.pexels.com/video/4387815/) (flycam bờ biển, Tom Fisk) · [4022224](https://www.pexels.com/video/4022224/) (resort hồ bơi vô cực, Shiyaz) · [10975123](https://www.pexels.com/video/10975123/) (villa có hồ) · [1893746](https://www.pexels.com/video/1893746/) (sóng vỗ bờ) · [9717139](https://www.pexels.com/video/9717139/) (hoàng hôn, Taryn Elliott) | 3840×2160 | cộng tác viên Pexels |

Giấy phép Pexels (https://www.pexels.com/license/). Không có logo/tên hãng thật hay người nhìn thẳng ống kính trong khung.
Thương hiệu trong phim chỉ ghi "Concept · Resort biển" (không đặt tên hãng). Chưa có clip ly cocktail 4K ngang phù hợp trên Pexels nên cảnh cuối là hoàng hôn trên biển.

Nhạc nền: **tự tổng hợp bằng code** (`tools/realcut/music-resort-bien.mjs`: pad hợp âm, piano rải, bass, tiếng gió đón chuyển cảnh),
không dùng mẫu âm thanh bên ngoài → thuộc Dream Labs, không cần giấy phép. Hợp âm đổi đúng điểm cắt; fade vào 0,262 s, ra 1,11 s, chuẩn hóa -16 LUFS.
Dựng lại: `node tools/realcut/music-resort-bien.mjs x.wav` → `ffmpeg -i x.wav -t 14.206 -af "afade=t=in:d=0.262,afade=t=out:st=13.096:d=1.11,loudnorm=I=-16:TP=-1.5" -c:a aac $RC_BASE/music/resort-bien.m4a`, rồi `overlays.mjs` + `cut.mjs video-resort-bien` (máy không NVIDIA: `RC_CPU=1`).

## video-fine-dining (thêm 2026-12-02)

Cảnh quay thật từ Pexels (giấy phép Pexels, dùng thương mại miễn phí, không cần ghi công). Không có logo/tên hãng trong khung, không ai nhìn thẳng ống kính.
Dựng lại: tải nguồn về `<RC_BASE>/src/<mã>.mp4` rồi `RC_BASE=<thư mục> RC_CPU=1 node tools/realcut/fine-dining.mjs` (bỏ `RC_CPU` nếu có GPU NVIDIA).

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-fine-dining | [39498949](https://www.pexels.com/video/39498949/) (bếp trưởng bày món bằng nhíp, Oğuzhan Kara) · [34129124](https://www.pexels.com/video/34129124/) (flambé, Evgenij Mikhailov) · [34174981](https://www.pexels.com/video/34174981/) (rót vang đỏ, Evgenij Mikhailov) · [6839675](https://www.pexels.com/video/6839675/) (bàn ăn ánh nến, cottonbro studio) | 3840×2160 / 2160×3840 (6839675: 2160×4096) | như cột mã |

Nhạc nền sm-video-fine-dining: tự tổng hợp bằng code (`tools/realcut/fine-dining-music.py` — piano điện FM, bass tròn, chổi trống, celesta, pad; lounge chậm cung Rê thứ),
không dùng bản ghi hay mẫu âm thanh của bên thứ ba → Dream Labs giữ toàn quyền, dùng thương mại tự do. Mỗi điểm cắt cảnh là một lần đổi hợp âm; fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.

## video-noi-that — Concept Nội thất cao cấp · Nắng Chiều (thêm 2026-12-02)

Cảnh quay thật từ Pexels, giấy phép Pexels (https://www.pexels.com/license/), bản 4K tải thẳng từ videos.pexels.com. Không có logo, chữ hãng hay người trong khung. Không đặt tên thương hiệu: phim chỉ ghi "Concept · Nội thất cao cấp".

| Cảnh | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| Phòng khách villa ngập nắng (mở phim) | [5744424](https://www.pexels.com/video/modern-house-interior-5744424/) | 3840×2160 | cộng tác viên Pexels |
| Đèn chùm | [5900940](https://www.pexels.com/video/a-beautiful-modern-chandelier-5900940/) | 3840×2160 | Curtis Adams |
| Phòng khách, ghế da | [7578546](https://www.pexels.com/video/video-of-a-house-interior-7578546/) | 3840×2160 | cộng tác viên Pexels |
| Phòng tắm đá marble | [7578550](https://www.pexels.com/video/luxurious-bedroom-and-bathroom-7578550/) | 3840×2160 | cộng tác viên Pexels |

Nhạc nền: "Nắng Chiều", piano lounge tự tổng hợp bằng code (numpy, không dùng mẫu âm thanh ngoài) — Dream Labs toàn quyền sử dụng. Ô nhịp khớp điểm cắt cảnh; fade vào 0,262 s, fade ra 1,11 s, chuẩn hóa -16 LUFS.

## video-xe-sang (thêm 2026-12-02)

Cảnh quay thật từ Pexels, giấy phép Pexels (dùng thương mại, chỉnh sửa được). Đã xử lý trước khi dựng: speed ramp (4062948, 13643106),
làm mờ biển hiệu quán ở nền (13643105), cắt khung chỉ lấy thân xe để không lộ huy hiệu hãng (9129105). Không có biển số đọc được.

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-xe-sang | [4062948](https://www.pexels.com/video/4062948/) · [5419070](https://www.pexels.com/video/5419070/) · [13643106](https://www.pexels.com/video/13643106/) · [13643105](https://www.pexels.com/video/13643105/) · [9129105](https://www.pexels.com/video/9129105/) | 3840×2160 (9129105: 4096×2160) | cộng tác viên Pexels |

Nhạc nền: tự tổng hợp bằng code (Python/numpy: pad Rê thứ, sub-bass, whoosh và boom đúng điểm cắt cảnh, chuông thẻ kết), do Dream Labs làm,
không dùng mẫu âm thanh của bên thứ ba — toàn quyền dùng thương mại. Fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.
Bản dựng trên máy cloud: libx264/libx265 thay NVENC; master 4K không lưu trong repo.

## video-tra (thêm 2026-12-02, phiên cloud)

| Phim | Mã Pexels — link | Độ phân giải nguồn | Tác giả |
|---|---|---|---|
| video-tra | [8295360](https://www.pexels.com/video/8295360/) · [8296123](https://www.pexels.com/video/8296123/) · [8298059](https://www.pexels.com/video/8298059/) · [8296117](https://www.pexels.com/video/8296117/) (cùng một buổi quay) | 2160×3840, cắt vuông 1:1 | Anna Pou (Pexels) |

Giấy phép Pexels. Thương hiệu trong phim chỉ ghi "Concept · Trà cao cấp". Dựng: `RC_BASE=<thư mục> node tools/realcut/tra.mjs` (ffmpeg CPU), master 4K lưu ngoài repo.
Nhạc nền sm-video-tra: tự tổng hợp bằng code trong `tools/realcut/tra.mjs` (pad Rê trưởng + gảy dây ngũ cung, nhấn đúng điểm cắt), không dùng mẫu âm thanh bên ngoài, Dream Labs giữ toàn quyền. Fade 0,262 s vào / 1,11 s ra, chuẩn hóa -16 LUFS.
