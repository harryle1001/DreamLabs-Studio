---
name: dreamlabs-web
description: Dream Labs brand + website rules. Use for ANY work on the Dream Labs site (D:\CLAUDE CODE\DreamLabs-Studio, dreamlabs.vn) — pages, blog posts, landing/website demos, pricing, components — and for any new web/landing/banner made in the Dream Labs style (linen/purple, Playfair Display + Be Vietnam Pro, internal token scale). Load together with ui-ux-pro-max and frontend-design.
---

# Dream Labs — web skill

Skill này nằm trong vault Obsidian (`D:\CLAUDE CODE\notes\skills\dreamlabs-web\SKILL.md`), nối vào `~/.claude/skills/dreamlabs-web` bằng junction. Sửa trong Obsidian là Claude dùng bản mới ngay; vault đồng bộ git nên máy khác cũng có.

## Repo
- Mã nguồn: `D:\CLAUDE CODE\DreamLabs-Studio` (GitHub harryle1001/DreamLabs-Studio, CÔNG KHAI — ai cũng xem được mã, không để email/SĐT riêng, khóa API hay ghi chú nội bộ trong repo). GitHub Pages phục vụ thẳng nhánh `main` của repo này (không có Actions; README nhắc `deploy.yml`/`dreamlabs-web` là cũ) → đẩy `main` là ~1 phút sau lên https://dreamlabs.vn. Nên phải `node build.js` và commit cả file build ra (`index.html`, `css/app.min.css`, `js/app.min.js`, trang con) trước khi đẩy.
- Bản sao skill này + ui-ux-pro-max, design-system, frontend-design nằm trong repo `.claude/skills/` cho phiên cloud (claude.ai/code); sửa skill ở đây thì chép lại sang đó.
- Trang tĩnh HTML/CSS/JS. Đọc `README.md` (bảng "Muốn sửa → File") trước khi sửa.
- Sửa ở `src/` (partials, pages, blog, lab), `css/`, `js/` — KHÔNG sửa `index.html`, `css/app.min.css`, `js/app.min.js` (do build tạo).
- Sau khi sửa: `node build.js`; xem thử `node serve.js 4100` → http://127.0.0.1:4100. Kiểm tra: `node tools/check.js`, bài viết `node tools/bloglint.js`.
- Giá/gói: `js/data.js`. Liên hệ (SĐT, Zalo, email): `src/partials/00-chrome.html`, `90-contact.html`, `95-footer.html`.
- Trang dịch vụ `src/pages/<slug>.html` (tools/pages.js), bài viết `src/blog/<slug>.html` (tools/blog.js), khung chung `tools/site.js` (cảnh báo title > 60, mô tả > 155 ký tự).
- Ảnh blog: `tools/blogimg-local.js` (ffmpeg; máy không có ImageMagick); ảnh 4K bằng ComfyUI `node scripts/zimage4k.mjs` ở `D:\CLAUDE CODE`.

## Design system (nguồn: `css/tokens.css`)
- Thang token: mọi con số lấy từ thang token; KHÔNG dùng số lẻ ngoài thang.
- Màu sáng (linen): bg `#F4EFE6`, paper `#FBF8F3`, ink `#221C2A`, muted `#6C6373`, accent `#5E43A8`, lav `#BCA8E6`, peach `#F2C0A8`, mist `#AACBE0`; `--grad-dream` = lav → peach 61.8% → mist. Tối (đêm tím): bg `#15121C`, paper `#1D1926`, ink `#F1ECE4`, accent `#CDBDF4`. Luôn hỗ trợ cả hai theme (`prefers-color-scheme` + `[data-theme]`).
- Chữ: tiêu đề Playfair Display, thân Be Vietnam Pro (phông nằm sẵn trong `fonts/`, bộ latin + vietnamese). Thang: 10/13/16/20/26/33/42/53/68/110/178 px; line-height 1.62, chặt 1.08; độ dài dòng 62ch.
- Khoảng cách `--s0..s8`: 4/6/10/16/26/42/68/110/178. Bo góc `--r0..r5`: 6/10/16/26/42/68.
- Thời lượng `--d0..d6`: 100/162/262/424/686/1110/1796 ms; easing `--ease` cubic-bezier(.22,1,.36,1).
- Tỷ lệ cột 61.8/38.2 (`--cols-k` 1.62fr 1fr), opacity .618/.382, header 68px, wrap 1240px.
- Component có sẵn trong `css/core.css` + `src/partials/00-chrome.html`: Logo, Button, IconButton, Chip, Eyebrow, Card, LanguageSwitch, Field, PricingTier, FaqItem, SectionHead, Header, PhoneMenu, ZaloButton. Dùng lại, đừng viết mới.
- Bản Design System trên claude.ai (riêng tư): https://claude.ai/artifact/Gf1cVvuWWkMkshrSqD9qdy

## Nội dung
- Tiếng Việt là chính (có `en/`, `ja/`). Giọng rõ ràng, ngắn, không sáo rỗng.
- Nút chính dẫn về Zalo; `js/track.js` đo `zalo_click`, `call_click`, `form_submit` — giữ nguyên các liên kết `zalo.me` / `tel:`.
- Thương hiệu trong Phòng mẫu và `demos/` là concept tự thiết kế; giá trong `js/data.js` là giá mẫu.
