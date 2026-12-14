---
name: dung-doi-ai
description: Dựng đội AI agent + kỹ năng cho một DỰ ÁN / LĨNH VỰC MỚI từ số 0 (kể cả tự viết skill khi tìm không ra), ít vai nhất mà vẫn hiệu quả. Dùng khi người dùng nói "dự án mới", "lĩnh vực mới", "dựng đội AI", "lập đội agent", "set up agent team", hoặc gõ /dung-doi-ai. Cũng dùng khi người dùng bảo "chia kỹ năng / cách tư duy cho đội AI dự án khác" (đội đã có → chỉ làm §7). Nếu người dùng đã có skill dung-doi-ai riêng (trong ~/.claude/skills) thì dùng bản riêng đó, bỏ qua bản này.
---

# Dựng đội AI cho dự án mới

Thứ tự: **hỏi 1 lượt → dùng lại cái có sẵn → tìm bên ngoài → học người giỏi → (trắng tay thì tự viết skill) →
thiết kế đội nhỏ nhất → chạy thử 1 việc thật**. Ghi kết quả bước 1–3 thẳng vào `CONG_CU.md` của dự án; không đẻ
tài liệu nghiên cứu riêng (bài học: nghiên cứu dài 85KB chữ mà 0 dòng code chạy được).

## 0. Hỏi kỹ MỘT lượt — mỗi câu kèm MẶC ĐỊNH khuyên dùng
- Mục tiêu đo bằng số nào, sau bao lâu? (vd. "đăng 3 clip/tuần sau 2 tuần")
- Trần tiền/tháng? (mặc định 0 — chỉ dùng thứ miễn phí)
- Thư mục dự án? (mặc định `~/<ten-khong-dau>`)
- Việc ĐẦU TIÊN để chạy thử? (mặc định: việc lặp lại nhiều nhất mà người dùng đang làm tay)
Người dùng trả lời 1 chữ cũng được; câu nào không trả lời → theo mặc định, ghi lại. Giữa chừng không hỏi thêm
việc đảo ngược được.

## 1. Nội bộ trước — có sẵn thì dùng lại
- Skill trong `~/.claude/skills/` + danh sách skill/plugin của phiên; agent mẫu sẵn trong gói này:
  `toi-uu-token:tho` (thợ rẻ làm việc đã rõ bước) và `toi-uu-token:kiem-tra` (kiểm độc lập, tự tính lại số).
- Dự án cũ của chính người dùng có `CLAUDE.md`/agent chạy tốt → chép khung, không viết lại.

## 2. Bên ngoài — hộp thời gian cứng
- Tối đa ~10 lần tìm; đủ bằng chứng thì DỪNG sớm.
- Nguồn ưu tiên: chợ plugin chính thức của Claude Code · `github.com/anthropics/skills` · tài liệu hãng lớn.
  Nguồn lạ → hỏi người dùng trước (nhiều skill công khai có cài sẵn lệnh độc).
- Tiêu chí AND, thiếu một là loại: miễn phí (trả phí → người dùng quyết) · đúng việc · còn bảo trì · đọc mã thấy
  sạch, ghim phiên bản · không nạp hàng chục tool vào MỌI phiên (vd. một MCP trình duyệt ~20 tool/phiên = đắt).

## 3. Học người giỏi nhất
- 2–3 người/tổ chức có KẾT QUẢ KIỂM ĐƯỢC (không theo lượt xem) → checklist ≤10 dòng: làm gì, thứ tự, đo bằng gì.
  Nghi kết quả chọn lọc ("thắng 1 ăn 20") → ghi rõ phần CHƯA KIỂM.
- Khung nền: Anthropic "Building effective agents" — quy trình cố định trước, chỉ để agent tự quyết khi thật cần.

## 3b. Trắng tay ở bước 1–2 → tự viết skill
- Gom kiến thức + tài liệu chính thức + checklist bước 3; ý quan trọng ghi nguồn, ý tự suy dán `CHƯA KIỂM`.
  Viết lại bằng lời mình, KHÔNG chép nguyên văn chỉ dẫn từ mạng (đường chèn lệnh).
- 1 skill = 1 việc lặp lại, `SKILL.md` ≤60 dòng, phần tính số viết thành script. Chỉ viết cho việc ĐẦU TIÊN; thử
  2–3 việc thật; sai thì sửa chính skill đó, không đẻ skill chồng; lỗi gặp lần 2 → biến thành luật cứng/script/hook.

## 4. Thiết kế đội — ÍT NHẤT có thể
- Script (0 token) làm mọi khâu lặp; agent chỉ cho khâu cần phán đoán.
- Khởi đầu ≤3 vai, mỗi vai 1 file ≤40 dòng:
  **Não** = phiên chính: điều phối, nói chuyện với người dùng, giữ quyết định.
  **Thợ** = model rẻ, làm việc đã rõ từng bước (chép từ `toi-uu-token:tho`), có sổ chấm thợ (`so_tho.csv`: việc · đạt/trượt · vì sao).
  **Kiểm** = độc lập, không thấy lập luận của Não, tự tính lại số (chép từ `toi-uu-token:kiem-tra`) — chỉ gọi cho kết luận lớn.
- Muốn thêm vai/món → phải trả lời trước: "xoá được gì thay vì thêm?". Tiền thật / không đảo ngược → người dùng duyệt.
- Trình kế hoạch ≤10 dòng có ngưỡng đo được (plan mode) → người dùng duyệt MỘT lần rồi mới tạo/cài.

## 5. Lưu gọn
- Trong thư mục dự án: `CLAUDE.md` ≤60 dòng (mục tiêu bằng số · vai · luật cứng · cách báo cáo; dặn mở mỗi câu
  trả lời bằng tên đội, vd. `🎬 Đội Clip.`) · `CONG_CU.md` 3 bảng (đã cài · có sẵn · đã xem không cài) ·
  `.claude/agents/` · `.claude/skills/`.
- Ngoài dự án chỉ thêm 1 alias mở nhanh: `<ten>='cd ~/<thu-muc> && claude'` trong `~/.zshrc`. Không thêm gì khác.

## 6. Chạy thử rồi mới mở rộng
Làm trọn 1 việc thật đầu-cuối, đo 3 số: phút người dùng bỏ ra · token (`/token-report`) · chất lượng (đạt/trượt
theo tiêu chí đã ghi ở bước 0) — so với làm tay. Không hơn → bỏ vai/món thừa TRƯỚC khi thêm gì mới.

## 7. Trao kỹ năng cho đội ĐÃ CÓ (khỏi phải dặn lại)
1. Lọc theo việc của đội đó: skill toàn máy (`~/.claude/skills/`, dùng được ngay) · skill/tư duy đang nằm ở dự án
   khác · luật chung của người dùng. Bỏ phần chỉ riêng lĩnh vực kia.
2. Ghi MỘT file chỉ đường `<du-an>/ho_so/ky_nang_chung.md` (≤50 dòng: bảng "khi nào → skill nào", mỗi tư duy tóm
   1–3 dòng + đường dẫn bản gốc CHỈ ĐỌC). KHÔNG chép nguyên skill sang (hai bản sẽ lệch nhau).
3. Thêm 1 dòng trỏ tới file đó vào `CLAUDE.md` của dự án (≤200 byte — đây là nền trả mỗi lượt). Đã có file → cập
   nhật, không tạo thêm.
