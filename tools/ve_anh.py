#!/usr/bin/env python3
"""Vẽ 4 ảnh dọc (1080 px, chữ ≥32 px) cho 3 trang người mới → dist/anh/*.png.

Cách chạy: python3 tools/ve_anh.py   (cần Google Chrome + Pillow; đổi đường Chrome bằng biến CHROME)
Sửa chữ trong ảnh: sửa ANH bên dưới, chạy lại. Nội dung phải khớp HIEU_LUOT_3_PHUT.md, BAN_GIAO_COPY_PASTE.md,
CHUYEN_SANG_CLAUDE_CODE.md.
"""
import html, os, subprocess, sys, tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'dist', 'anh')
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
NEN = (251, 247, 240)  # màu nền trang, dùng để cắt phần thừa phía dưới

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;background:#FBF7F0;font-family:-apple-system,"Helvetica Neue",Arial,sans-serif;color:#1F1F1F}
.wrap{padding:64px 56px 64px}
h1{font-size:64px;line-height:1.15;font-weight:800}
.sub{font-size:36px;color:#5A5048;margin-top:16px;line-height:1.35}
.card{background:#fff;border-radius:28px;padding:36px 40px;margin-top:32px;box-shadow:0 3px 0 #EDE4D8}
.card h2{font-size:44px;line-height:1.2;display:flex;align-items:center;gap:20px}
.n{flex:none;width:64px;height:64px;border-radius:50%;background:#D97757;color:#fff;font-size:36px;
   display:flex;align-items:center;justify-content:center;font-weight:800}
.card p,.card li{font-size:36px;line-height:1.42;margin-top:14px}
.card ul{padding-left:46px}
b{color:#B4532F}
.box{background:#F3EEE6;border:3px dashed #D97757;border-radius:20px;padding:26px 30px;font-size:34px;
     line-height:1.45;margin-top:18px}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:18px}
.chip{background:#FDE7DC;border-radius:40px;padding:10px 26px;font-size:34px}
.foot{margin-top:44px;font-size:42px;font-weight:800;text-align:center;line-height:1.3}
.brand{margin-top:14px;font-size:32px;color:#8A7F74;text-align:center}'''

THUONG_HIEU = 'Tối ưu token — dùng Claude lâu mới hết lượt'


def the(so, tieu_de, than):
    """Một thẻ: số tròn + tiêu đề + thân (HTML đã soạn sẵn)."""
    n = f'<span class="n">{so}</span>' if so else ''
    return f'<div class="card"><h2>{n}<span>{tieu_de}</span></h2>{than}</div>'


def ds(*dong):
    return '<ul>' + ''.join(f'<li>{d}</li>' for d in dong) + '</ul>'


def hop(chu):
    return f'<div class="box">{html.escape(chu)}</div>'


CAU_A_NGAN = ('Cài giúp tôi gói "Tối ưu token" từ file toi-uu-token-CAI-DAT trong Tải về. '
              'Soi an toàn trước, báo món trùng, chờ tôi gõ "ok" mới cài. (Câu đầy đủ: tin nhắn chữ đi kèm)')

ANH = {
    '0-bat-dau': ('Bạn làm việc trên máy tính hay điện thoại?', 'Chọn 1 dòng — mỗi dòng chỉ 1 việc', [
        the(1, 'Có máy tính', '<p>Tải file cài về máy tính. Chép <b>nguyên tin nhắn chữ</b> đi kèm → mở app Claude, '
            'tab <b>Code</b> → dán, gửi.</p><p>Claude <b>soi file trước</b> rồi chờ bạn gõ <b>ok</b>. Claude xin phép '
            'vài lần (nút <b>Allow / Cho phép</b>) — cứ bấm cho phép.</p>'),
        the(2, 'Chỉ có điện thoại', '<p>Không cần cài: chép <b>Câu D</b> trong CAI_DAT_1_CAU.md, dán vào chat mới, gửi.</p>'),
        the('', 'Cài xong', '<p>Claude hỏi bạn <b>1 câu</b> rồi đo luôn trên máy bạn. Từ lần sau cứ làm tiếp; '
            'nghỉ <b>hơn 1 giờ</b> quay lại thì máy nhắc cách đỡ tốn.</p>'),
    ], 'Gói trả phí từ Pro trở lên · Ra ngoài vẫn dùng được (/rc): xem CAI_DAT_1_CAU.md'),
    '1-hieu-luot': ('Hiểu lượt Claude trong 3 phút', 'Vì sao hay bị hết lượt — và làm gì để dùng lâu hơn', [
        the(1, 'Lượt tính theo TÀI KHOẢN',
            '<p>Khung <b>5 giờ</b> + trần <b>theo tuần</b>. Web, điện thoại, máy tính, Claude Code dùng chung.</p>'
            '<p>Mở chat mới <b>không</b> được thêm lượt.</p>'),
        the(2, 'Chat dài = đắt',
            '<p>Mỗi tin bạn gửi, Claude <b>đọc lại cả cuộc chat</b> từ đầu — như phải kể lại cả câu chuyện.</p>'
            '<p>Tin thứ 60 tốn hơn tin thứ 5 rất nhiều.</p>'),
        the(3, 'Xem còn bao nhiêu', '<p><b>Cài đặt (Settings) → Usage</b>: đã dùng bao nhiêu, mấy giờ mở lại.</p>'),
        the(4, 'Hết lượt thì sao?', ds(
            'Chờ giờ mở lại — không mất gì.',
            'Ngày thường <b>19h tối – 2h sáng</b> (giờ VN) bị siết hơn → việc nặng làm ban ngày.',
            'Khi máy nhắc → <b>bàn giao</b> sang chat mới.')),
        the(5, 'Dấu hiệu đang đốt lượt', ds(
            'Chat đã dài mà chưa bàn giao',
            'Dán cả tài liệu khi chỉ cần 1 đoạn',
            'Hỏi lại vì câu đầu chưa rõ ý',
            'Bắt viết lại cả bài để sửa 1 câu',
            'Dùng model mạnh nhất cho câu dễ')),
    ], 'Nhớ 1 câu: chat càng gọn, lượt càng bền.'),
    '2-ban-giao': ('Bàn giao: chỉ cần gõ "tiếp"', 'Sang phiên mới mà không mất gì', [
        the('', 'Khi nào?', '<div class="chips"><span class="chip">Khi máy nhắc</span>'
            '<span class="chip">Đổi sang việc khác</span><span class="chip">Claude bắt đầu quên</span></div>'),
        the(1, 'Claude Code (đã cài gói) — tự động', ds(
            'Chat dài: Claude <b>tự ghi</b> bàn giao, <b>tự tóm tắt</b> rồi làm tiếp',
            'Nghỉ <b>hơn 1 giờ</b> quay lại: máy nhắc, bạn gõ <b>bàn giao</b>',
            'Rồi gõ <b>/clear</b>',
            'Gõ <b>tiếp</b> — Claude tự đọc bàn giao, làm tiếp')),
        the(2, 'App chat (đã dán Câu D)', ds(
            'Chat dài → Claude <b>tự viết</b> khối BÀN GIAO',
            'Bấm <b>Copy</b> ở góc khối',
            'Mở chat mới → dán → gửi',
            'Bàn giao mang sẵn 4 điều của Câu D — không phải dán lại')),
    ], 'Phiên mới = lượt bền hơn.'),
    '3-claude-code': ('Chuyển sang Claude Code', 'Claude tự bàn giao, khỏi chép dán · gói trả phí, có máy tính', [
        the('', 'Được gì cho công việc?', ds(
            '📁 Làm <b>thẳng trên file</b> trong 1 thư mục — hết chép dán',
            '🔄 Chat đầy → Claude <b>tự tóm tắt, làm tiếp</b>',
            '📝 Dặn 1 lần vào <b>CLAUDE.md</b>, lần sau tự nhớ',
            '⭕ Vòng tròn nhỏ cho biết <b>đã dùng bao nhiêu lượt</b>',
            '📱 Làm <b>từ điện thoại</b>, ở bất cứ đâu: gõ <b>/rc</b>')),
        the(1, 'Tải app Claude máy tính', '<p><b>claude.com/download</b> → mở → đăng nhập tài khoản đang dùng.</p>'),
        the(2, 'Tab Code → chọn thư mục', '<p>Chọn <b>Local</b> → nút thư mục → <b>Open folder…</b> → '
            'thư mục công việc.</p>'),
        the(3, 'Gõ việc như chat thường', '<p>Claude xin phép sửa file / chạy lệnh → đọc qua → bấm cho phép.</p>'),
        the('', 'Thêm gói Tối ưu token (tuỳ chọn, Mac / Windows)',
            '<p>Tải <b>toi-uu-token-CAI-DAT.txt</b> về Downloads, rồi dán vào tab Code:</p>'
            + hop(CAU_A_NGAN)
            + '<p>Gõ "ok" → Claude cài rồi hỏi bạn 1 câu. Xong.</p>'),
    ], 'Không cần biết code, không cài thêm công cụ.'),
}


def trang(tieu_de, phu, the_list, cuoi):
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="wrap"><h1>{tieu_de}</h1><div class="sub">{phu}</div>{"".join(the_list)}'
            f'<div class="foot">{cuoi}</div><div class="brand">{THUONG_HIEU}</div></div></body></html>')


def cat_duoi(path):
    """Cắt phần nền thừa phía dưới, chừa 64 px."""
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    y = h - 1
    while y > 0 and all(px[x, y] == NEN for x in range(0, w, 6)):
        y -= 1
    im.crop((0, 0, w, min(h, y + 64))).save(path, optimize=True)
    return w, min(h, y + 64)


def main():
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='ve_anh_')
    for ten, (tieu_de, phu, the_list, cuoi) in ANH.items():
        src = os.path.join(tmp, ten + '.html')
        with open(src, 'w', encoding='utf-8') as f:
            f.write(trang(tieu_de, phu, the_list, cuoi))
        png = os.path.join(OUT, ten + '.png')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                        f'--user-data-dir={os.path.join(tmp, "chrome")}', '--force-device-scale-factor=1',
                        '--window-size=1080,5200', f'--screenshot={png}', 'file://' + src],
                       check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        w, h = cat_duoi(png)
        print(f'{png}  {w}x{h}')


if __name__ == '__main__':
    sys.exit(main())
