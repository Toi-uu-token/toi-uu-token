#!/usr/bin/env python3
"""Build dist/toi-uu-token-CAI-DAT.txt: one self-extracting bash installer (plain .txt so Messenger accepts it).

Packs every git-tracked file except dist/ builds into a base64 tar.gz appended after the __GOI__ marker.
Run: python3 tools/build_installer.py
"""
import base64, hashlib, io, os, subprocess, sys, tarfile, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'dist', 'toi-uu-token-CAI-DAT.txt')
OUT_WIN = os.path.join(ROOT, 'dist', 'toi-uu-token-CAI-DAT-WINDOWS.py')
TIN_WIN = os.path.join(ROOT, 'dist', 'toi-uu-token-TIN-NHAN-WINDOWS.txt')
TIN = os.path.join(ROOT, 'dist', 'toi-uu-token-TIN-NHAN.txt')
TIN_MO = ('Gửi bạn gói "Tối ưu token" cho Claude (gói Pro trở lên, cài trên máy tính): tải file toi-uu-token-CAI-DAT.txt '
          'kèm theo về máy, mở app Claude → tab Code, rồi chép NGUYÊN tin nhắn này dán vào và gửi.')
TIN_CUOI = 'Claude sẽ xin phép vài lần (nút Allow / Cho phép) — cứ bấm cho phép.'

TEMPLATE = r'''#!/usr/bin/env bash
# toi-uu-token — bộ cài cho Claude Code (1 file, không cần mạng).
# Cách cài dễ nhất: chép tin nhắn chữ (toi-uu-token-TIN-NHAN.txt = Câu A) dán vào tab Code — Claude soi an toàn file này trước,
#   chờ bạn gõ "ok" rồi mới cài. (Hoặc tự chạy:  bash ~/Downloads/toi-uu-token-CAI-DAT.txt)
# Chạy lại file này = cập nhật. Gỡ: bash ~/.toi-uu-token/tools/uninstall.sh
# Chỉ chạy file nhận từ người bạn tin. File này không gọi mạng; xem mã ngay bên dưới.
set -euo pipefail
SHA="__SHA__"
DEST="${TOI_UU_TOKEN_HOME:-$HOME/.toi-uu-token}"
SELF="$0"
say() { printf '%s\n' "$*"; }
# Claude Code trên web (Cloud): máy chủ không phải máy bạn, cài ở đây mất khi phiên kết thúc → dừng, 0 ghi.
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ]; then
  say "❌ Đây là Claude Code trên web (Cloud), không phải máy của bạn — cài ở đây sẽ mất khi phiên kết thúc."
  say "   Cài trên máy tính: mở app Claude → tab Code → chọn Local, rồi dán lại tin nhắn cài."
  exit 2
fi
# Git Bash trên Windows: máy thường không có python3, móc sẽ hỏng → dùng bộ cài riêng cho Windows.
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*)
  say "❌ Máy này là Windows. Dùng câu cài cho Windows: https://github.com/Toi-uu-token/toi-uu-token/blob/main/CAI_WINDOWS.md"; exit 2;; esac
# macOS chưa có Command Line Tools: /usr/bin/python3 là bản giả (chỉ bật hộp hỏi cài) → command -v vẫn qua; phải chạy thử.
python3 -c 'import sys' >/dev/null 2>&1 || { say "❌ Máy chưa có python3 chạy được. Mac: nếu hiện hộp hỏi cài Command Line Tools → bấm Cài (Install), chờ xong rồi cài lại (hoặc chạy  xcode-select --install )."; exit 1; }
CLAUDE_BIN="$(command -v claude || true)"
# App Claude máy tính (tab Code) không đặt lệnh claude vào PATH → dùng chính bản Claude Code đang chạy câu cài này.
if [ -z "$CLAUDE_BIN" ] && [ -x "${CLAUDE_CODE_EXECPATH:-}" ]; then CLAUDE_BIN="$CLAUDE_CODE_EXECPATH"; fi
[ -n "$CLAUDE_BIN" ] || { say "❌ Không thấy Claude Code. Mở tab Code trong app Claude máy tính rồi gửi:  cài giúp tôi: bash $SELF"; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
python3 - "$SELF" "$TMP/goi.tgz" "$SHA" <<'PY'
import base64, hashlib, sys
src, out, sha = sys.argv[1:]
txt = open(src, encoding='utf-8').read()
data = base64.b64decode(''.join(txt.split('\n__GOI__\n', 1)[1].split()))
if hashlib.sha256(data).hexdigest() != sha:
    sys.exit('❌ File bị hỏng khi gửi (mã kiểm tra không khớp). Xin người gửi gửi lại file.')
open(out, 'wb').write(data)
PY
rm -rf "$DEST.new"; mkdir -p "$DEST.new"
tar xzf "$TMP/goi.tgz" -C "$DEST.new"
rm -rf "$DEST"; mv "$DEST.new" "$DEST"
say "✅ 1/4 Giải nén vào $DEST"

"$CLAUDE_BIN" plugin marketplace add "$DEST" >/dev/null 2>&1 || "$CLAUDE_BIN" plugin marketplace update toi-uu-token >/dev/null 2>&1 || true
# Dọn bản cũ tên "token-diet" (≤0.3) để không chạy trùng 2 bộ móc.
for mk in token-diet token-diet-local; do
  "$CLAUDE_BIN" plugin uninstall "token-diet@$mk" -s user -y >/dev/null 2>&1 || true
  "$CLAUDE_BIN" plugin marketplace remove "$mk" >/dev/null 2>&1 || true
done
rm -rf "$HOME/.token-diet" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache/token-diet" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache/token-diet-local"
"$CLAUDE_BIN" plugin uninstall toi-uu-token@toi-uu-token-local -s user -y >/dev/null 2>&1 || true
"$CLAUDE_BIN" plugin marketplace remove toi-uu-token-local >/dev/null 2>&1 || true
"$CLAUDE_BIN" plugin uninstall toi-uu-token@toi-uu-token -s user -y >/dev/null 2>&1 || true
if "$CLAUDE_BIN" plugin install toi-uu-token@toi-uu-token -s user >/dev/null 2>&1; then
  say "✅ 2/4 Cài móc: chặn đọc file lớn · nhắc bàn giao · tự nạp bàn giao sau /clear · báo khung 5 giờ · lưu trước khi nén"
else
  say "⚠️ 2/4 Cài plugin tự động không được. Trong Claude Code gõ 2 lệnh:"
  say "     /plugin marketplace add $DEST"
  say "     /plugin install toi-uu-token@toi-uu-token"
fi

python3 "$DEST/tools/settings_merge.py" "$DEST"

mkdir -p "$TMP/t"   # tự kiểm ghi vào thư mục tạm riêng, xoá cùng $TMP khi xong
if TMPDIR="$TMP/t" python3 "$DEST/tests/test_hooks.py" >"$TMP/test.log" 2>&1; then
  say "✅ 4/4 Tự kiểm: $(grep -Eo 'Ran [0-9]+' "$TMP/test.log" | grep -Eo '[0-9]+' | head -1) bài, đạt hết"
else
  say "⚠️ 4/4 Tự kiểm có ca lỗi — gửi file $DEST/test.log cho người gửi gói"; cp "$TMP/test.log" "$DEST/test.log"
fi
say ""
say "👉 Cài xong. Từ lần mở Claude Code tới, các móc tự chạy — không phải làm gì thêm."
if [ -n "${CLAUDECODE:-}" ]; then   # đang chạy trong Claude Code (Câu A) → Claude tự hỏi tiếp, đừng gõ lại
  say "   Claude sẽ hỏi bạn 1 câu ngay bây giờ (lần sau muốn làm lại: gõ /toi-uu-token:bat-dau)"
else
  say "   Mở Claude Code, gõ /toi-uu-token:bat-dau (1 câu hỏi + đo trên máy bạn → máy tự lo phần trúng chỗ)"
fi
say "📱 Làm từ điện thoại: trong Claude Code gõ /rc → app Claude trên điện thoại → tab Code."
exit 0
__GOI__
'''


def tracked_files():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    extra = ['tools/build_installer.py', 'tools/settings_merge.py', 'tools/uninstall.sh', 'tools/cai_windows.py',
             'tools/go_windows.py', 'HUONG_DAN.txt']
    files = sorted(set(out.split()) | {f for f in extra if os.path.exists(os.path.join(ROOT, f))})
    # TOM_TAT_CHO_LONG.md, phat_hanh.sh = đồ nội bộ của người làm gói (có tên tài khoản), không gửi người dùng
    noi_bo = ('TOM_TAT_CHO_LONG.md', 'tools/phat_hanh.sh')
    return [f for f in files if not f.startswith(('dist/', 'extras/')) and f not in noi_bo]


def check_hooks_packed(files):
    """Mọi script hooks.json gọi phải nằm trong gói (11/12: handoff_load.py chưa git add → bộ cài thiếu móc)."""
    import re
    with open(os.path.join(ROOT, 'hooks', 'hooks.json'), encoding='utf-8') as f:
        refs = set(re.findall(r'hooks/([\w-]+\.py)', f.read()))
    miss = sorted(r for r in refs if 'hooks/' + r not in files)
    if miss:
        sys.exit('THIẾU trong gói (chưa git add?): ' + ', '.join(miss))


def main():
    check_hooks_packed(set(tracked_files()))
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        for f in tracked_files():
            info = tar.gettarinfo(os.path.join(ROOT, f), arcname=f)
            info.uid = info.gid = 0; info.uname = info.gname = ''; info.mtime = 0
            with open(os.path.join(ROOT, f), 'rb') as fh:
                tar.addfile(info, fh)
    data = buf.getvalue()
    sha = hashlib.sha256(data).hexdigest()
    b64 = base64.b64encode(data).decode()
    body = '\n'.join(b64[i:i + 76] for i in range(0, len(b64), 76))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(TEMPLATE.replace('__SHA__', sha) + body + '\n')
    print(f'{OUT}  {os.path.getsize(OUT):,} bytes  {len(tracked_files())} files  sha256 {sha[:12]}')
    mau = open(os.path.join(ROOT, 'tools', 'cai_windows.py'), encoding='utf-8').read()
    assert mau.count("SHA = '__SHA__'") == 1
    with open(OUT_WIN, 'w', encoding='utf-8', newline='\n') as f:
        f.write(mau.replace("SHA = '__SHA__'", f"SHA = '{sha}'") + '\n# __GOI__\n' + '\n'.join('# ' + d for d in body.split('\n')) + '\n')
    print(f'{OUT_WIN}  {os.path.getsize(OUT_WIN):,} bytes')
    for skill in APP_SKILLS:
        build_skill_zip(skill)
    for skill in EXTRA_SKILLS:
        build_skill_zip(skill, base='extras')
    import shutil
    shutil.copyfile(os.path.join(ROOT, 'HUONG_DAN.txt'), os.path.join(ROOT, 'dist', 'toi-uu-token-HUONG-DAN.txt'))
    build_tin_nhan()


def cau_a():
    """Khối ``` đầu tiên dưới '## Câu A' trong CAI_DAT_1_CAU.md — 1 nguồn duy nhất cho md, tin nhắn và test."""
    md = open(os.path.join(ROOT, 'CAI_DAT_1_CAU.md'), encoding='utf-8').read()
    sau = md.split('## Câu A', 1)[1]
    return sau.split('```\n', 1)[1].split('\n```', 1)[0].strip()


def cau_w():
    """Khối ``` đầu tiên trong CAI_WINDOWS.md — 1 nguồn duy nhất cho trang, tin nhắn và test."""
    return open(os.path.join(ROOT, 'CAI_WINDOWS.md'), encoding='utf-8').read().split('```\n', 1)[1].split('\n```', 1)[0].strip()


def build_tin_nhan():
    """dist/toi-uu-token-TIN-NHAN.txt: chữ thuần để dán Zalo/Messenger (không ``` hay **), người nhận chép nguyên tin."""
    a = cau_a()
    txt = f'{TIN_MO}\n\n{a}\n\n{TIN_CUOI}\n'
    assert '```' not in txt and '**' not in txt, 'tin nhắn lẫn markdown'
    with open(TIN, 'w', encoding='utf-8') as f:
        f.write(txt)
    print(f'{TIN}  Câu A {len(a)} ký tự · tin nhắn {len(txt.strip())} ký tự')
    w = cau_w() + '\n'
    assert '```' not in w and '**' not in w, 'tin nhắn Windows lẫn markdown'
    with open(TIN_WIN, 'w', encoding='utf-8') as f:
        f.write(w)
    print(f'{TIN_WIN}  {len(w.strip())} ký tự')


APP_SKILLS = ('toi-uu-token', 'tu-duy-claude')
EXTRA_SKILLS = ('kiem-an-toan',)   # tách khỏi gói chính: máy soi có mẫu "đáng ngờ" → soi gói bị báo đỏ, người mới sợ


def build_skill_zip(skill, base='skills'):
    """dist/<skill>-skill.zip for Claude app upload (Settings → Capabilities → Skills). Fixed timestamps = same bytes each build."""
    src = os.path.join(ROOT, base, skill)
    out = os.path.join(ROOT, 'dist', f'{skill}-skill.zip')
    listed = subprocess.run(['git', 'ls-files', f'{base}/{skill}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    files = sorted(f for f in listed if '__pycache__' not in f)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            zi = zipfile.ZipInfo(f'{skill}/' + os.path.relpath(os.path.join(ROOT, f), src), (1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, open(os.path.join(ROOT, f), 'rb').read())
    print(f'{out}  {os.path.getsize(out):,} bytes  {len(files)} files')


if __name__ == '__main__':
    main()
