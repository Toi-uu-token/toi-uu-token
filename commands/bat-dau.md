---
description: Bắt đầu với Tối ưu token — 1 câu hỏi bạn gặp tình huống nào, đo tuần qua trên chính máy bạn, máy tự lo phần trúng chỗ, bạn chỉ nhớ 1 việc
allowed-tools: Bash(python3:*), Bash(ls:*), Read
---
Bạn đang giúp một người vừa cài gói Tối ưu token thấy ích lợi từ CHÍNH nhu cầu của họ. Nói bằng ngôn ngữ của người
dùng (mặc định tiếng Việt), câu ngắn, ví dụ đời thường, không thuật ngữ. Không bao giờ bịa số.
LUẬT COPY: bất cứ lệnh/câu nào người dùng cần gõ (kể cả `/effort medium` ở bước 3) → đặt trong khối code riêng (```)
cho app hiện nút Copy; không để lệnh lẫn trong câu chữ.

1. **Hỏi đúng 1 câu rồi chờ, CHƯA đo** (bỏ qua nếu `$ARGUMENTS` đã có số 1–4). Chép nguyên văn:
   "Bạn gặp những tình huống nào trong số 4 điều sau? (chọn một hoặc nhiều, ví dụ gõ: 1 3)
   1) Đang làm dở thì Claude báo hết lượt, phải chờ vài giờ
   2) Mới giữa tuần đã hết lượt, phải chờ nhiều ngày
   3) Chat dài thì Claude quên điều đã dặn, trả lời chậm
   4) Không biết mình tốn lượt vào đâu"

2. **Đo trên máy họ** (0 token, chỉ đọc lịch sử trên máy): chạy
   `python3 "${CLAUDE_PLUGIN_ROOT}/tools/token_report.py" --de-hieu`
   - Ra "chưa có đủ lịch sử" (bản tiếng Anh: "Not enough history" / "No API calls found") → nói: "Máy chưa có đủ lịch
     sử để đo. Dùng 2–3 ngày rồi gõ lại /toi-uu-token:bat-dau." rồi sang bước 3 chỉ dựa vào câu trả lời ở bước 1.
   - Có số → CHÉP NGUYÊN các dòng script in ra (dòng "7 ngày qua" + ①②③), không thêm số khác, không tự tính lại,
     không đổi chữ. Không nhắc bộ nhớ đệm, song song hay thuật ngữ nào khác — người mới không cần.

3. **Báo "Máy đã tự làm cho bạn"** — KHÔNG giao thói quen để nhớ. Đọc khoá `env` của `~/.claude/settings.json`: món
   nào có `TOI_UU_TOKEN_NO_…: "1"` thì món đó đang tắt vì đồ sẵn có của họ làm thay → ghi "(đồ sẵn có của bạn đang lo)".
   Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/early_compact.py" bat` (bật tự nén sớm; tự bỏ qua nếu họ đã tự chỉnh). Nhớ chữ sau
   `NEN_SOM=` cho bước 5, không in chữ đó ra. Ra `bat` → món đầu tiên trong danh sách là: "Chat dài: Claude tự tóm tắt
   rồi làm tiếp, bạn không cần gõ /clear. Không thích thì nói: tắt nén sớm". Ra chữ khác → chép câu script in ra.
   Theo tình huống họ chọn, liệt kê các món dưới đây (chọn nhiều → gộp, bỏ trùng, tối đa 5 dòng, tính cả món tự nén), mỗi món 1 dòng đời
   thường, gắn số ①②③ của họ nếu khớp:
   - 1 Hết lượt 5 giờ → Nhắc bàn giao khi Claude làm 40 bước (②) [BUDGET] · Chặn Claude đọc nguyên file to (①) [BIGREAD] ·
     Mở máy là báo khung 5 giờ còn bao lâu [WINDOW] · Nhắc Claude gom lệnh lẻ [BATCH]
   - 2 Trần tuần → Việc nhẹ mà đang để mức suy nghĩ cao: nhắc bạn gõ `/effort medium` [EFFORT] · Việc sửa nhiều file đã rõ
     bước: Claude giao cho "thợ" chạy model rẻ hơn [DELEGATE] · Chặn đọc nguyên file to (①) [BIGREAD] · Gom lệnh [BATCH]
   - 3 Quên/chậm → Nghỉ >1 giờ quay lại chat dài: báo trước tin sau sẽ đắt [COLD] · Sau `/clear` tự nạp bàn giao, bạn chỉ
     gõ "tiếp" [HANDOFFLOAD] · Lưu ý chính của bạn trước khi Claude tự nén chat [PRECOMPACT] · Claude tóm "🧭 Tôi hiểu"
     trước việc dài [RESTATE]
   - 4 Chưa biết → theo số ở bước 2: ② ≥1,5 lần → BUDGET + HANDOFFLOAD · ③ ≥40% → COLD · ① ≥50 nghìn → BIGREAD; luôn kèm
     "7 ngày nữa máy báo số trước/sau".
   (Chữ in hoa trong ngoặc vuông chỉ để bạn tra công tắc, KHÔNG in ra cho người dùng.)

4. **Hợp với đồ sẵn có của họ**: xem `~/.claude/settings.json` (khoá `hooks`, `statusLine`) và `ls ~/.claude/hooks
   ~/.claude/skills`. Món nào làm trùng việc với móc của gói (chặn đọc file lớn, nhắc bàn giao, báo cửa sổ 5 giờ, lưu
   trước khi nén…) → HỎI có muốn tắt móc của gói không, nhưng phải nói rõ cho người mới: (a) món đó là gì + VÍ DỤ dòng chữ nó hiện ra
   (vd. báo khung 5 giờ = lúc mở chat mới hiện "còn 1h56m, đã dùng 0,72 triệu token"); (b) đồ nào của họ đang làm việc
   y hệt; (c) tắt thì mất gì / giữ thì sao (vd. "tắt: bớt 1 dòng lặp, không mất gì vì đồ của bạn vẫn báo").
   Các lựa chọn trả lời đặt trong khối code riêng để bấm Copy; chỉ khi họ đồng ý mới thêm vào khoá `env`
   của `~/.claude/settings.json` (vd. `"TOI_UU_TOKEN_NO_BIGREAD": "1"`; danh sách công tắc trong README). Không trùng
   gì thì bỏ qua bước này, không nhắc.

5. **Kết thúc** bằng đúng khuôn dưới (giữ nguyên chữ). Câu đầu có 2 bản, chọn theo `NEN_SOM` ở bước 3. Mỗi thứ người dùng phải GÕ nằm trong KHỐI CODE riêng (```) để
   app hiện nút Copy — dán là xong; không để lệnh nằm trong câu chữ:
   - Bản `bat`:
   Bạn chỉ cần nhớ 1 việc: xong hẳn một việc, sang việc khác → bấm Copy, dán, gửi:
   ```
   /clear
   ```
   - Bản còn lại (`tat`, `tu-dat`, `loi`):
   Bạn chỉ cần nhớ 1 việc: khi Claude nhắc bàn giao → bấm Copy, dán, gửi:
   ```
   /clear
   ```
   rồi gửi tiếp:
   ```
   tiếp
   ```
   Phần sau giống nhau cho cả 2 bản:
   7 ngày nữa, bấm Copy dòng này để máy so số trước/sau cho bạn:
   ```
   /toi-uu-token:token-report
   ```
   Muốn làm từ điện thoại (máy tính phải bật): gửi dòng này ở đây → mở app Claude trên điện thoại → tab Code → chọn
   phiên có chấm xanh.
   ```
   /rc
   ```
   Muốn gỡ gói (đồ cũ của bạn giữ nguyên), gửi:
   ```
   gỡ Tối ưu token
   ```
   Toàn bộ câu trả lời ≤15 dòng chữ (không tính các khối lệnh).
