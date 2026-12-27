#!/usr/bin/env python3
"""toi-uu-token — bộ cài cho Claude Code trên WINDOWS (1 file, không gọi mạng, không cần quyền quản trị, không cần WSL).

Cách cài dễ nhất: dán câu trong CAI_WINDOWS.md vào tab Code của app Claude — Claude tải, soi an toàn, chờ bạn gõ "ok".
Tự chạy:  py -3 -X utf8 toi-uu-token-CAI-DAT-WINDOWS.py      Chỉ xem, không cài:  thêm  --xem <thư mục>
Chạy lại = cập nhật. Gỡ:  py -3 -X utf8 %USERPROFILE%\\.toi-uu-token\\tools\\go_windows.py
Ghi vào đúng 2 chỗ: %USERPROFILE%\\.toi-uu-token và %USERPROFILE%\\.claude (settings.json được sao lưu trước khi sửa).
"""
import base64, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile

SHA = '__SHA__'
DAU = '\n# __GOI__\n'          # sau dòng này là gói nén (base64), mỗi dòng bắt đầu bằng '# '
TEN = 'toi-uu-token'


def noi(*dong):
    for d in dong:
        print(d, flush=True)


def goi():
    with open(os.path.abspath(__file__), encoding='utf-8') as f:
        phan = f.read().split(DAU, 1)
    if len(phan) != 2:
        sys.exit('❌ File thiếu phần gói. Tải lại file rồi cài lại.')
    data = base64.b64decode(''.join(d[2:] for d in phan[1].splitlines() if d.startswith('# ')))
    if hashlib.sha256(data).hexdigest() != SHA:
        sys.exit('❌ File bị hỏng khi tải (mã kiểm tra không khớp). Tải lại file rồi cài lại.')
    return data


def giai_nen(data, dich):
    os.makedirs(dich, exist_ok=True)
    goc = os.path.realpath(dich)
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        for m in tar.getmembers():
            p = os.path.realpath(os.path.join(goc, m.name))
            if not m.isfile() or not p.startswith(goc + os.sep):
                sys.exit(f'❌ Gói có đường dẫn lạ: {m.name}')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with tar.extractfile(m) as src, open(p, 'wb') as out:
                shutil.copyfileobj(src, out)


def ten_ngan(p):
    """C:\\Users\\Van A\\... có dấu cách → tên ngắn 8.3 (không dấu cách) để dùng được cả Git Bash lẫn PowerShell."""
    if ' ' not in p or os.name != 'nt':
        return p
    import ctypes
    buf = ctypes.create_unicode_buffer(1024)
    n = ctypes.windll.kernel32.GetShortPathNameW(p, buf, 1024)
    return buf.value if 0 < n < 1024 else p


def lenh_py(py):
    """Chữ gọi Python trong 1 dòng lệnh: không nháy (PowerShell coi "…" đứng đầu là chữ, không phải lệnh)."""
    p = ten_ngan(py).replace('\\', '/')
    return (f'"{p}"' if ' ' in p else p) + ' -X utf8'


def doi_cho_windows(dich, py):
    """Windows thường không có lệnh python3 → chỉ thẳng python đang chạy file này.
    Móc dùng dạng gọi thẳng (command + args): không qua Git Bash/PowerShell nên máy không có Git vẫn chạy.
    onFailure=continue: móc hỏng thì Claude vẫn làm việc bình thường, không bị chặn."""
    p = os.path.join(dich, 'hooks', 'hooks.json')
    with open(p, encoding='utf-8') as f:
        h = json.load(f)
    n = 0
    for nhom in h['hooks'].values():
        for g in nhom:
            for m in g['hooks']:
                k = re.fullmatch(r'python3 "(\$\{CLAUDE_PLUGIN_ROOT\}/hooks/\w+\.py)"', m['command'])
                if not k:
                    sys.exit(f"❌ Móc lạ, dừng để không cài hỏng: {m['command']}")
                m.update(command=py, args=['-X', 'utf8', k.group(1)], onFailure='continue')
                n += 1
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(h, f, ensure_ascii=False, indent=2)
    goi_py = lenh_py(py)
    ngan = goi_py[:-len(' -X utf8')]
    go = f'{goi_py} "{dich}/tools/go_windows.py"'.replace('\\', '/')
    for thu_muc in ('commands', 'skills', 'agents'):
        for goc, _, ten in os.walk(os.path.join(dich, thu_muc)):
            for t in ten:
                if not t.endswith('.md'):
                    continue
                q = os.path.join(goc, t)
                with open(q, encoding='utf-8') as f:
                    cu = f.read()
                moi = cu.replace('Bash(python3:*)', f'Bash({ngan}:*), PowerShell({ngan}:*)')
                moi = moi.replace('python3 "${CLAUDE_PLUGIN_ROOT}', goi_py + ' "${CLAUDE_PLUGIN_ROOT}')
                moi = moi.replace('bash ~/.toi-uu-token/tools/uninstall.sh', go)
                if moi != cu:
                    with open(q, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(moi)
    return n


def tim_claude():
    ung = [shutil.which('claude'), os.environ.get('CLAUDE_CODE_EXECPATH'),
           os.path.join(os.path.expanduser('~'), '.local', 'bin', 'claude.exe')]
    # App Claude máy tính tự giữ một bản Claude Code riêng, không đưa vào PATH → lấy bản mới nhất ở đó.
    for goc in (os.path.join(os.environ.get('APPDATA') or '?', 'Claude'),
                os.path.join(os.environ.get('LOCALAPPDATA') or '?', 'Packages', 'Claude_*', 'LocalCache', 'Roaming', 'Claude')):
        ung += sorted(glob.glob(os.path.join(goc, 'claude-code', '**', 'claude.exe'), recursive=True), key=os.path.getmtime, reverse=True)
    return next((p for p in ung if p and os.path.isfile(p)), None)


def main():
    if os.environ.get('CLAUDE_CODE_REMOTE') == 'true':
        noi('❌ Đây là Claude Code trên web (Cloud), không phải máy của bạn — cài ở đây sẽ mất khi phiên kết thúc.',
            '   Mở app Claude trên máy tính → tab Code → chọn Local, rồi dán lại câu cài.')
        return 2
    if sys.version_info < (3, 9):
        noi('❌ Python quá cũ, cần 3.9 trở lên.')
        return 1
    data = goi()
    if '--xem' in sys.argv:
        dich = os.path.abspath(sys.argv[sys.argv.index('--xem') + 1])
        giai_nen(data, dich)
        noi(f'Đã giải nén để xem vào {dich} — CHƯA cài gì.')
        return 0
    if os.name != 'nt' and not os.environ.get('TOI_UU_TOKEN_THU_WINDOWS'):
        noi('❌ File này cho Windows. Máy Mac/Linux dùng toi-uu-token-CAI-DAT.txt.')
        return 2
    claude = tim_claude()
    if not claude:
        noi('❌ Không thấy Claude Code. Mở app Claude → tab Code → chọn Local, rồi dán lại câu cài.')
        return 1
    nha = os.path.expanduser('~')
    dich = os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(nha, '.' + TEN)
    py = sys.executable

    moi = dich + '.new'
    shutil.rmtree(moi, ignore_errors=True)
    giai_nen(data, moi)
    shutil.rmtree(dich, ignore_errors=True)
    if os.path.exists(dich):
        noi(f'❌ Không thay được {dich} (đang có chương trình mở). Đóng các cửa sổ Claude khác rồi cài lại.')
        return 1
    os.replace(moi, dich)
    noi(f'✅ 1/4 Giải nén vào {dich}')

    def cl(*a):
        return subprocess.run([claude, 'plugin', *a], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=180)

    # Tự kiểm TRƯỚC khi gọi thẳng Python (bài kiểm đọc hooks.json bản gốc)
    tam = tempfile.mkdtemp(prefix='tut_')
    try:
        env = {**os.environ, 'PYTHONUTF8': '1', 'TEMP': tam, 'TMP': tam, 'TMPDIR': tam}
        kt = subprocess.run([py, '-X', 'utf8', os.path.join(dich, 'tests', 'test_hooks.py')], env=env, cwd=dich,
                            stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace')
    finally:
        shutil.rmtree(tam, ignore_errors=True)

    n = doi_cho_windows(dich, py)
    if cl('marketplace', 'add', dich).returncode:
        cl('marketplace', 'update', TEN)
    cl('uninstall', f'{TEN}@{TEN}', '-s', 'user', '-y')
    r = cl('install', f'{TEN}@{TEN}', '-s', 'user')
    if r.returncode == 0:
        noi(f'✅ 2/4 Cài {n} móc: chặn đọc file lớn · nhắc bàn giao · tự nạp bàn giao · báo khung 5 giờ · lưu trước khi nén')
    else:
        noi('⚠️ 2/4 Cài plugin tự động không được: ' + (r.stderr or r.stdout).strip()[-300:],
            '     Trong Claude Code gõ 2 lệnh:', f'     /plugin marketplace add {dich}', f'     /plugin install {TEN}@{TEN}')

    g = subprocess.run([py, '-X', 'utf8', os.path.join(dich, 'tools', 'settings_merge.py'), dich], capture_output=True,
                       text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    noi((g.stdout + g.stderr).strip())

    so = re.search(r'Ran (\d+)', kt.stderr + kt.stdout)
    if kt.returncode == 0:
        noi(f'✅ 4/4 Tự kiểm: {so.group(1) if so else "?"} bài, đạt hết')
    else:
        log = os.path.join(dich, 'test.log')
        with open(log, 'w', encoding='utf-8') as f:
            f.write(kt.stdout + kt.stderr)
        noi(f'⚠️ 4/4 Tự kiểm có ca lỗi — gửi file {log} cho người gửi gói')
    noi('', '👉 Cài xong. Từ lần mở phiên Claude Code tới, các móc tự chạy — không phải làm gì thêm.')
    return 0 if r.returncode == 0 and kt.returncode == 0 else 3


if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main())
