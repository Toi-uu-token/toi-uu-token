# Cài "Tối ưu token" bằng 1 câu — bắt đầu ở đây

> Cho người dùng Claude **gói trả phí, từ Pro trở lên** (~600k₫/tháng). Không dùng cho tài khoản miễn phí.

**Máy Windows:** 👉 sang trang **[`CAI_WINDOWS.md`](CAI_WINDOWS.md)**, chép 1 câu là xong. Câu A dưới đây chỉ cho Mac / Linux.

**Máy Mac / Linux:**

1. Tải file [`toi-uu-token-CAI-DAT.txt`](https://github.com/Toi-uu-token/toi-uu-token/raw/main/dist/toi-uu-token-CAI-DAT.txt)
   về máy. Bấm link mà thấy trang toàn chữ → chuột phải vào trang → **Lưu thành (Save As)** vào thư mục Tải về.
2. Chưa có app Claude máy tính → tải ở claude.com/download, đăng nhập. Mở app → bấm tab **Code** → chọn **Local** và một
   thư mục bất kỳ (vd Tài liệu / Documents).
3. Chép **Câu A** dưới đây, dán vào ô chat, gửi. Claude sẽ xin phép vài lần (nút **Allow / Cho phép**) — cứ bấm cho phép.
   Mac hiện hộp hỏi cài **Command Line Tools** → bấm **Cài (Install)**, chờ xong rồi gửi lại Câu A.
   Claude báo kết quả soi an toàn + tóm tắt rồi **DỪNG chờ bạn**. Đọc, thấy ổn thì gõ `ok` để cài.

**Chỉ có điện thoại:** xem mục [Không có máy tính](#không-có-máy-tính) ở dưới.

## Câu A — máy Mac / Linux của bạn
```
Cài giúp tôi gói "Tối ưu token". File cài tên bắt đầu bằng toi-uu-token-CAI-DAT, thường ở thư mục Tải về (Downloads) hoặc Zalo Received Files — không thấy thì tìm trong thư mục nhà, lấy file mới nhất. CHƯA cài gì cho tới khi tôi gõ "ok":
1. Bạn đang chạy trên máy tính của tôi hay máy chủ Cloud? Nếu Cloud → dừng, bảo tôi mở app Claude trên máy tính → tab Code → chọn Local rồi dán lại tin này.
2. Soi an toàn, KHÔNG chạy file: giải nén phần sau dòng __GOI__ ra một thư mục tạm, đọc các script. Báo 3 dòng: có gọi mạng không · có xoá/sửa file ngoài các chỗ của gói (~/.claude, ~/.toi-uu-token, bản cũ ~/.token-diet, thư mục tạm, file bàn giao HANDOFF.md trong thư mục đang làm) không · có đụng mật khẩu, khoá bí mật không.
3. Báo món nào tôi đã có trong ~/.claude làm trùng việc với gói này.
4. Tóm tắt tối đa 5 dòng rồi chờ. Tôi gõ "ok" → chạy file bằng bash, báo kết quả, rồi làm luôn theo ~/.toi-uu-token/commands/bat-dau.md (chỗ ${CLAUDE_PLUGIN_ROOT} là ~/.toi-uu-token).
```
Cài xong Claude hỏi bạn **1 câu** và đo luôn trên máy bạn. Từ lần mở sau, chat dài thì Claude tự tóm tắt rồi làm
tiếp, bạn không phải gõ gì (không thích: nói "tắt nén sớm"). Chỉ khi nghỉ hơn 1 giờ rồi quay lại chat dài, máy mới khuyên gõ `/clear`.

Ra ngoài vẫn dùng được: trên máy tính gõ `/rc` → điện thoại mở app Claude → tab **Code** → chọn phiên có **chấm xanh**
(máy tính để bật).

**Muốn gỡ:** dán vào tab Code: `Gỡ gói Tối ưu token: chạy bash ~/.toi-uu-token/tools/uninstall.sh`

## Không có máy tính

### Câu D — chỉ có điện thoại (claude.ai, app Claude)
Mở chat mới, chép nguyên khối, dán, gửi. **Dán 1 lần là đủ**: chat dài thì Claude tự viết bàn giao kèm sẵn 4 điều
này → bạn bấm Copy, dán sang chat mới.
```
Từ giờ trong chat này, giúp tôi đỡ tốn lượt:
1. Trả lời ngắn, có số cụ thể (tính bằng công cụ, không nhẩm). Không nhắc lại đoạn dài tôi vừa gửi.
2. Chưa rõ ý → hỏi MỘT lần, kèm lựa chọn mặc định để tôi chỉ trả lời "ok" hoặc "A/B".
3. Chat dài ~30–40 tin hoặc tôi đổi việc → tự viết "BÀN GIAO" trong MỘT khối code: dòng đầu "Đây là bàn giao từ chat trước — đọc xong làm tiếp", tối đa 10 dòng (mục tiêu · đã xong · số liệu · việc tiếp), cuối khối chép lại nguyên 4 điều này.
4. Tôi dán file dài hoặc ảnh → nhắc lần sau chỉ dán đoạn cần (thứ đã dán bị tính lại ở mọi tin sau).
Nếu tôi vừa gửi khối này: trả lời 2 dòng vì sao hay hết lượt (lượt tính theo tài khoản, khung 5 giờ + trần tuần; mỗi tin Claude đọc lại cả chat nên chat càng dài càng đắt), rồi hỏi tôi muốn làm gì.
```
Có máy tính thì dùng Câu A: máy tự nhắc, tự bàn giao, đỡ lượt hơn.

### Câu C — Claude Code trên web (ít người cần)
Chỉ cho ai làm ở claude.ai/code (máy chủ, dự án GitHub): chỉ chép được kỹ năng, không có nhắc tự động. Đưa file cài
vào thư mục gốc dự án (GitHub: Add file → Upload files), rồi dán:
```
Trong dự án này có file toi-uu-token-CAI-DAT.txt. CHƯA chép gì cho tới khi tôi gõ "ok":
1. Bạn đang chạy ở Cloud hay máy tôi? Nếu máy tôi → dừng, bảo tôi dùng Câu A.
2. Soi an toàn, KHÔNG chạy file: giải nén phần sau dòng __GOI__ ra thư mục tạm. Báo: có gọi mạng · xoá file · đụng mật khẩu/khoá không.
3. Báo món trùng trong .claude/ của dự án.
4. Tôi gõ "ok" → chép skills/toi-uu-token, skills/tu-duy-claude vào .claude/skills/, commands/*.md vào .claude/commands/, xoá file cài, commit, rồi dùng 2 kỹ năng đó cho việc tiếp theo của tôi.
```

**Vì sao soi trước?** File cài là lệnh chạy trên máy bạn — để chính Claude của bạn đọc trước, và chỉ cài file từ
người bạn tin. Soi giúp bớt rủi ro, không bảo đảm tuyệt đối.
