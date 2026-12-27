#!/usr/bin/env python3
"""Add toi-uu-token status line + cleanupPeriodDays + early auto-compact window to ~/.claude/settings.json. Backs up first; never overwrites an
existing statusLine; restores the backup if anything goes wrong. Usage: settings_merge.py <toi-uu-token dir>"""
import json, os, shutil, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks'))
import early_compact  # noqa: E402

dest = sys.argv[1]
path = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'settings.json')
os.makedirs(os.path.dirname(path), exist_ok=True)
backup = None
try:
    s = {}
    if os.path.exists(path):
        backup = f'{path}.bak-toi-uu-token-{time.strftime("%Y%m%d-%H%M%S")}'
        shutil.copy2(path, backup)
        with open(path, encoding='utf-8') as f:
            txt = f.read().strip()
        s = json.loads(txt) if txt else {}
    notes = []
    ep = s.get('enabledPlugins')  # N1/N2: bản cũ token-diet còn bật / còn móc ghi tay → mọi lệnh Read bị chặn đôi
    if isinstance(ep, dict):
        cu = [k for k in ep if k.startswith('token-diet@')]
        for k in cu:
            ep.pop(k)
        if cu:
            notes.append('bỏ bản cũ token-diet khỏi danh sách plugin')
    hk = s.get('hooks')
    if isinstance(hk, dict):
        bo = 0
        for ev in list(hk):
            if not isinstance(hk[ev], list):
                continue
            nhom_moi = []
            for g in hk[ev]:
                if isinstance(g, dict) and isinstance(g.get('hooks'), list):
                    giu = [h for h in g['hooks'] if not any(x in json.dumps(h) for x in ('/.token-diet/', 'cache/token-diet/'))]
                    bo += len(g['hooks']) - len(giu)
                    if not giu:
                        continue
                    g['hooks'] = giu
                nhom_moi.append(g)
            if nhom_moi:
                hk[ev] = nhom_moi
            else:
                hk.pop(ev)
        if not hk:
            s.pop('hooks')
        if bo:
            notes.append(f'gỡ {bo} móc của bản cũ token-diet')
    cmd = f'python3 "{os.path.join(dest, "statusline", "statusline.py")}"'
    if os.name == 'nt':  # Windows không có lệnh python3; gạch chéo xuôi + python không nháy = chạy được cả Git Bash lẫn PowerShell
        from cai_windows import lenh_py
        cmd = f'{lenh_py(sys.executable)} "{dest}/statusline/statusline.py"'.replace('\\', '/')
    cur = s.get('statusLine')
    if not cur or 'toi-uu-token' in json.dumps(cur) or 'token-diet' in json.dumps(cur):  # token-diet = tên cũ ≤0.3
        s['statusLine'] = {'type': 'command', 'command': cmd}
        notes.append('thanh trạng thái')
    else:
        notes.append('GIỮ thanh trạng thái bạn đang có (không đè)')
    if s.get('cleanupPeriodDays', 0) < 365:
        s['cleanupPeriodDays'] = 365
        notes.append('giữ lịch sử 365 ngày để /toi-uu-token:token-report đo được')
    nen = early_compact.dat(s)
    if nen:
        notes.append('tự nén sớm khi chat dài (không thích thì nói với Claude: tắt nén sớm)')
    elif early_compact.tinh_trang(s) == 'tu-dat':
        notes.append('GIỮ mức tự nén bạn đã tự chỉnh')
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    json.load(open(tmp, encoding='utf-8'))
    os.replace(tmp, path)
    if nen:
        early_compact.danh_dau()
    print('✅ 3/4 Cài đặt Claude Code: ' + ' · '.join(notes) + (f' (bản cũ: {backup})' if backup else ''))
except Exception as e:  # restore — never leave the user's Claude Code with a broken settings file
    if backup:
        shutil.copy2(backup, path)
    print(f'⚠️ 3/4 Không sửa được settings.json ({e}); đã giữ nguyên bản cũ. Plugin vẫn chạy, chỉ thiếu thanh trạng thái.')
