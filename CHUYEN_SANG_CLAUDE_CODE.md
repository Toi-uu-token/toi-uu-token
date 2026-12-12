# Chuyển sang Claude Code: Claude tự bàn giao, khỏi chép dán

> Dành cho người dùng gói trả phí (Pro, Max…) có máy tính. Không cần biết code, không phải cài thêm công cụ —
> Claude Code nằm sẵn trong app Claude cho máy tính.

## Có ích gì cho công việc của bạn
- **Làm thẳng trên file của bạn:** chọn 1 thư mục (ví dụ "Báo cáo tháng 12"). Claude tự mở, đọc, sửa và lưu file
  trong đó (văn bản, PDF, ảnh, bảng CSV…). Không còn chép dán từng đoạn vào chat.
- **Tự bàn giao:** chat đầy thì Claude **tự tóm tắt rồi làm tiếp**. Bạn không phải làm gì.
- **Nhớ luật của bạn:** dặn 1 lần vào file `CLAUDE.md` trong thư mục (cứ nói "ghi điều này vào CLAUDE.md"),
  lần nào mở lại Claude cũng tự đọc.
- **Thấy lượt còn lại:** bấm vòng tròn nhỏ trong app để xem đã dùng bao nhiêu.

## Chuyển trong 3 bước (khoảng 3 phút)
1. Tải app **Claude cho máy tính** ở claude.com/download → mở → đăng nhập tài khoản đang dùng.
2. Bấm tab **Code** trên cùng thanh bên trái. Ở hàng dưới ô chat: chọn **Local**, rồi bấm nút thư mục →
   **Open folder…** → chọn thư mục công việc.
3. Gõ việc cần làm như chat bình thường. Khi Claude xin phép sửa file hay chạy lệnh: đọc qua rồi bấm cho phép.

## Thêm gói "Tối ưu token" (tuỳ chọn, máy Mac, 1 câu)
Gói thêm: chặn Claude đọc nguyên file quá lớn · nhắc bàn giao đúng lúc · lưu bối cảnh trước khi tóm tắt để không
sót chi tiết.
1. Tải file `toi-uu-token-CAI-DAT.txt` về thư mục **Tải về** (Downloads). Chỉ dùng file từ nguồn bạn tin.
2. Mở `CAI_DAT_1_CAU.md`, chép nguyên khối **Câu A**, dán vào tab Code, gửi. Claude tự soi file có an toàn không,
   báo món trùng với đồ bạn đã có, rồi chờ bạn.
3. Gõ "ok" → bấm cho phép khi Claude xin chạy lệnh. Xong thì thoát app, mở lại, gõ `/toi-uu-token:bat-dau`.

Máy hỏi cài "Command Line Tools"? Bấm **Cài đặt**, chờ xong rồi gửi lại câu ở bước 2.

## Vẫn thích app chat thường?
Không sao — dùng `BAN_GIAO_COPY_PASTE.md`: 1 lần chép, 1 lần dán.
