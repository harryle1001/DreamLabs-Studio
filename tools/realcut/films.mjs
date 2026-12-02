/* Phim mẫu "cảnh quay thật" (Pexels) dựng theo phong cách Dream Labs bằng ffmpeg.
   Mỗi phim: danh sách cảnh { id: mã video Pexels, ss: giây bắt đầu, d: thời lượng, mv: chuyển động máy, cx/cy: tâm khung cắt (0–1),
   cap: chữ trên cảnh }. Cảnh đầu mang thẻ tiêu đề, cuối phim có thẻ kết. Thời lượng theo φ: 4.236 / 2.618, chuyển cảnh 0.424 s.
   Không dùng tên thương hiệu: chữ trên phim là CONCEPT + ngành (phim mới: brand 'Concept', line = ngành; phim cũ: brand = ngành, line = tên sản phẩm).
   zm: phóng sẵn trước khi cắt khung (cận chi tiết); ramp: speed ramp nhanh → chậm (giây nguồn chạy nhanh trước khi chậm lại). Nguồn + tác giả: media/CREDITS.md. */
export const PHI = 1.61803;
export const T = 4.236, S = 2.618, X = 0.424;

export const FILMS = {
  'motion-ophelise': {
    W: 1920, H: 1080, brand: 'Trang sức', line: 'Haute Joaillerie',
    title: { eyebrow: 'Concept · Trang sức', name: 'Haute Joaillerie', sub: 'Ánh sáng, giữ lại trong vàng.' },
    end: { name: 'Concept', sub: 'Trang sức · Chế tác tay' },
    shots: [
      { id: 6262754, ss: 6, d: T, mv: 'in' },
      { id: 6263486, ss: 4, d: S, mv: 'right', cap: ['01 — Chế tác', 'Từng đường giũa bằng tay.'] },
      { id: 6262753, ss: 1.8, d: S, mv: 'in', cap: ['02 — Ánh đá', 'Viên đá bắt nắng cuối chiều.'] },
      { id: 6263491, ss: 5, d: S, mv: 'out', cap: ['03 — Hoàn thiện', 'Lam ngọc, viền kim cương.'] },
      { id: 6761622, ss: 0.9, d: S, mv: 'in', cap: ['04 — Trao tay', 'Cho một lời hứa dài lâu.'] },
    ],
  },
  'motion-clemora': {
    W: 1080, H: 1920, brand: 'Túi xách', line: 'Petit Sac',
    title: { eyebrow: 'Concept · Túi xách', name: 'Petit Sac', sub: 'Bộ sưu tập Thu.' },
    end: { name: 'Concept', sub: 'Túi xách · Mở bán 12 · 12' }, cover: { t: 5.4, y: 0.6 },
    shots: [
      { id: 8798366, ss: 3, d: T, mv: 'in', cy: 0.5 },
      { id: 8798371, ss: 2, d: S, mv: 'in', cap: ['Da bê thuộc thảo mộc', 'Mềm từ lần chạm đầu.'] },
      { id: 8798286, ss: 6, d: S, mv: 'out', cap: ['Quai thắt nút', 'Cầm tay hay đeo chéo.'] },
      { id: 8798094, ss: 10, d: S, mv: 'in', cap: ['Màu đất nung', 'Nhỏ vừa đủ cho một ngày.'] },
    ],
  },
  'motion-hienmoc': {
    W: 1920, H: 1080, brand: 'Nội thất', line: 'Residences',
    title: { eyebrow: 'Concept · Nội thất', name: 'Residences', sub: 'Nhà của nắng và gỗ.' },
    end: { name: 'Concept', sub: 'Nội thất · Nhà mẫu mở cửa cuối tuần' },
    shots: [
      { id: 40807450, ss: 0.4, d: T, mv: 'in' },
      { id: 40807458, ss: 0.8, d: T, mv: 'out', cap: ['01 — Phòng khách', 'Trần cao, nắng vào cả ngày.'] },
      { id: 38413576, ss: 1.4, d: T, mv: 'in', cy: 0.56, cap: ['02 — Cầu thang', 'Tường đá chẻ, lan can gỗ.'] },
    ],
  },
  'motion-lyseve': {
    W: 1920, H: 1080, brand: 'Mỹ phẩm', line: 'Crème de Nuit',
    title: { eyebrow: 'Concept · Mỹ phẩm', name: 'Crème de Nuit', sub: 'Dưỡng ẩm ban đêm.' },
    end: { name: 'Concept', sub: 'Mỹ phẩm · Dưỡng ẩm ban đêm · 50 ml' },
    shots: [
      { id: 12326425, ss: 3, d: T, mv: 'in', cx: 0.3 },
      { id: 8141586, ss: 0.3, d: S, mv: 'in', cap: ['01 — Kết cấu', 'Mỏng như lụa, thấm thật nhanh.'] },
      { id: 6812954, ss: 2, d: S, mv: 'out', cap: ['02 — Nghi thức', 'Một phút trước khi ngủ.'] },
      { id: 7505441, ss: 2, d: S, mv: 'in', cap: ['03 — Sáng mai', 'Da dịu lại sau một ngày dài.'] },
    ],
  },
  'video-suongmoc': {
    W: 1080, H: 1920, brand: 'Cà phê', line: 'Pha tay',
    title: { eyebrow: 'Concept · Cà phê', name: 'Pha tay', sub: 'Chậm lại một tách.' },
    end: { name: 'Concept', sub: 'Cà phê · Mở cửa 6:30 mỗi sáng' }, cover: { t: 7.2, y: 0.4 },
    shots: [
      { id: 7930824, ss: 3, d: T, mv: 'in' },
      { id: 40047525, ss: 1.5, d: S, mv: 'in', cap: ['06:30 — Rót vòng đầu', 'Nước 92 độ, rót thật chậm.'] },
      { id: 15033362, ss: 2, d: S, mv: 'out', cap: ['06:34 — Chờ', 'Bốn phút cho một tách.'] },
      { id: 4794521, ss: 2, d: S, mv: 'in', cx: 0.4, cap: ['06:38 — Mời', 'Hạt rang mộc, pha tay mỗi sáng.'] },
    ],
  },
  'video-hienlam': {
    W: 1920, H: 1080, brand: 'Nghỉ dưỡng', line: 'Retreat',
    title: { eyebrow: 'Concept · Nghỉ dưỡng', name: 'Retreat', sub: 'Nơi buổi chiều đi chậm.' },
    end: { name: 'Concept', sub: 'Nghỉ dưỡng · Đặt phòng mùa khô từ hôm nay' },
    shots: [
      { id: 30093012, ss: 4, d: T, mv: 'in' },
      { id: 29897831, ss: 2, d: S, mv: 'right', cap: ['Hồ bơi', 'Giữa vườn dừa, sát biển.'] },
      { id: 31030570, ss: 4, d: S, mv: 'in', cy: 0.62, cap: ['Bình minh', 'Mặt hồ yên như gương.'] },
      { id: 34639660, ss: 1, d: S, mv: 'out', cap: ['Hoàng hôn', 'Một ly lạnh, một ghế dài.'] },
    ],
  },
  'video-merandis': {
    W: 1920, H: 1080, brand: 'Rượu vang', line: 'Cuvée 09',
    title: { eyebrow: 'Concept · Rượu vang', name: 'Cuvée 09', sub: 'Vang đỏ, ủ chậm.' },
    end: { name: 'Concept', sub: 'Rượu vang · Thử rượu tối thứ Sáu' },
    shots: [
      { id: 7102288, ss: 2, d: T, mv: 'in' },
      { id: 20243314, ss: 10, d: S, mv: 'in', cap: ['Rót', 'Chậm, để rượu kịp thở.'] },
      { id: 19826636, ss: 4, d: S, mv: 'out', cap: ['Màu', 'Đỏ hồng ngọc, sâu và trong.'] },
      { id: 10163756, ss: 1.5, d: S, mv: 'in', cap: ['Hương', 'Anh đào chín, gỗ sồi, chút tiêu.'] },
    ],
  },
  'video-ao-cuoi': {
    W: 1080, H: 1920, brand: 'Concept', line: 'Váy cưới cao cấp', music: 'ao-cuoi',
    title: { eyebrow: 'Bộ sưu tập Thu Đông', name: 'Voan & Ren', sub: 'Ren thêu tay, voan lụa mỏng.' },
    end: { name: 'Voan & Ren', sub: 'Thử váy theo lịch hẹn riêng' }, cover: { t: 2.2, y: 0.3 },
    shots: [
      { id: 8776998, ss: 1, d: T, mv: 'in' },
      { id: 8775893, ss: 2, d: S, mv: 'in', zm: 1.236, cx: 0.042, cy: 0.6, cap: ['01 — Ren thêu tay', 'Từng cánh hoa ren đính trên lụa.'] },
      { id: 8462340, ss: 6, d: S, mv: 'out', zm: 1.236, cx: 0.41, cy: 0.2, ramp: 0.8, cap: ['02 — Voan bay', 'Lớp voan bồng theo từng vòng xoay.'] },
      { id: 5104031, ss: 6.4, d: S, mv: 'in', cap: ['03 — Nhẫn cưới', 'Cho một lời hẹn trọn đời.'] },
    ],
  },
  'video-resort-bien': { // không đặt tên hãng: chỉ "Concept · Resort biển"
    W: 1920, H: 1080, brand: 'Concept', line: 'Resort biển', music: 'resort-bien',
    title: { eyebrow: 'Concept · Resort biển', name: 'Sáng trên biển', sub: 'Một ngày bắt đầu từ mặt nước.' },
    end: { name: 'Resort biển', sub: 'Concept · Đặt phòng mùa nắng' },
    shots: [
      { id: 4387815, ss: 1, d: T, mv: 'in', rampK: [1.618, 2.618] },
      { id: 4022224, ss: 26, d: S, mv: 'in', cap: ['01 — Hồ bơi vô cực', 'Mặt nước tràn ra phía biển.'] },
      { id: 10975123, ss: 6, d: S, mv: 'out', cap: ['02 — Villa', 'Hồ riêng giữa vườn nhiệt đới.'] },
      { id: 1893746, ss: 9, d: 1.618, mv: 'in', rampK: [2.618, 1.618] },
      { id: 9717139, ss: 3, d: S, mv: 'in', cap: ['03 — Hoàng hôn', 'Ngắm nắng tắt bên mép sóng.'] },
    ],
  },
  'video-spa': {
    W: 1080, H: 1920, brand: 'Concept', line: 'Spa & wellness',
    title: { eyebrow: 'Concept · Spa & wellness', name: 'Hơi ấm của đá', sub: 'Một giờ cho riêng mình.' },
    end: { name: 'Hơi ấm của đá', sub: 'Concept · Spa & wellness' }, cover: { t: 2.6, y: 0.5 },
    shots: [
      { id: 6629946, ss: 1.5, d: T, mv: 'in', cx: 0.25 },
      { id: 6768508, ss: 2.4, d: S, mv: 'in', cx: 0.62, cap: ['Tinh dầu', 'Vài giọt thôi, hương dịu lan dần.'] },
      { id: 6629947, ss: 0.6, d: S, mv: 'out', ramp: 0.618, cap: ['Đá nóng', 'Hơi ấm thấm sâu, cơ chùng xuống.'] },
      { id: 6811826, ss: 3, d: S, mv: 'in', cx: 0.42, cap: ['Nước & nến', 'Thả lỏng theo từng nhịp thở.'] },
    ],
  },
  'video-xe-sang': {
    W: 1920, H: 1080, brand: 'Concept', line: 'Xe sang',
    title: { eyebrow: 'Concept · Xe sang', name: 'Lướt đêm', sub: 'Êm như lụa, sáng như phố đêm.' },
    end: { name: 'Lướt đêm', sub: 'Concept · Xe sang · Lái thử tối thứ Bảy' },
    shots: [ // nguồn đã qua bước chuẩn bị: speed ramp (4062948, 13643106), làm mờ biển hiệu (13643105) và huy hiệu (9129105)
      { id: 4062948, ss: 0, d: T, mv: 'in' },
      { id: 5419070, ss: 4, d: S, mv: 'in', cx: 0.4, cap: ['01 — Đèn pha', 'Một vệt sáng rạch màn đêm.'] },
      { id: 13643106, ss: 0, d: 1.618, mv: 'right' },
      { id: 13643105, ss: 1.5, d: 1.618, mv: 'in' },
      { id: 9129105, ss: 0.2, d: S, mv: 'out', cap: ['02 — Thân xe', 'Phố đêm in trên lớp sơn đen.'] },
    ],
  },
};
