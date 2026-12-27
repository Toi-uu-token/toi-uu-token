#!/usr/bin/env python3
"""Gỡ toi-uu-token trên Windows: plugin + thanh trạng thái + mức tự nén gói đã đặt + thư mục của gói.
Cái bạn tự chỉnh thì giữ. GIỮ sổ đo token-ledger.csv. Chạy: py -3 -X utf8 %USERPROFILE%\\.toi-uu-token\\tools\\go_windows.py"""
import glob, json, os, shutil, subprocess, sys, tempfile

TEN = 'toi-uu-token'


def main():
    nha = os.path.expanduser('~')
    dich = os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(nha, '.' + TEN)
    cfg = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(nha, '.claude')
    os.chdir(nha)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from cai_windows import tim_claude
    claude = tim_claude()
    if claude:
        for a in (('uninstall', f'{TEN}@{TEN}', '-s', 'user', '-y'), ('marketplace', 'remove', TEN)):
            subprocess.run([claude, 'plugin', *a], stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
    else:
        print('⚠️ Không thấy Claude Code — chạy lệnh gỡ này trong tab Code của app Claude để gỡ cả plugin.')
    p = os.path.join(cfg, 'settings.json')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            s = json.load(f)
        cu = json.dumps(s)
        if TEN in json.dumps(s.get('statusLine', '')):
            s.pop('statusLine')
        baks = sorted(glob.glob(glob.escape(p) + f'.bak-{TEN}-*'))
        if s.get('cleanupPeriodDays') == 365:
            truoc = {}
            if baks:
                try:
                    with open(baks[0], encoding='utf-8') as f:
                        truoc = json.load(f)
                except Exception:
                    truoc = {'cleanupPeriodDays': 365}      # không đọc được bản cũ → giữ nguyên
            if 'cleanupPeriodDays' in truoc:
                s['cleanupPeriodDays'] = truoc['cleanupPeriodDays']
            elif baks:
                s.pop('cleanupPeriodDays')
        try:
            with open(os.path.join(cfg, TEN, 'nen-som.json'), encoding='utf-8') as f:
                if s.get('autoCompactWindow') == json.load(f)['autoCompactWindow']:
                    s.pop('autoCompactWindow')
        except Exception:
            pass
        if json.dumps(s) != cu:
            with open(p + '.tmp', 'w', encoding='utf-8') as f:
                json.dump(s, f, ensure_ascii=False, indent=2)
            os.replace(p + '.tmp', p)
    tam = tempfile.gettempdir()
    for d in (dich, os.path.join(cfg, TEN), os.path.join(cfg, 'plugins', 'cache', TEN),
              os.path.join(tam, TEN + '-budget'), os.path.join(tam, TEN + '-reads')):
        shutil.rmtree(d, ignore_errors=True)
    print('✅ Đã gỡ Tối ưu token. Mở phiên Claude Code mới là xong.' if not os.path.exists(dich)
          else f'⚠️ Còn sót thư mục {dich} (đang có chương trình mở) — xoá tay giúp.')
    so = os.path.join(cfg, 'token-ledger.csv')
    if os.path.exists(so):
        print(f'   Giữ lại sổ đo token: {so} (không cần thì xoá file này).')


if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    main()
