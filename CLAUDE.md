# Dream Labs Studio — hướng dẫn cho Claude (máy nhà + cloud)

Repo này là mã nguồn https://dreamlabs.vn. GitHub Pages phục vụ thẳng nhánh `main` → đẩy `main` là ~1 phút sau trang lên mạng.

## Luôn làm
- Trả lời người dùng bằng tiếng Việt, ngắn, dễ hiểu (người dùng không phải lập trình viên).
- Nạp skill trước khi làm: `dreamlabs-web` (luật thương hiệu + repo), `ui-ux-pro-max`, `design-system`, `frontend-design` — đều có trong `.claude/skills/`.
- Quy tắc tỷ lệ vàng φ = 1.61803 cho MỌI con số thiết kế: lấy từ token trong `css/tokens.css` (chữ 10/16/26/42/68/110, khoảng cách 6/10/16/26/42/68/110, chia 61.8/38.2, thời lượng 162/262/424/686 ms). Không dùng số lẻ ngoài thang.
- BẢO MẬT: quy tắc thiết kế nội bộ (thang tỷ lệ, token, các con số ở dòng trên) KHÔNG bao giờ được ghi vào chữ hiển thị cho khách: nội dung trang, mô tả mẫu/demo, i18n EN/JA, blog, meta, alt ảnh, caption mạng xã hội. Mô tả thiết kế bằng lời thường (nhịp chậm, cân đối, thoáng…). Trước khi đẩy: `git grep -iE 'tỷ lệ vàng|golden|黄金比|1\.618|φ' -- ':!.claude' ':!CLAUDE.md' ':!tools'` phải rỗng.
- Ảnh trên trang khách: chỉ ảnh thật (ảnh của khách hoặc Pexels có sẵn trong `img/`), không vẽ/tạo ảnh giả.
- Giữ nguyên liên kết `zalo.me`, `tel:` và `js/track.js`.

## Quy trình sửa
1. Sửa ở `src/`, `css/`, `js/` (không sửa tay `index.html`, `css/app.min.css`, `js/app.min.js`).
2. `node build.js` (cần `npm ci` một lần; phiên cloud tự chạy qua hook).
3. Xem thử: `node serve.js 4100` → http://127.0.0.1:4100; kiểm tra `node tools/check.js`, bài viết `node tools/bloglint.js`. Chụp màn hình cả bản điện thoại và nền tối gửi người dùng.
4. Commit cả file nguồn lẫn file build ra, rồi đẩy `main`.

## Phiên cloud (claude.ai/code)
- Không có GPU, không có ComfyUI/ffmpeg máy nhà: KHÔNG làm ảnh mới bằng AI. Cần ảnh mới thì ghi rõ cho người dùng là việc đó làm ở máy nhà.
- Hook `.claude/hooks/cloud-setup.sh` tự `npm ci` khi mở phiên cloud.
- Nếu môi trường cloud chặn đẩy thẳng `main`, đẩy nhánh riêng + mở PR nháp và nói người dùng bấm Merge.
