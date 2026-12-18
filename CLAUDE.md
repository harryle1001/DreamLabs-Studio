# Dream Labs Studio — hướng dẫn cho Claude (máy nhà + cloud)

Repo này là mã nguồn https://dreamlabs.vn. GitHub Pages phục vụ thẳng nhánh `main` → đẩy `main` là ~1 phút sau trang lên mạng.

## Luôn làm
- Trả lời người dùng bằng tiếng Việt, ngắn, dễ hiểu (người dùng không phải lập trình viên).
- Nạp skill trước khi làm: `dreamlabs-web` (luật thương hiệu + repo), `ui-ux-pro-max`, `design-system`, `frontend-design` — đều có trong `.claude/skills/`.
- Mọi con số thiết kế (cỡ chữ, khoảng cách, chia cột, thời lượng chuyển động) lấy từ thang token trong `css/tokens.css`. Không dùng số lẻ ngoài thang.
- BẢO MẬT: tên gọi, ký hiệu, hằng số của thang tỷ lệ nội bộ KHÔNG bao giờ được ghi ra bất cứ đâu khách hoặc người ngoài đọc được: nội dung trang, mô tả mẫu/demo, i18n EN/JA, blog, meta, alt ảnh, caption mạng xã hội, commit, README. Mô tả thiết kế bằng lời thường (nhịp chậm, cân đối, thoáng…). Trước khi đẩy: chạy `node tools/check.js` và soát diff bằng mắt.
- Ảnh trên trang khách: chỉ ảnh thật (ảnh của khách hoặc Pexels có sẵn trong `img/`), không vẽ/tạo ảnh giả.
- Giữ nguyên liên kết `zalo.me`, `tel:` và `js/track.js`.

## Máy nhà (Windows)
- Chủ studio yêu cầu MỌI phiên Claude trên máy nhà giới hạn context 200k. Đầu phiên ở máy nhà: nếu `%USERPROFILE%\.claude\settings.json` chưa có `CLAUDE_CODE_DISABLE_1M_CONTEXT`, chạy `powershell -ExecutionPolicy Bypass -File tools\claude-200k.ps1` (giữ nguyên cài đặt cũ, có bản .bak) rồi báo chủ mở lại Claude.
- Mỗi việc một phiên mới; yêu cầu càng cụ thể càng tốt; tự `/compact <việc đang làm>` khi phiên dài.

## Quy trình sửa
1. Sửa ở `src/`, `css/`, `js/` (không sửa tay `index.html`, `css/app.min.css`, `js/app.min.js`).
2. `node build.js` (cần `npm ci` một lần; phiên cloud tự chạy qua hook).
3. Xem thử: `node serve.js 4100` → http://127.0.0.1:4100; kiểm tra `node tools/check.js`, bài viết `node tools/bloglint.js`. Chụp màn hình cả bản điện thoại và nền tối gửi người dùng.
4. Commit cả file nguồn lẫn file build ra, rồi đẩy `main`.

## Phiên cloud (claude.ai/code)
- Không có GPU, không có ComfyUI/ffmpeg máy nhà: KHÔNG làm ảnh mới bằng AI. Cần ảnh mới thì ghi rõ cho người dùng là việc đó làm ở máy nhà.
- Hook `.claude/hooks/cloud-setup.sh` tự `npm ci` khi mở phiên cloud.
- Nếu môi trường cloud chặn đẩy thẳng `main`, đẩy nhánh riêng + mở PR nháp và nói người dùng bấm Merge.

# Tìm mã nguồn mở trước khi tự viết (anh chốt 17/12/2026, mọi phiên)
For unfamiliar or complex features, research existing open-source projects on GitHub before implementing. Compare their approaches, architecture, licenses, and trade-offs. Choose the most suitable solution for the current project instead of reinventing the wheel.
- Tính năng lạ/phức tạp: tìm 2–3 dự án GitHub, so cách làm, giấy phép (ưu tiên MIT/Apache/BSD), độ mới, số sao; chọn cái hợp nhất rồi mới viết.
- Đọc mã trước khi cài/chép; nguồn đáng ngờ thì hỏi anh. Ghi nguồn + giấy phép trong commit/PR.

# SEO (17/12/2026)
Định hướng SEO chung 3 công ty (chia từ khóa, kế hoạch bài, vai agent, cách audit): repo Obsidian-Vault `chung/seo-3-cty.md`. Sau mỗi đợt sửa web, chạy audit `cong-cu/seo-audit/crawl.py` trong vault.

# Phân việc rẻ cho OpenCode (anh chốt 18/12/2026, mọi phiên)
- Việc lặp/rẻ (dịch, nháp mô tả, đổi tên file, sửa code nhỏ, tóm tắt): giao OpenCode + XAH DeepSeek V4.1 Flash trên máy SEVERLAB qua `opencode-cli` ("giao OpenCode: <việc> trong <repo>"), Claude kiểm lại kết quả rồi mới dùng.
- Việc cần chuẩn (nhãn/TCCS, web khách thấy, quyết định, giá) giữ Claude, không giao OpenCode.
