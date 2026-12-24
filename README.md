# Tối ưu token — dùng Claude lâu hết lượt

Gói chia sẻ **miễn phí**, dành cho người dùng Claude **gói trả phí từ Pro trở lên** (~600k₫/tháng) — không làm cho
tài khoản miễn phí. Hai kiểu người:
1. **Mới lên gói trả phí** (chưa quen Claude Code, không biết code): dùng đúng ngay từ đầu, Claude ít làm sai ý.
2. **Hay hết limit 5 giờ / chạm trần tuần** (Claude Code): chặn những chỗ đốt token lớn nhất, và cho bạn thấy
   cửa sổ 5 giờ đã tiêu bao nhiêu.

> **Bắt đầu ở đây:** bấm **[`CAI_DAT_1_CAU.md`](CAI_DAT_1_CAU.md)**, chọn đúng máy của bạn rồi chép 1 câu cho Claude tự soi an toàn, tự cài:
> ① có máy tính → **Câu A** · ② dùng điện thoại, có máy tính ở nhà → cũng **Câu A** (cài trên máy tính) · ③ chỉ có điện thoại → **[Câu D](CAI_DAT_1_CAU.md#không-có-máy-tính)**.
> Cài xong Claude hỏi bạn 1 câu và đo luôn — không phải thoát app, không phải gõ lệnh.

Chúng tôi không hứa con số % — mỗi máy mỗi khác. Tự đo bằng `/toi-uu-token:token-report` (lý do: `MEASUREMENT.md`).
English: `README.en.md`.

---

## 🚪 Cửa 1 — Tôi mới lên gói trả phí

👉 Bấm **[`CAI_DAT_1_CAU.md`](CAI_DAT_1_CAU.md)**:
- ① ② Có máy tính → **Câu A**, dán vào Claude Code: máy tự nhắc, tự bàn giao, làm được cả từ điện thoại (`/rc`).
  Máy **Windows**: cài WSL trước, khoảng 10 phút — xem [Cài WSL cho máy Windows](#cài-wsl-cho-máy-windows).
- ③ Chỉ có điện thoại → bấm **[Câu D](CAI_DAT_1_CAU.md#không-có-máy-tính)**, chép nguyên khối, dán vào chat mới, gửi. Không cài, không tải gì.

Đọc thêm nếu muốn (không bắt buộc): `HIEU_LUOT_3_PHUT.md` · `BAN_GIAO_COPY_PASTE.md` · `BAT_DAU_5_PHUT.md` ·
`CHUYEN_SANG_CLAUDE_CODE.md` (khi muốn chuyển sang Claude Code).

---

## 🚪 Cửa 2 — Tôi hết token nhanh

### Hiểu 1 điều trước
- **Limit tính theo TÀI KHOẢN**: một cửa sổ 5 giờ, cộng thêm một trần theo tuần. Mở chat mới hay phiên mới **không**
  cho thêm ngân sách.
- **Mỗi lượt, Claude gửi lại toàn bộ cuộc trò chuyện.** Phiên dài thì mỗi lượt sau đắt hơn lượt trước. Nên chia việc
  thành phiên ngắn, giữ phần nền nhỏ, và đừng nhét cả file to vào cuộc trò chuyện.

### Cài WSL cho máy Windows
Dùng Mac hoặc Linux thì bỏ qua mục này. Plugin chạy trên Linux, nên máy Windows cần cài WSL (một Linux nhỏ chạy
ngay trong Windows) trước. Làm 1 lần, mất khoảng 10 phút.

**Cần:** Windows 10 bản 2004 trở lên, hoặc Windows 11.

1. Bấm phím Windows, gõ `PowerShell`, chuột phải vào kết quả, chọn **Run as administrator**, rồi bấm **Yes**.
2. Dán lệnh sau rồi bấm Enter:
   ```
   wsl --install
   ```
   Đúng khi: máy tải Ubuntu về và báo cần khởi động lại.
3. Khởi động lại máy. Cửa sổ Ubuntu sẽ tự mở. Nếu không thấy, bấm phím Windows, gõ `Ubuntu` rồi mở.
4. Ubuntu hỏi tên và mật khẩu. Đặt tên viết thường, không dấu (ví dụ `lan`). Lúc gõ mật khẩu, màn hình không hiện
   gì cả, đó là bình thường: cứ gõ rồi bấm Enter. Xong khi thấy dòng có dạng `lan@may:~$`.

**Lỗi thường gặp**
- Báo `not recognized` → Windows còn cũ: vào Settings → Windows Update, cập nhật rồi làm lại bước 2.
- Lỗi có chữ `virtualization` → cần bật ảo hoá (Virtualization) trong BIOS của máy, rồi làm lại bước 2.

**Sau đó:** luôn mở Ubuntu, cài và chạy Claude Code trong cửa sổ đó, rồi làm tiếp mục cài plugin ngay dưới đây
giống hệt người dùng Mac.

### Cài vào Claude Code
**Cách dễ nhất (người mới): làm theo [`CAI_DAT_1_CAU.md`](CAI_DAT_1_CAU.md)** — chép 1 câu, Claude tự soi an toàn rồi tự cài, tự gắn thanh
trạng thái. Máy Windows: cài WSL trước, xem [mục trên](#cài-wsl-cho-máy-windows).

**Cách khác — chỉ cho người đã quen Claude Code** (khoảng 1 phút): gõ từng dòng dưới đây vào ô chat của tab **Code**
(hoặc Terminal đang chạy `claude`), gửi riêng từng dòng:
```
/plugin marketplace add Toi-uu-token/toi-uu-token
/plugin install toi-uu-token@toi-uu-token
```
Rồi mở lại Claude: dùng app → đóng hẳn app Claude rồi mở lại · dùng Terminal → gõ `/exit` rồi gõ `claude`.

**Muốn gửi cho bạn bè qua Messenger / Zalo?**
1. Gửi 2 file `dist/toi-uu-token-CAI-DAT.txt` và `CAI_DAT_1_CAU.md`.
2. Người nhận chép "Câu A" dán vào Claude Code — Claude soi an toàn, chờ "ok" rồi cài.

**Thanh trạng thái** hiện: `bước 12/40 · chat ~85 nghìn chữ · 5 giờ 42% · tuần 18% · model · effort`.
Cài bằng `CAI_DAT_1_CAU.md` thì máy tự gắn thanh này và tự giữ lịch sử 365 ngày — **bỏ qua đoạn dưới**.
Chỉ khi cài bằng `/plugin`: chép câu sau gửi Claude —
`Gắn thanh trạng thái của gói toi-uu-token (file statusline/statusline.py trong thư mục gói, tự tìm đường dẫn) vào ~/.claude/settings.json, và thêm "cleanupPeriodDays": 365 để Claude Code không xoá lịch sử sau 30 ngày.`

### Máy tự làm gì (chạy ngoài model nên tốn 0 token)
Người mới bỏ qua bảng này được: cài bằng Câu A xong là máy tự bật hết. Bảng chỉ để tra khi muốn tắt bớt một món.

| Móc | Khi nào · làm gì | Tắt riêng |
|---|---|---|
| Chặn đọc file lớn | Claude định đọc nguyên file to (>15KB) hoặc đọc lại file chưa đổi → chặn, bảo đọc từng đoạn | `TOI_UU_TOKEN_NO_BIGREAD=1` |
| Tự nén sớm | Chat dài tới khoảng 140 nghìn token → Claude tự tóm tắt rồi làm tiếp, bạn không phải gõ gì ([nói rõ hơn](#tự-nén-sớm)) | `TOI_UU_TOKEN_NO_EARLYCOMPACT=1` |
| Nhắc bàn giao | Claude làm tới 40 bước hoặc chat quá dài (150k) → Claude tự ghi bàn giao. Tự nén sớm đang bật thì bạn không phải làm gì; đang tắt thì bạn gõ `/clear` rồi `tiếp` (hoặc chỉ `t`) | `TOI_UU_TOKEN_NO_BUDGET=1` |
| Cảnh báo phiên nguội | Quay lại chat dài sau >1 giờ → báo tin kế tiếp sẽ đắt, nên bàn giao | `TOI_UU_TOKEN_NO_COLD=1` |
| Khung 5 giờ | Mỗi lần mở: khung 5 giờ còn bao lâu, đã dùng bao nhiêu so với khung thường ngày của bạn | `TOI_UU_TOKEN_NO_WINDOW=1` |
| Gõ "tiếp" là làm tiếp | Sau `/clear` (hoặc mở lại trong 12 giờ) tự nạp bàn giao → bạn chỉ gõ "tiếp" (hoặc chữ `t`) | `TOI_UU_TOKEN_NO_HANDOFFLOAD=1` |
| Lưu trước khi nén | Trước khi Claude tự nén chat thì lưu ý chính của bạn; nén xong nạp lại | `TOI_UU_TOKEN_NO_PRECOMPACT=1` |
| Chặn vòng chờ vô hạn | Chặn lệnh chờ có thể chạy mãi không dừng | `TOI_UU_TOKEN_NO_LOOPGUARD=1` |
| Nhắc "🧭 Tôi hiểu" | Tin nhắn dài → Claude tóm ý bạn ≤4 gạch trước khi làm | `TOI_UU_TOKEN_NO_RESTATE=1` |
| Soát kế hoạch | Kế hoạch thiếu 3 dòng ⚡ Vật lý · ✂️ Tối giản · ⚖️ 80/20 → Claude tự thêm | `TOI_UU_TOKEN_NO_PLANCHECK=1` |
| Nhắc hạ mức suy nghĩ | Tin ngắn, việc nhẹ mà mức suy nghĩ đang cao nhất (xhigh/max) → nhắc bạn gõ `/effort medium` (≤1 lần/45 phút) | `TOI_UU_TOKEN_NO_EFFORT=1` |
| Giao thợ rẻ | Claude sửa tới file thứ 5 trong phiên → nhắc giao phần đã rõ bước cho agent `tho` (model rẻ hơn) | `TOI_UU_TOKEN_NO_DELEGATE=1` |

### Tự nén sớm
Claude Code vốn tự tóm tắt ("nén") khi chat gần đầy. Với model có cửa sổ 1 triệu token, mặc định phải tới khoảng 370
nghìn token mới nén (có trường hợp muộn hơn), trong khi mỗi bước Claude đều đọc lại cả chat. Gói đặt `"autoCompactWindow": 170000` trong
`~/.claude/settings.json` để nén ở khoảng 140 nghìn.
- **Được:** chat không phình quá mức đó, và bạn không phải nhớ gõ `/clear` giữa việc.
- **Mất:** mỗi lần nén Claude dừng tới khoảng 1 phút và có thể sót chi tiết nhỏ (gói lưu ý chính trước, nén xong nạp lại).
  Lần nén cũng tốn token, nên có thể không lợi với việc ngắn. Anthropic khuyên để mức mặc định; gói chọn sớm hơn cho
  người hay để chat dài. Chúng tôi không hứa con số tiết kiệm nào.
- **Bạn đã tự chỉnh hoặc tự tắt tự nén** → gói giữ nguyên. Cài bằng `/plugin` thì nén sớm chỉ bật khi bạn chạy
  `/toi-uu-token:bat-dau`.
- **Tắt / bật lại:** nói với Claude "tắt nén sớm" hoặc "bật nén sớm". Có hiệu lực từ lần mở Claude sau.
- **Vì sao không dùng `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`:** [tài liệu Claude Code](https://code.claude.com/docs/en/env-vars) ghi với
  model cửa sổ 1 triệu, biến này làm cửa sổ mặc định thành 1 triệu, nên đặt 50% (khoảng 500 nghìn) lại nén muộn hơn.

### Lệnh, skill, agent
- `/toi-uu-token:bat-dau`: làm quen sau khi cài — 1 câu hỏi bạn gặp tình huống nào, đo tuần qua trên máy bạn,
  báo máy đã tự lo gì cho đúng tình huống của bạn, bạn chỉ nhớ 1 việc, gợi ý tắt móc trùng với đồ bạn đã có.
- `/handoff`: ít khi cần (máy đã tự bảo Claude ghi bàn giao) — gõ khi muốn chủ động lưu trước khi `/clear`.
- `/toi-uu-token:token-report`: báo cáo theo tuần (tốn ở đâu, 1 việc nên sửa) và giữ sổ lịch sử.
- Skill `toi-uu-token`: 12 luật, mỗi luật gồm làm gì · vì sao · số đo.
- Skill `tu-duy-claude`: nghĩ trước, làm 1 lần (🧭 · diễn giải lại + A/B · hỏi gom 1 lần · kế hoạch ≤10 dòng ·
  bỏ bớt trước khi thêm · soát 2 vòng).
- Tải riêng (không nằm trong gói): `kiem-an-toan-skill.zip` — soi skill/plugin/MCP lạ **trước khi cài**. Chỉ đọc, không chạy gói.
- Skill `dung-doi-ai` + agent `tho` (làm việc rõ bước, model rẻ) và `kiem-tra` (kiểm độc lập): dựng đội AI ≤3 vai
  cho dự án mới.

---

## Tuỳ chỉnh / tắt
Không cần chỉnh gì để dùng. Phần này cho người muốn đổi mức mặc định.

| Biến môi trường | Mặc định | Ý nghĩa |
|---|---|---|
| `TOI_UU_TOKEN_OFF=1` | – | tắt mọi móc |
| `TOI_UU_TOKEN_LANG=en` | tiếng Việt | câu máy hiện ra bằng tiếng Anh |
| `TOI_UU_TOKEN_NO_…=1` | – | tắt từng móc (bảng trên); `TOI_UU_TOKEN_NO_DONATE=1` tắt dòng ủng hộ; `TOI_UU_TOKEN_NO_DAY7=1` tắt tin cảm ơn ngày thứ 7 |
| `TOI_UU_TOKEN_BIG_BYTES` | 15000 | ngưỡng "file lớn" |
| `TOI_UU_TOKEN_REREAD_BYTES` | 4000 | ngưỡng chặn đọc lại |
| `TOI_UU_TOKEN_CALLS` / `TOI_UU_TOKEN_CTX` | 40 / 150000 | mốc nhắc bàn giao |
| `TOI_UU_TOKEN_COLD_MIN` / `TOI_UU_TOKEN_COLD_CTX` | 60 / 50000 | phiên nguội: phút nghỉ / ngữ cảnh tối thiểu |
| `TOI_UU_TOKEN_RESTATE_CHARS` | 150 | tin dài bao nhiêu ký tự thì nhắc 🧭 |
| `TOI_UU_TOKEN_PLAN_STRICT=1` | – | soát kế hoạch chuyển sang CHẶN thay vì nhắc |
| `TOI_UU_TOKEN_HOME` | `~/.claude/toi-uu-token` | nơi lưu bộ đệm và bản lưu trước khi nén |

Cần Python 3.9+ (chỉ thư viện chuẩn). Chạy trên macOS/Linux; máy Windows cài WSL trước theo mục [Cài WSL cho máy Windows](#cài-wsl-cho-máy-windows).

## Kết quả đo — nói thật
Trên máy một người dùng Claude Code nặng, token quy đổi mỗi lượt gọi công cụ giảm khoảng **30%**: 21,9k → 15,3k,
đo cùng một cách, so 14/09–14/10 với 03–09/12/2026. Một phần mức giảm đến từ việc đổi model và đổi loại việc, không
riêng do luật. Nếu chỉ tính trong cùng một dự án thì giảm 4%.

Bản trước ghi −76%. Con số đó đã được kiểm lại, sai do lấy mốc từ một nguồn đếm trùng, nên đã **rút lại**.
Chi tiết ở `MEASUREMENT.md`.

## 💛 Ủng hộ
Gói này miễn phí và sẽ luôn miễn phí. Nếu nó giúp bạn dùng Claude lâu hơn, bạn có thể ủng hộ tuỳ tâm:
- Trong nước, quét mã VietQR (Techcombank, mọi app ngân hàng quét được):

  <img src="assets/vietqr.jpg" alt="VietQR ủng hộ" width="260">

- Từ nước ngoài, Ko-fi: *(sắp có)*

Ngày thứ 7 sau khi cài, máy hiện 1 tin cảm ơn duy nhất (giới thiệu [Mức 2](https://github.com/Toi-uu-token/toi-uu-token-muc2) + dòng ủng hộ). `/toi-uu-token:token-report` chỉ nhắc tới ủng hộ đúng 1 dòng, khi chính máy bạn đo thấy giảm ≥30%, tối đa 1 lần mỗi 30 ngày.
Tắt bằng `TOI_UU_TOKEN_NO_DONATE=1`.

## An toàn & riêng tư
- Không gọi mạng. Các móc chỉ đọc lịch sử phiên trên máy bạn.
- Mã nguồn mở, giấy phép MIT. Câu A bắt chính Claude của bạn đọc file cài trước (có gọi mạng / xoá file / đụng mật khẩu không) rồi mới cài.

## Kiểm · Gỡ
- Kiểm: `python3 tests/test_hooks.py` · `python3 tests/test_nen_som.py`
- Gỡ:
  - Nếu cài bằng plugin: `/plugin uninstall toi-uu-token`, rồi xoá dòng `"autoCompactWindow": 170000` trong `~/.claude/settings.json` (nếu có).
  - Nếu cài bằng file .txt: `bash ~/.toi-uu-token/tools/uninstall.sh`.
  - Xoá dòng `statusLine` nếu bạn đã tự thêm.
  - Sổ token nằm ở `~/.claude/token-ledger.csv`, xoá tuỳ ý.
