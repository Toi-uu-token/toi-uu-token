# Cài "Tối ưu token": dán 1 câu, Claude tự cài

Miễn phí. Cần **máy tính** (Windows, Mac hay Linux) và Claude **gói Pro trở lên**.

## Câu A
Bấm nút **Copy** ở góc khung, dán vào **Claude Code** trên máy tính, gửi:
```
Cài giúp tôi gói ở link này: https://github.com/Toi-uu-token/toi-uu-token/blob/main/CAI_DAT_1_CAU.md
```
Claude hỏi thì bấm **Cho phép (Allow)**. Cuối cùng nó tóm tắt rồi chờ bạn: thấy ổn thì gõ `ok`. Hiện 4 dấu ✅ là xong.

**Claude Code ở đâu?** Mở app Claude trên máy tính ([tải ở đây](https://claude.com/download)), bấm chữ **Code**, chọn **Local** và một thư mục
bất kỳ. Quen dùng terminal thì gõ `claude`.

**Chỉ có điện thoại?** Xem mục [Không có máy tính](#không-có-máy-tính).

<details>
<summary><b>Bị kẹt · cài xong có gì · muốn gỡ</b> (bấm để mở)</summary>

- **Mac hiện hộp hỏi cài Command Line Tools:** bấm Cài (Install), chờ xong rồi gửi lại Câu A.
- **Windows báo không có `winget`:** tải Python ở [python.org/downloads](https://www.python.org/downloads/), cài xong gửi lại Câu A.
- **Lỗi khác:** chụp màn hình gửi người đã giới thiệu gói cho bạn.
- **Cài xong có gì:** Claude hỏi bạn 1 câu và đo luôn trên máy bạn. Từ lần mở sau, chat dài thì Claude tự tóm tắt rồi làm tiếp, bạn không
  phải gõ gì (không thích: nói "tắt nén sớm"). Nghỉ hơn 1 giờ rồi quay lại chat dài thì máy mới khuyên gõ `/clear`.
- **Ra ngoài vẫn dùng được:** trên máy tính gõ `/rc` → điện thoại mở app Claude → tab **Code** → chọn phiên có **chấm xanh** (máy tính để bật).
- **Muốn gỡ:** dán vào Claude Code: `Gỡ gói Tối ưu token giúp tôi, trong thư mục .toi-uu-token của tôi: Mac/Linux chạy tools/uninstall.sh bằng bash, Windows chạy tools/go_windows.py bằng Python`
- **Vì sao Claude soi trước:** file cài là lệnh chạy trên máy bạn, nên để chính Claude của bạn đọc trước, và chỉ cài file từ người bạn tin.
  Soi giúp bớt rủi ro, không bảo đảm tuyệt đối.

</details>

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

<details>
<summary><b>Câu C: Claude Code trên web</b> (ít người cần, bấm để mở)</summary>

Chỉ cho ai làm ở claude.ai/code (máy chủ, dự án GitHub): chỉ chép được kỹ năng, không có nhắc tự động. Đưa file cài
vào thư mục gốc dự án (GitHub: Add file → Upload files), rồi dán:
```
Trong dự án này có file toi-uu-token-CAI-DAT.txt. CHƯA chép gì cho tới khi tôi gõ "ok":
1. Bạn đang chạy ở Cloud hay máy tôi? Nếu máy tôi → dừng, bảo tôi dùng Câu A.
2. Soi an toàn, KHÔNG chạy file: giải nén phần sau dòng __GOI__ ra thư mục tạm. Báo: có gọi mạng · xoá file · đụng mật khẩu/khoá không.
3. Báo món trùng trong .claude/ của dự án.
4. Tôi gõ "ok" → chép skills/toi-uu-token, skills/tu-duy-claude vào .claude/skills/, commands/*.md vào .claude/commands/, xoá file cài, commit, rồi dùng 2 kỹ năng đó cho việc tiếp theo của tôi.
```

</details>

## Phần dành cho Claude
Bạn không cần đọc phần này. Claude mở link sẽ làm theo đúng khối dưới đây, và **chưa cài gì cho tới khi bạn gõ `ok`**.

<details>
<summary>Xem Claude sẽ làm gì</summary>

```
Cài giúp tôi gói "Tối ưu token". CHƯA cài gì cho tới khi tôi gõ "ok":
1. Bạn đang chạy trên máy tính của tôi hay máy chủ Cloud? Nếu Cloud → dừng, bảo tôi mở app Claude trên máy tính → tab Code → chọn Local rồi dán lại tin này.
2. Tự xem máy này là Windows hay Mac/Linux, tải đúng 1 file về một thư mục tạm (không tải được → tìm file cùng tên trong thư mục Tải về hoặc Zalo Received Files, lấy file mới nhất):
- Windows: https://github.com/Toi-uu-token/toi-uu-token/raw/main/dist/toi-uu-token-CAI-DAT-WINDOWS.py
- Mac/Linux: https://github.com/Toi-uu-token/toi-uu-token/raw/main/dist/toi-uu-token-CAI-DAT.txt
3. Soi an toàn, KHÔNG chạy file: đọc phần mã trước dòng __GOI__ (đừng đọc phần sau, đó là gói nén base64 của file tar.gz; ở file Windows mỗi dòng có "# " ở đầu); giải nén gói đó ra thư mục tạm rồi soát các script trong hooks và tools. Báo 3 dòng: có gọi mạng không · có xoá/sửa file ngoài các chỗ của gói (.claude, .toi-uu-token và bản cũ .token-diet trong thư mục người dùng, thư mục tạm, file HANDOFF.md trong thư mục đang làm) không · có đụng mật khẩu, khoá bí mật không.
4. Báo món nào trong .claude của tôi làm trùng việc với gói này. Máy Windows thì xem thêm đã có Python 3.9 trở lên chưa: thử py -3 --version rồi python --version (chỉ mở Microsoft Store hoặc báo lỗi = chưa có).
5. Tóm tắt tối đa 5 dòng rồi chờ. Tôi gõ "ok" thì cài:
- Mac/Linux: chạy file bằng bash.
- Windows: chưa có Python thì cài bằng: winget install -e --id Python.Python.3.13 --scope user --silent --accept-package-agreements --accept-source-agreements (cài xong python.exe nằm ở %LOCALAPPDATA%\Programs\Python\Python313). Rồi chạy file bằng Python đó, thêm -X utf8 ngay sau tên python.
6. Chép cho tôi các dòng ✅, ⚠️ hoặc ❌ nó in ra, rồi làm luôn theo .toi-uu-token/commands/bat-dau.md trong thư mục người dùng (chỗ ${CLAUDE_PLUGIN_ROOT} là thư mục .toi-uu-token đó).
```

</details>
