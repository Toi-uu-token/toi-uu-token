# Cài "Tối ưu token" trên Windows

Cho người dùng Claude **gói trả phí, từ Pro trở lên**. Chép 1 câu, Claude tự cài. Không cần quyền quản trị, không phải khởi động lại máy.

1. Mở **app Claude** trên máy tính (chưa có thì tải ở [claude.com/download](https://claude.com/download) rồi đăng nhập).
   Bấm tab **Code** → chọn **Local** → chọn một thư mục bất kỳ, ví dụ Documents.
2. Bấm nút **Copy** ở góc khung dưới đây, dán vào ô chat, gửi. Claude hỏi xin phép thì bấm **Allow / Cho phép**.
3. Claude báo kết quả soi an toàn rồi **dừng chờ bạn**. Thấy ổn thì gõ `ok`. Hiện 4 dấu ✅ là xong.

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

**Xong rồi thì sao?** Mở một phiên mới là máy tự chạy: chặn Claude đọc nguyên file lớn, tự tóm tắt khi chat dài, nhắc khi
bạn quay lại chat cũ sau hơn 1 giờ. Bạn không phải nhớ lệnh nào.

**Muốn gỡ:** gửi trong tab Code: `Gỡ gói Tối ưu token giúp tôi: chạy tools\go_windows.py trong thư mục .toi-uu-token của tôi bằng Python`

**Gặp lỗi**
- Claude báo không có `winget` → tải Python ở [python.org/downloads](https://www.python.org/downloads/), cài xong gửi lại câu trên.
- Lỗi khác → chụp màn hình gửi người đã giới thiệu gói cho bạn.
