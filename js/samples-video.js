/* Phòng mẫu — Edit Video. Cảnh quay thật từ thư viện Pexels (nguồn ở tools/reel3/CREDITS.md), qua lớp dựng của Dream Labs (tools/reel3/films/video-*.js):
   cắt cảnh theo nhịp, speed ramp, chuyển cảnh, color grading, phụ đề và đồ họa. `before` là cùng khung hình với `poster` ở dạng màu phẳng (log),
   chưa có đồ họa, để khung phòng mẫu làm thanh so sánh trước/sau. Ba phim suongmoc, hienlam, merandis dựng bằng ffmpeg từ cảnh quay 4K (tools/realcut/, nguồn ở media/CREDITS.md). Không dùng tên thương hiệu: mẫu đặt tên "Concept <ngành> — <tên phim>", chữ trong khung hình là CONCEPT + ngành. */
(window.DL_SAMPLES = window.DL_SAMPLES || {}).video = [
  {
    id: 'video-lamky', title: 'Concept Nước hoa — Trầm Sương', industry: 'Nước hoa',
    desc: 'Reels 9:16 giới thiệu nước hoa từ cảnh quay thật, xem không cần bật tiếng: phụ đề động bật từng từ, năm cảnh cắt theo nhịp, speed ramp ở cận cảnh, whip-pan và flash chuyển cảnh, grade teal – cam, thẻ kết có ngày mở bán. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['Reels 9:16', 'Phụ đề động', 'Color grading'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-lamky.webp?v=c2', kind: 'video',
    src: 'media/sm-video-lamky.mp4?v=c2', poster: 'media/sm-video-lamky.webp?v=c2', ratio: '9:16', duration: 8,
    before: 'img/sm-video-lamky-before.webp?v=c2'
  },
  {
    id: 'video-belmora', title: 'Concept Túi xách — Sienna', industry: 'Túi xách',
    desc: 'TVC 16:9 cho túi da, bản cắt 8 giây từ cảnh quay thật ở xưởng: trải da, cắt, khâu chỉ sáp, miết cạnh, cài khóa đồng rồi tới chiếc túi hoàn thiện; lower-third từng công đoạn, whip-pan, tiêu đề hiện từng chữ, khung letterbox, grade ấm kiểu nắng chiều và thẻ CONCEPT kết phim. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['TVC 16:9', 'Chuyển cảnh', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-belmora.webp?v=c2', kind: 'video',
    src: 'media/sm-video-belmora.mp4?v=c2', poster: 'media/sm-video-belmora.webp?v=c2', ratio: '16:9', duration: 8,
    before: 'img/sm-video-belmora-before.webp?v=c2'
  },
  {
    id: 'video-nere', title: 'Concept Giày — Lookbook Thu Đông', industry: 'Giày',
    desc: 'Video lookbook dọc 8 giây từ cảnh quay thật 50 khung/giây: người mẫu đi bốt cao cổ giữa công viên mùa thu, speed ramp nhanh – chậm – nhanh, slow-motion bước chân, cận cảnh, thanh tốc độ chạy theo, khung chữ và thẻ kết. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['Lookbook 9:16', 'Speed ramp', 'Slow-motion'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-nere.webp?v=c2', kind: 'video',
    src: 'media/sm-video-nere.mp4?v=c2', poster: 'media/sm-video-nere.webp?v=c2', ratio: '9:16', duration: 8,
    before: 'img/sm-video-nere-before.webp?v=c2'
  },
  {
    id: 'video-halden', title: 'Concept Đồng hồ — Unboxing', industry: 'Đồng hồ',
    desc: 'Video unboxing vuông 7,5 giây từ cảnh quay thật: hộp gỗ mở nắp với speed ramp chậm dần, đồng hồ lên tay, cận cảnh mặt số và dây da, phụ đề động có ô nhấn từng từ, thanh tiến trình bốn bước, flash theo nhịp và thẻ kết. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['Unboxing 1:1', 'Phụ đề động', 'Speed ramp'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-halden.webp?v=c2', kind: 'video',
    src: 'media/sm-video-halden.mp4?v=c2', poster: 'media/sm-video-halden.webp?v=c2', ratio: '1:1', duration: 7.5,
    before: 'img/sm-video-halden-before.webp?v=c2'
  },
  {
    id: 'video-vandinh', title: 'Concept Bất động sản — Penthouse 68', industry: 'Bất động sản',
    desc: 'Video tour căn hộ 9 giây từ cảnh quay gimbal thật: máy trượt qua bếp mở, phòng khách, bàn tiệc, hiên, phòng ngủ rồi ra tầm nhìn thành phố lúc chạng vạng; whip-pan nối cảnh, lower-third từng khu, thanh hành trình sáu chặng, grade teal – cam. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['Tour bất động sản', 'Lower-third', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-vandinh.webp?v=c2', kind: 'video',
    src: 'media/sm-video-vandinh.mp4?v=c2', poster: 'media/sm-video-vandinh.webp?v=c2', ratio: '16:9', duration: 9,
    before: 'img/sm-video-vandinh-before.webp?v=c2'
  },
  {
    id: 'video-serac', title: 'Concept Rượu & ẩm thực — Đêm ra mắt', industry: 'Rượu & ẩm thực',
    desc: 'Recap sự kiện 8 giây từ cảnh quay thật: bảy nhát cắt theo nhịp, slow-motion khoảnh khắc chạm ly và pháo giấy, flash chuyển cảnh, lower-third theo mốc giờ, khung letterbox, grade xanh – vàng điện ảnh và logo kết. Cảnh quay từ thư viện Pexels; dựng, chỉnh màu và đồ họa do Dream Labs làm.',
    tags: ['Recap sự kiện', 'Cắt theo nhịp', 'Lower-third'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-serac.webp?v=c2', kind: 'video',
    src: 'media/sm-video-serac.mp4?v=c2', poster: 'media/sm-video-serac.webp?v=c2', ratio: '16:9', duration: 8,
    before: 'img/sm-video-serac-before.webp?v=c2'
  },
  {
    id: 'video-suongmoc', title: 'Concept Cà phê — Pha tay', industry: 'Cà phê',
    desc: 'Reels 9:16 cho quán cà phê, 13 giây từ cảnh quay thật: phễu sứ, ấm cổ ngỗng rót vòng đầu, bình Chemex chờ chiết, phễu đỏ rót nước cuối. Cắt theo nhịp, chú thích theo mốc giờ buổi sáng, grade ấm, thẻ kết có giờ mở cửa. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu và chữ do Dream Labs làm.',
    tags: ['Reels 9:16', 'Cắt theo nhịp', 'Color grading'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-suongmoc.webp?v=c2', kind: 'video',
    src: 'media/sm-video-suongmoc.mp4?v=c2', poster: 'media/sm-video-suongmoc.webp?v=c2', ratio: '9:16', duration: 13,
    before: 'img/sm-video-suongmoc-before.webp?v=c2'
  },
  {
    id: 'video-hienlam', title: 'Concept Nghỉ dưỡng — Retreat', industry: 'Du lịch nghỉ dưỡng',
    desc: 'Video giới thiệu khu nghỉ dưỡng 13 giây từ cảnh quay thật: flycam hồ bơi giữa rừng nhiệt đới, hồ bơi dưới hàng dừa, mặt hồ buổi sớm, góc hồ lúc chiều. Máy trượt ngang và đẩy chậm, chú thích từng khoảnh khắc, grade linen ấm thay cho màu gốc gắt, thẻ kết mời đặt phòng. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu và chữ do Dream Labs làm.',
    tags: ['Video nghỉ dưỡng', 'Color grading', 'Flycam'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-hienlam.webp?v=c2', kind: 'video',
    src: 'media/sm-video-hienlam.mp4?v=c2', poster: 'media/sm-video-hienlam.webp?v=c2', ratio: '16:9', duration: 13,
    before: 'img/sm-video-hienlam-before.webp?v=c2'
  },
  {
    id: 'video-merandis', title: 'Concept Rượu vang — Cuvée 09', industry: 'Rượu & ẩm thực',
    desc: 'Video rượu vang 13 giây từ cảnh quay thật trong studio: ly vang dưới đèn ấm, dòng rượu rót trên nền xanh, góc nhìn từ trên xuống, ly đầy trên nền trắng. Bốn nền màu khác nhau được grade về một tông ấm thống nhất, chú thích ba nốt nếm, thẻ kết mời thử rượu. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu và chữ do Dream Labs làm.',
    tags: ['Phim sản phẩm', 'Color grading', 'Đồng bộ màu'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-merandis.webp?v=c2', kind: 'video',
    src: 'media/sm-video-merandis.mp4?v=c2', poster: 'media/sm-video-merandis.webp?v=c2', ratio: '16:9', duration: 13,
    before: 'img/sm-video-merandis-before.webp?v=c2'
  },
  {
    id: 'video-du-thuyen', title: 'Concept Du thuyền — Hoàng hôn trên vịnh', industry: 'Du thuyền',
    desc: 'Phim du thuyền 16:9, 14 giây từ cảnh quay thật 4K: flycam du thuyền trắng rẽ sóng trên vịnh xanh, boong tàu lướt gió, mặt vịnh chuyển hồng lúc chiều, khách nâng ly khi hoàng hôn. Cắt theo nhịp nhạc, máy đẩy và trượt chậm, chú thích từng khoảnh khắc, grade ấm sang trọng, nhạc nền lounge, thẻ kết. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc do Dream Labs làm.',
    tags: ['Video du thuyền', 'Flycam', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-du-thuyen.webp', kind: 'video',
    src: 'media/sm-video-du-thuyen.mp4?v=r1', poster: 'media/sm-video-du-thuyen.webp', ratio: '16:9', duration: 14.2,
    before: 'img/sm-video-du-thuyen-before.webp'
  },
  {
    id: 'video-ao-cuoi', title: 'Concept Váy cưới cao cấp — Voan & Ren', industry: 'Váy cưới cao cấp',
    desc: 'Reels 9:16 cho váy cưới, 13 giây từ cảnh quay 4K thật: cô dâu bước vào lối đi với voan dài, cận ren thêu trên lưng váy, lớp voan bồng xoay chậm nhờ speed ramp, khoảnh khắc trao nhẫn. Grade kem ấm, chú thích từng chi tiết, nhạc piano nhẹ, thẻ kết mời hẹn thử váy. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc do Dream Labs làm.',
    tags: ['Reels 9:16', 'Speed ramp', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-ao-cuoi.webp', kind: 'video',
    src: 'media/sm-video-ao-cuoi.mp4?v=r1', poster: 'media/sm-video-ao-cuoi.webp', ratio: '9:16', duration: 13,
    before: 'img/sm-video-ao-cuoi-before.webp'
  },
  {
    id: 'video-whisky', title: 'Concept Rượu mạnh / whisky — Hổ Phách', industry: 'Rượu mạnh / whisky',
    desc: 'Reels 9:16 cho rượu whisky, 13 giây từ cảnh quay thật: dòng rượu hổ phách rót vào ly pha lê chuyển sang slow-motion, bàn tay trên thùng gỗ sồi, bình pha lê rót chậm, cận ly dưới ánh nến. Speed ramp, cắt đúng phách nhạc lounge, khói mỏng hòa vào khung, grade hổ phách, chú thích ba khoảnh khắc và thẻ kết. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc nền do Dream Labs làm.',
    tags: ['Reels 9:16', 'Speed ramp', 'Color grading'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-whisky.webp', kind: 'video',
    src: 'media/sm-video-whisky.mp4?v=r1', poster: 'media/sm-video-whisky.webp', ratio: '9:16', duration: 13,
    before: 'img/sm-video-whisky-before.webp'
  },
  {
    id: 'video-resort-bien', title: 'Concept Resort biển — Sáng trên biển', industry: 'Du lịch nghỉ dưỡng',
    desc: 'Video resort biển 14 giây từ cảnh quay 4K thật, có nhạc nền: flycam bờ biển lúc rạng đông, hồ bơi vô cực sát bãi cát, villa có hồ riêng giữa vườn nhiệt đới, sóng vỗ bờ, hoàng hôn trên biển. Cắt đúng nhịp nhạc, speed ramp ở cảnh flycam và cảnh sóng, máy đẩy chậm, chú thích từng khoảnh khắc, grade ấm sang trọng, thẻ kết mời đặt phòng. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc do Dream Labs làm.',
    tags: ['Video nghỉ dưỡng', 'Speed ramp', 'Flycam'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-resort-bien.webp', kind: 'video',
    src: 'media/sm-video-resort-bien.mp4?v=r1', poster: 'media/sm-video-resort-bien.webp', ratio: '16:9', duration: 14,
    before: 'img/sm-video-resort-bien-before.webp'
  },
  {
    id: 'video-spa', title: 'Concept Spa & wellness — Hơi ấm của đá', industry: 'Spa & wellness',
    desc: 'Reels 9:16 cho spa, 13 giây từ cảnh quay thật: khay đá nóng giữa ánh nến, tinh dầu nhỏ giọt vào đèn xông, tay chuyên viên đặt đá ấm lên lưng, bồn nước và nến thơm. Cắt theo tiếng bát hát, speed ramp ở cảnh đá nóng, grade ấm màu nến, chú thích tiếng Việt và thẻ kết tối giản. Cảnh quay thật từ thư viện Pexels, nhạc nền Dream Labs tự soạn; dựng, chỉnh màu và chữ do Dream Labs làm.',
    tags: ['Reels 9:16', 'Speed ramp', 'Color grading'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-spa.webp', kind: 'video',
    src: 'media/sm-video-spa.mp4?v=r1', poster: 'media/sm-video-spa.webp', ratio: '9:16', duration: 13,
    before: 'img/sm-video-spa-before.webp'
  },
  {
    id: 'video-fine-dining', title: 'Concept Nhà hàng fine dining — Bữa tối chậm', industry: 'Nhà hàng fine dining',
    desc: 'Reels 9:16 cho nhà hàng fine dining, 14 giây từ cảnh quay 4K thật: bếp trưởng cầm nhíp bày món, từng chi tiết đặt lên đĩa, lửa flambé bùng trên chảo rồi chậm lại nhờ speed ramp, vang đỏ rót chậm, bàn ăn dưới ánh nến. Cắt đúng nhịp nhạc lounge, grade tối ấm như ánh nến, chú thích bốn khoảnh khắc, thẻ kết mời đặt bàn. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc nền do Dream Labs làm.',
    tags: ['Reels 9:16', 'Speed ramp', 'Cắt theo nhịp'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-fine-dining.webp', kind: 'video',
    src: 'media/sm-video-fine-dining.mp4?v=r1', poster: 'media/sm-video-fine-dining.webp', ratio: '9:16', duration: 14.2,
    before: 'img/sm-video-fine-dining-before.webp'
  },
  {
    id: 'video-noi-that', title: 'Concept Nội thất cao cấp — Nắng Chiều', industry: 'Nội thất cao cấp',
    desc: 'Video nội thất 13 giây từ cảnh quay thật: máy lướt chậm qua phòng khách villa ngập nắng, đèn chùm ánh vàng, ghế da dưới trần gỗ, phòng tắm đá marble lúc nắng chiều. Cắt theo nhịp nhạc piano, máy đẩy và trượt chậm, chuyển cảnh mềm, grade ấm sang trọng, chú thích tiếng Việt từng không gian và thẻ kết tối giản. Cảnh quay thật 4K từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc nền do Dream Labs làm.',
    tags: ['Video nội thất', 'Cắt theo nhịp', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-noi-that.webp', kind: 'video',
    src: 'media/sm-video-noi-that.mp4?v=r1', poster: 'media/sm-video-noi-that.webp', ratio: '16:9', duration: 13,
    before: 'img/sm-video-noi-that-before.webp'
  },
  {
    id: 'video-xe-sang', title: 'Concept Xe sang — Lướt đêm', industry: 'Xe sang',
    desc: 'TVC 16:9 cho xe sang, 13 giây từ cảnh quay thật về đêm: flycam đại lộ lên đèn, cận đèn pha lúc chạng vạng, xe đen lăn bánh rồi chậm dần bên bến cảng, đèn pha xuyên màn sương, thân xe bóng loáng soi bóng trên mặt đường ướt. Speed ramp, chuyển cảnh mềm theo nhịp nhạc, grade tối sang trọng, nhạc nền riêng. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc do Dream Labs làm.',
    tags: ['TVC 16:9', 'Speed ramp', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-xe-sang.webp', kind: 'video',
    src: 'media/sm-video-xe-sang.mp4?v=r1', poster: 'media/sm-video-xe-sang.webp', ratio: '16:9', duration: 13,
    before: 'img/sm-video-xe-sang-before.webp'
    },
  {
    id: 'video-tra', title: 'Concept Trà cao cấp — Nghệ thuật pha trà', industry: 'Trà cao cấp',
    desc: 'Video vuông 1:1 cho thương hiệu trà, 12 giây từ một buổi quay thật duy nhất: ấm cổ ngỗng rót nước sôi lên búp trà trong ấm thủy tinh, lọc trà ngâm trong chén men, trà màu hổ phách rót ra chén, cận cảnh dòng trà. Cắt theo nhịp nhạc, speed ramp ở cảnh rót trà, grade ấm, chú thích ngắn, thẻ kết tối giản và nhạc nền nhẹ. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu, chữ và nhạc do Dream Labs làm.',
    tags: ['Video vuông 1:1', 'Cắt theo nhịp', 'Speed ramp'],
    pkg: 'Edit Video — Chuyên nghiệp',
    cover: 'img/sm-video-tra.webp', kind: 'video',
    src: 'media/sm-video-tra.mp4?v=r1', poster: 'media/sm-video-tra.webp', ratio: '1:1', duration: 12,
    before: 'img/sm-video-tra-before.webp'
  },
  {
    id: 'video-golf', title: 'Concept Golf club — Sương sớm trên sân', industry: 'Golf club',
    desc: 'Video giới thiệu sân golf 13 giây từ cảnh quay thật: flycam sân lúc sớm còn hơi sương, cú swing có speed ramp nhanh rồi chậm, bóng lăn vào lỗ trên green, xe điện chạy dọc fairway. Grade xanh trầm, highlight kem, chú thích từng khoảnh khắc, thẻ kết mời đặt giờ phát bóng. Cảnh quay thật từ thư viện Pexels; dựng, chỉnh màu và chữ do Dream Labs làm.',
    tags: ['Slow-motion', 'Speed ramp', 'Color grading'],
    pkg: 'Edit Video — Cao cấp',
    cover: 'img/sm-video-golf.webp', kind: 'video',
    src: 'media/sm-video-golf.mp4?v=r1', poster: 'media/sm-video-golf.webp', ratio: '16:9', duration: 13,
    before: 'img/sm-video-golf-before.webp'
  }
];
