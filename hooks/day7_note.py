#!/usr/bin/env python3
"""toi-uu-token: one thank-you note, shown ONCE, at the first session start ≥7 days after install (SessionStart startup).

Says how to see your own savings, what Mức 2 (Level 2) adds, and that support is optional. Zero model tokens, never blocks.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_DAY7=1 (TOI_UU_TOKEN_NO_DONATE=1 drops the support line only).
State: TOI_UU_TOKEN_HOME (default ~/.claude/toi-uu-token)/installed-at · day7-shown
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import noi, vi  # noqa: E402

DAYS = 7
QR = 'https://raw.githubusercontent.com/Toi-uu-token/toi-uu-token/main/assets/vietqr.jpg'
REPO = 'https://github.com/Toi-uu-token/toi-uu-token'
REPO2 = 'https://github.com/Toi-uu-token/toi-uu-token-muc2'


def home():
    return os.environ.get('TOI_UU_TOKEN_HOME') or os.path.expanduser('~/.claude/toi-uu-token')


def note(donate=True):
    lines_vi = [
        '💛 Tối ưu token — bạn đã dùng được 7 ngày. Cảm ơn bạn!',
        '• Xem chính máy bạn tiết kiệm bao nhiêu, gõ:  /toi-uu-token:token-report',
        '• Mức 2 (miễn phí, cài thêm) — cho ai hay phải "trông" Claude từng bước:',
        '  ① Sổ nhắc việc: dặn 1 lần, tới hạn Claude tự nhắc — khỏi tự nhớ, khỏi dặn lại.',
        '  ② Chỉ hỏi câu không quay lại được (xoá, tiền, gửi ra ngoài); câu khác Claude tự chọn, tối báo bạn.',
        '  ③ Điều khiển từ điện thoại: giao việc, nhận file khi không ngồi máy.',
        '  ④ Tổng kết 1 tin/ngày: xong gì · dở gì · cần bạn quyết gì — trả lời "1A 2B" là xong.',
        '  ⑤ Dặn "từ nay …" 1 lần → mọi dự án cùng theo.',
        '  → Bớt số lần phải chạm Claude chỉ để nó chạy tiếp. Xem/cài: ' + REPO2,
    ]
    lines_en = [
        '💛 toi-uu-token — 7 days in. Thank you!',
        '• See what your own machine saved:  /toi-uu-token:token-report',
        '• Level 2 (free add-on), for people who babysit Claude step by step: date reminders · asks only about',
        '  irreversible steps · drive it from your phone · one daily summary · say a rule once, every project follows. ' + REPO2,
    ]
    if donate:
        lines_vi.append('• Nếu thấy tiết kiệm token có ích, giải quyết được phần nào vấn đề của bạn, bạn có thể ủng hộ '
                        'tuỳ hỉ qua VietQR: ' + QR + ' — không ủng hộ cũng hoàn toàn ổn, một ⭐ GitHub là quý lắm rồi.')
        lines_en.append('• If it helped, optional support (VietQR): ' + QR + ' — a GitHub ⭐ is just as welcome.')
    lines_vi.append('(Tin này chỉ hiện 1 lần.)')
    lines_en.append('(Shown once.)')
    return vi('\n'.join(lines_vi), '\n'.join(lines_en))


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_DAY7') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    if ev.get('source') != 'startup':
        return
    h = home()
    inst, shown = os.path.join(h, 'installed-at'), os.path.join(h, 'day7-shown')
    try:
        os.makedirs(h, exist_ok=True)
        if not os.path.exists(inst):
            open(inst, 'w').write(str(int(time.time())))
            return
        if os.path.exists(shown) or time.time() - os.path.getmtime(inst) < DAYS * 86400:
            return
        open(shown, 'w').write(str(int(time.time())))
    except OSError:
        return
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext':
                      '[toi-uu-token] One-time note (show it once, then carry on with what the user asks).' +
                      noi(note(os.environ.get('TOI_UU_TOKEN_NO_DONATE') != '1'))}}, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
