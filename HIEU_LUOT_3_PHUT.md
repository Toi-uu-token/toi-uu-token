# Hiểu lượt Claude trong 3 phút

> Vì sao hay bị "hết lượt", và làm gì để dùng lâu hơn. Không cần biết code.

## 1. Lượt tính theo tài khoản, không theo cuộc chat
- Mỗi tài khoản có **2 hạn mức**: một **khung 5 giờ** (bắt đầu tính từ tin nhắn đầu tiên) và một **trần theo tuần**.
- Web, điện thoại, app máy tính và Claude Code **dùng chung** hạn mức đó. Mở chat mới hay đổi máy **không** được thêm lượt.

## 2. Vì sao chat dài hết lượt nhanh
- Mỗi lần bạn gửi 1 tin, Claude **đọc lại toàn bộ cuộc chat từ đầu** — giống như mỗi lần hỏi thêm lại phải kể lại cả câu chuyện.
- Vì vậy tin thứ 60 tốn hơn tin thứ 5 rất nhiều. File, ảnh đã dán vào chat cũng bị đọc lại mỗi lần.
- "Token" là đơn vị đếm chữ Claude đọc và viết: càng nhiều chữ, càng tốn lượt.

## 3. Xem mình còn bao nhiêu
- Trên claude.ai hoặc app máy tính: **Cài đặt (Settings) → Usage**. Ở đó có khung 5 giờ đã dùng bao nhiêu, mấy giờ mở lại, và trần tuần.

## 4. Hết lượt rồi thì sao
- Chờ tới giờ mở lại ghi ở trang Usage. Không cần làm gì, không mất cuộc chat nào.
- Ngày thường, khoảng **19 giờ tối đến 2 giờ sáng (giờ Việt Nam)** khung 5 giờ bị siết chặt hơn (Anthropic công bố 3/2026, có thể đã đổi). Việc nặng nên làm ban ngày.
- Lần sau: chat được khoảng 40 tin thì xin Claude **bản bàn giao** rồi sang chat mới — xem `BAN_GIAO_COPY_PASTE.md`.

## 5. Năm dấu hiệu bạn đang đốt lượt
1. Một cuộc chat kéo dài hơn khoảng 40 tin.
2. Dán cả tài liệu dài trong khi chỉ cần hỏi về 1 đoạn.
3. Hỏi đi hỏi lại vì câu đầu chưa nói rõ mình muốn gì.
4. Bắt Claude viết lại cả bài chỉ để sửa 1 câu (hãy nói "chỉ sửa đoạn 2").
5. Dùng model mạnh nhất (như Opus) cho câu hỏi đơn giản — model càng mạnh càng tốn lượt.

---

**Nhớ 1 câu:** Claude đọc lại cả cuộc chat mỗi lần bạn gửi tin — chat càng gọn, lượt càng bền.

Đọc tiếp:
- `BAN_GIAO_COPY_PASTE.md` — sang chat mới: 1 lần chép, 1 lần dán.
- `CHUYEN_SANG_CLAUDE_CODE.md` — gói trả phí: Claude tự bàn giao.
