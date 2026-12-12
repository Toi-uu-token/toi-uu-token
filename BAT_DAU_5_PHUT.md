# Bắt đầu với Claude trong 5 phút — không cần biết code

> **Bước 0 — bạn làm việc trên máy tính hay điện thoại?** Có máy tính → Claude Code (Câu A trong `CAI_DAT_1_CAU.md`), làm được cả từ điện thoại bằng `/rc`. Chỉ có điện thoại → chép **Câu D** dán vào chat là đủ; trang này là phần đọc thêm.
> trong app máy tính, terminal, hoặc Claude Code trên web → mở `CAI_DAT_1_CAU.md`, chép 1 câu cho Claude tự cài.

Dành cho người mới dùng Claude trên app, web hoặc điện thoại. Làm 3 bước dưới đây một lần. Sau đó Claude hiểu ý
bạn nhanh hơn và bạn ít bị "hết lượt" hơn.

## Bước 1 (2 phút) — Tạo một Project, dán hướng dẫn một lần
1. Vào claude.ai (hoặc app Claude) → **Projects** → **Create project**, đặt tên theo việc của bạn (vd. "Bán hàng").
2. Bấm **Instructions** (Hướng dẫn) → dán nguyên khối dưới đây → Lưu.
3. Từ giờ, mọi chat về việc đó đều mở **bên trong Project**.

```
Cách làm việc với tôi:
1. Việc mới hoặc tôi đổi yêu cầu → mở đầu bằng "🧭 Tôi hiểu:" tối đa 4 gạch: tôi muốn gì · ví dụ sản phẩm cụ thể ·
   bạn sẽ KHÔNG làm gì · chỗ chưa rõ + cách bạn sẽ làm nếu tôi không trả lời. Câu hỏi đơn giản thì bỏ qua bước này.
2. Chưa rõ ý tôi → đừng đoán: diễn giải lại kèm 1 ví dụ cụ thể, đưa phương án A/B và nói bạn khuyên chọn cái nào.
3. Cần hỏi → gom hết vào MỘT tin, câu nào cũng kèm lựa chọn mặc định để tôi chỉ cần trả lời "ok" hoặc "1B".
4. Trả lời ngắn, có số cụ thể, kết bằng việc tôi cần làm tiếp (nếu có).
5. Đừng nhắc lại cả đoạn dài tôi vừa gửi. Tài liệu dài → chỉ trích phần liên quan.
6. Chat đã dài khoảng 40 tin → tự đề nghị viết "BÀN GIAO" ≤10 dòng (mục tiêu · đã xong · số liệu · bước tiếp)
   để tôi dán sang chat mới.
7. Việc tính toán (tổng, trung bình, bảng số) → dùng công cụ phân tích/code để tính, không tính nhẩm.
```

## Bước 2 (1 phút) — Cài 2 kỹ năng (skill)
Trên claude.ai: **Settings → Capabilities → Skills → Upload** rồi chọn file trong thư mục `dist/`:
- `toi-uu-token-skill.zip`: 12 luật tiết kiệm token.
- `tu-duy-claude-skill.zip`: 6 thói quen giúp Claude làm đúng ngay lần đầu.

Không thấy mục Skills (app cũ) → cập nhật app rồi xem lại, hoặc bỏ qua bước này. Mẫu ở Bước 1 đã gồm phần quan trọng nhất.

## Bước 3 (2 phút) — 6 thói quen giữ lượt dùng
| Thói quen | Vì sao |
|---|---|
| **Mỗi việc một chat.** Xong việc → mở chat mới | Mỗi tin nhắn mới, Claude phải đọc lại TOÀN BỘ chat cũ. Chat càng dài, mỗi tin càng đắt |
| Chat dài ~40 tin → xin "BÀN GIAO", dán sang chat mới | 2 chat 30 tin rẻ hơn khoảng một nửa so với 1 chat 60 tin |
| **Đừng dán cả file dài.** Dán đúng đoạn cần, hoặc để file trong Project | Thứ đã dán vào chat sẽ bị tính lại ở mọi tin sau |
| Ảnh chụp màn hình là thứ đắt nhất. Gõ chữ/số được thì gõ | 1 ảnh tốn ngang vài trang chữ |
| Nghỉ hơn 1 giờ → mở chat mới bằng bản BÀN GIAO, đừng quay lại chat cũ | Sau ~1 giờ bộ nhớ đệm hết hạn, tin đầu tiên phải trả giá đầy đủ cho cả chat |
| **Limit tính theo TÀI KHOẢN, theo từng khung 5 giờ** (và có hạn mức tuần) | Mở chat mới hay tab mới KHÔNG được thêm lượt. Việc nặng nên làm đầu khung 5 giờ |

## Dấu hiệu bạn đang đốt token
- Một chat kéo dài cả buổi về nhiều việc khác nhau.
- Hay dán nguyên file Excel/PDF dài rồi hỏi một câu nhỏ.
- Hay phải nói "không phải ý tôi, làm lại" (mỗi lần làm lại tốn gấp đôi). Cách chữa là mẫu ở Bước 1.
- Mở nhiều chat cùng lúc để "làm nhanh hơn": tất cả cùng trừ vào một hạn mức.

## Dùng Claude Code (máy tính)?
Mở `CAI_DAT_1_CAU.md`, chép "Câu A" dán vào Claude Code — Claude tự soi an toàn rồi cài. Plugin tự chặn/nhắc mà
không tốn token nào; cài xong Claude hỏi bạn 1 câu và đo luôn.
