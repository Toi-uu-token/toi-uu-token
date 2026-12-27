# Cài "Tối ưu token" trên Windows: dán 1 câu, Claude tự cài

Miễn phí, cho Claude **gói Pro trở lên**. Không cần quyền quản trị, không phải khởi động lại máy.

Bấm nút **Copy** ở góc khung, dán vào **Claude Code** trên máy tính, gửi:
```
Cài giúp tôi gói ở link này: https://github.com/Toi-uu-token/toi-uu-token/blob/main/CAI_DAT_1_CAU.md
```
Claude hỏi thì bấm **Cho phép (Allow)**. Cuối cùng nó tóm tắt rồi chờ bạn: thấy ổn thì gõ `ok`. Hiện 4 dấu ✅ là xong.

**Claude Code ở đâu?** Mở app Claude trên máy tính ([tải ở đây](https://claude.com/download)), bấm chữ **Code**, chọn **Local** và một thư mục
bất kỳ, ví dụ Documents. Quen dùng terminal thì mở PowerShell, gõ `claude`.

**Gặp lỗi**
- Claude báo không có `winget` → tải Python ở [python.org/downloads](https://www.python.org/downloads/), cài xong gửi lại câu trên.
- Lỗi khác → chụp màn hình gửi người đã giới thiệu gói cho bạn.

**Muốn gỡ:** gửi trong Claude Code: `Gỡ gói Tối ưu token giúp tôi: chạy tools\go_windows.py trong thư mục .toi-uu-token của tôi bằng Python`
