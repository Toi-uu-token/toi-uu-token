# Bàn giao bằng chép–dán: sang chat mới mà không mất gì

> Chat càng dài, mỗi tin càng tốn lượt (xem `HIEU_LUOT_3_PHUT.md`). Cách chữa: nhờ Claude tóm lại trong 10 dòng,
> rồi dán sang chat mới. Chỉ 1 lần chép, 1 lần dán.
>
> - **Claude Code + gói Tối ưu token:** khỏi đọc trang này — chat dài thì Claude tự ghi bàn giao và tự tóm tắt; chỉ khi bạn nghỉ hơn 1 giờ rồi quay lại, máy mới khuyên gõ `/clear` rồi `tiếp` (hoặc chỉ `t`).
> - **App chat đã dán Câu D** (`CAI_DAT_1_CAU.md`): Claude tự viết khối BÀN GIAO khi chat dài → bấm Copy → dán sang chat mới.
> - Chưa dán Câu D → làm 3 bước dưới.

## Khi nào nên bàn giao
- Chat đã được khoảng **40 tin**.
- Bạn chuyển sang một việc khác hẳn.
- Claude bắt đầu quên điều bạn đã dặn.

## 3 bước

**Bước 1 — Chép câu dưới đây, dán vào cuối chat cũ, gửi:**

```
Tóm tắt việc đã xong và việc còn lại để tôi dán sang chat mới. Tối đa 10 dòng: mục tiêu · đã xong · số liệu và quyết định quan trọng · việc tiếp theo · điều cần tránh. Dòng đầu ghi: "Đây là bàn giao từ chat trước — đọc xong làm tiếp việc tiếp theo." Đặt bản tóm tắt trong MỘT khối code để tôi chép một lần.
```

**Bước 2 — Bấm nút Copy** ở góc khối Claude vừa viết.

**Bước 3 — Mở chat mới** (cùng Project, nếu bạn dùng Project) → dán → gửi. Xong.

## Không muốn nhớ câu trên?
Làm 1 lần, dùng mãi — chọn 1 trong 2:
- Dán mẫu hướng dẫn trong `BAT_DAU_5_PHUT.md` vào Project: chat dài khoảng 40 tin là Claude tự đề nghị viết bản bàn giao.
- Hoặc tải lên skill `dist/tu-duy-claude-skill.zip` (cách tải: `BAT_DAU_5_PHUT.md`, bước 2): Claude cũng tự nhắc và in sẵn khối để bạn chép.

## Vì sao đỡ tốn
Chat mới bắt đầu bằng 10 dòng thay vì cả 40 tin cũ, nên mỗi tin sau đó Claude phải đọc ít hơn hẳn.
