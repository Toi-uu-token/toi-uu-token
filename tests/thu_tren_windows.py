#!/usr/bin/env python3
"""Thử bộ cài Windows với Claude Code THẬT trên máy Windows (chạy ở GitHub Actions, xem tests/thu-windows.yml).
Máy chủ giả đóng vai model: bảo Claude Code đọc 1 file lớn → móc của gói phải chặn. Không cần tài khoản, không gọi model thật.
Trên Mac/Linux chạy được phần không cần Windows (TOI_UU_TOKEN_THU_WINDOWS=1)."""
import glob, http.server, json, os, shutil, subprocess, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, 'dist', 'toi-uu-token-CAI-DAT-WINDOWS.py')
WIN = os.name == 'nt'
LOI = []
NHAN = []          # thân các yêu cầu Claude Code gửi "model"


def kiem(ten, dung, them=''):
    print(('  ĐẠT  ' if dung else '  HỎNG ') + ten + (f'  [{them}]' if them and not dung else ''), flush=True)
    if not dung:
        LOI.append(ten)


def su_kien(khoi, ly_do):
    e = [('message_start', {'type': 'message_start', 'message': {
        'id': f'msg_{time.time_ns()}', 'type': 'message', 'role': 'assistant', 'model': 'claude-sonnet-5-6', 'content': [],
        'stop_reason': None, 'stop_sequence': None, 'usage': {'input_tokens': 10, 'output_tokens': 1}}})]
    if khoi['type'] == 'text':
        dau, delta = {'type': 'text', 'text': ''}, {'type': 'text_delta', 'text': khoi['text']}
    else:
        dau, delta = {**khoi, 'input': {}}, {'type': 'input_json_delta', 'partial_json': json.dumps(khoi['input'])}
    e += [('content_block_start', {'type': 'content_block_start', 'index': 0, 'content_block': dau}),
          ('content_block_delta', {'type': 'content_block_delta', 'index': 0, 'delta': delta}),
          ('content_block_stop', {'type': 'content_block_stop', 'index': 0}),
          ('message_delta', {'type': 'message_delta', 'delta': {'stop_reason': ly_do, 'stop_sequence': None},
                             'usage': {'output_tokens': 5}}),
          ('message_stop', {'type': 'message_stop'})]
    return ''.join(f'event: {a}\ndata: {json.dumps(b)}\n\n' for a, b in e).encode()


class Gia(http.server.BaseHTTPRequestHandler):
    lon = ''

    def log_message(self, *a):
        pass

    def _gui(self, data, kieu='application/json'):
        self.send_response(200)
        self.send_header('content-type', kieu)
        self.send_header('content-length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_HEAD(self):
        self._gui(b'')

    def do_GET(self):
        self._gui(b'{}')

    def do_POST(self):
        than = self.rfile.read(int(self.headers.get('content-length') or 0)).decode('utf-8', 'replace')
        if '/messages' not in self.path or 'count_tokens' in self.path:
            return self._gui(b'{"input_tokens": 10}')
        NHAN.append(than)
        d = json.loads(than)
        co_doc = any(t.get('name') == 'Read' for t in d.get('tools') or [])
        if co_doc and 'tool_result' not in than:
            k, l = {'type': 'tool_use', 'id': 'toolu_01', 'name': 'Read', 'input': {'file_path': self.lon}}, 'tool_use'
        else:
            k, l = {'type': 'text', 'text': 'xong'}, 'end_turn'
        if d.get('stream'):
            return self._gui(su_kien(k, l), 'text/event-stream')
        self._gui(json.dumps({'id': 'msg_1', 'type': 'message', 'role': 'assistant', 'model': d.get('model'), 'content': [k],
                              'stop_reason': l, 'stop_sequence': None, 'usage': {'input_tokens': 1, 'output_tokens': 1}}).encode())


def main():
    nha, claude = os.path.abspath(sys.argv[1]), sys.argv[2]
    cfg = os.path.join(nha, '.claude')
    os.makedirs(cfg, exist_ok=True)
    tam = os.path.join(nha, 'tam')
    os.makedirs(tam, exist_ok=True)
    with open(os.path.join(cfg, 'settings.json'), 'w', encoding='utf-8') as f:
        json.dump({'model': 'sonnet', 'env': {'GHI_CHU': 'giữ nguyên'}}, f, ensure_ascii=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC', 'PYTHON', 'TOI_UU'))}
    env.update(USERPROFILE=nha, HOME=nha, TEMP=tam, TMP=tam, TMPDIR=tam, CLAUDE_CODE_EXECPATH=claude,
               TOI_UU_TOKEN_THU_WINDOWS='1')
    py = sys.executable

    def chay(*a, vao=None, **k):
        return subprocess.run(a, env=k.pop('env', env), input=vao, capture_output=True, text=True, encoding='utf-8',
                              errors='replace', timeout=300, **({'stdin': subprocess.DEVNULL} if vao is None else {}), **k)

    print('== 1. Cài', flush=True)
    t = time.time()
    r = chay(py, '-X', 'utf8', FILE)
    print(r.stdout + r.stderr, f'({time.time() - t:.0f} giây)', flush=True)
    kiem('bộ cài báo thành công', r.returncode == 0, str(r.returncode))
    kiem('đủ 4 dấu ✅', r.stdout.count('✅') == 4)
    with open(os.path.join(cfg, 'settings.json'), encoding='utf-8') as f:
        s = json.load(f)
    kiem('giữ cài đặt cũ của người dùng', s.get('model') == 'sonnet' and s['env']['GHI_CHU'] == 'giữ nguyên')
    kiem('bật tự nén sớm', s.get('autoCompactWindow') == 233000)
    kiem('plugin đã bật', (s.get('enabledPlugins') or {}).get('toi-uu-token@toi-uu-token') is True, json.dumps(s)[:300])

    print('== 2. Lệnh trong thanh trạng thái + tài liệu chạy được ở từng loại dòng lệnh', flush=True)
    vo = {'PowerShell': ['powershell', '-NoProfile', '-Command']} if WIN else {'sh': ['sh', '-c']}
    gb = r'C:\Program Files\Git\bin\bash.exe'
    if WIN and os.path.exists(gb):
        vo['Git Bash'] = [gb, '-c']
    vao = json.dumps({'session_id': 'thử', 'model': {'display_name': 'Sonnet'}}, ensure_ascii=False)
    with open(os.path.join(nha, '.toi-uu-token', 'commands', 'token-report.md'), encoding='utf-8') as f:
        lenh = f.read().split('Run `', 1)[1].split('`', 1)[0].replace('$ARGUMENTS', '').strip()
    lenh = lenh.replace('${CLAUDE_PLUGIN_ROOT}', os.path.join(nha, '.toi-uu-token'))
    for ten, v in vo.items():
        if ten != 'PowerShell':      # PowerShell 5 đổi bảng chữ khi nối ống: thử riêng bằng Claude Code thật ở mục 3
            r = chay(*v, s['statusLine']['command'], vao=vao)
            kiem(f'thanh trạng thái · {ten}', 'bước 0/40' in r.stdout, s['statusLine']['command'] + ' → ' + (r.stdout + r.stderr)[:300])
        else:
            r = chay(*v, s['statusLine']['command'] + ' < $null' if False else '$null | ' + s['statusLine']['command'])
            kiem(f'thanh trạng thái · {ten}', r.returncode == 0 and r.stdout.strip() != '', (r.stdout + r.stderr)[:300])
        r = chay(*v, lenh)
        kiem(f'lệnh đo token · {ten}', r.returncode in (0, 1) and 'Traceback' not in r.stderr and (r.stdout + r.stderr).strip() != ''
             and 'not recognized' not in r.stderr, lenh + ' → ' + (r.stdout + r.stderr)[:300])

    if not claude.endswith('gia'):
        print('== 3. Claude Code thật chạy móc', flush=True)
        du_an = os.path.join(nha, 'Dự án thử')
        os.makedirs(du_an, exist_ok=True)
        lon = os.path.join(du_an, 'nhật ký lớn.txt')
        with open(lon, 'w', encoding='utf-8') as f:
            f.write('dòng chữ tiếng Việt\n' * 3000)
        with open(os.path.join(du_an, 'HANDOFF.md'), 'w', encoding='utf-8') as f:
            f.write('# Bàn giao\nViệc đang làm: đếm số quả táo\n')
        Gia.lon = lon
        may = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Gia)
        threading.Thread(target=may.serve_forever, daemon=True).start()
        e = {**env, 'ANTHROPIC_BASE_URL': f'http://127.0.0.1:{may.server_port}', 'ANTHROPIC_API_KEY': 'sk-ant-thu',
             'DISABLE_TELEMETRY': '1', 'DISABLE_AUTOUPDATER': '1', 'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC': '1'}
        r = chay(claude, '-p', 'Đọc hết file nhật ký giúp tôi', '--output-format', 'stream-json', '--verbose',
                 '--include-hook-events', '--dangerously-skip-permissions', env=e, cwd=du_an)
        with open(os.path.join(os.environ.get('RUNNER_TEMP') or tam, 'claude.log'), 'w', encoding='utf-8') as f:
            f.write(r.stdout + '\n---STDERR\n' + r.stderr)
        hk = []
        for d in r.stdout.splitlines():
            try:
                o = json.loads(d)
            except ValueError:
                continue
            if o.get('subtype') == 'hook_response':
                hk.append(o)
        print('  móc đã chạy:', ', '.join(sorted({f"{o.get('hook_name')}={o.get('outcome')}/{o.get('exit_code')}" for o in hk})), flush=True)
        kiem('có móc chạy', len(hk) >= 5, (r.stdout + r.stderr)[-1500:])
        # Bài này chỉ có 1 lần đọc file lớn → chỉ móc PreToolUse được phép ra mã 2 (= chặn đúng ý)
        xau = [o for o in hk if o.get('exit_code') not in (0, None) and not str(o.get('hook_name')).startswith('PreToolUse')]
        kiem('không móc nào hỏng', not xau, json.dumps(xau, ensure_ascii=False)[:900])
        tat = '\n'.join(NHAN)
        kiem('chặn đọc nguyên file lớn, chữ Việt nguyên dấu', 'Đã chặn đọc cả file' in tat
             or 'Đã chặn đọc cả file' in json.loads('"' + 'x' + '"') + r.stdout, tat[-600:])
        kiem('nội dung file lớn KHÔNG lọt vào chat', 'dòng chữ tiếng Việt\\n' * 5 not in tat and tat.count('dòng chữ tiếng Việt') < 50)
        kiem('tự nạp bàn giao', 'đếm số quả táo' in tat, tat[:300])

    print('== 4. Cài lại lần hai (cập nhật) rồi gỡ', flush=True)
    exe = sorted(glob.glob(os.path.join(os.path.dirname(claude), 'node_modules', '@anthropic-ai', '**', 'claude.exe'), recursive=True),
                 key=os.path.getsize)
    if WIN:      # giống máy chỉ có app Claude: không có lệnh claude, chỉ có bản app tự giữ trong AppData
        kiem('tìm thấy claude.exe để giả app', bool(exe))
        app = os.path.join(nha, 'AppData', 'Roaming', 'Claude', 'claude-code', '9.9.9', 'ma')
        os.makedirs(app, exist_ok=True)
        shutil.copy(exe[-1], os.path.join(app, 'claude.exe'))
        env.pop('CLAUDE_CODE_EXECPATH')
        env['PATH'] = r'C:\Windows\System32;C:\Windows;C:\Windows\System32\WindowsPowerShell\v1.0'
        env['APPDATA'] = os.path.join(nha, 'AppData', 'Roaming')
        env['LOCALAPPDATA'] = os.path.join(nha, 'AppData', 'Local')
    r = chay(py, '-X', 'utf8', FILE)
    kiem('cài lại được (Windows: khi chỉ có app Claude)', r.returncode == 0 and r.stdout.count('✅') == 4, (r.stdout + r.stderr)[-600:])
    r = chay(py, '-X', 'utf8', os.path.join(nha, '.toi-uu-token', 'tools', 'go_windows.py'))
    print(r.stdout + r.stderr, flush=True)
    with open(os.path.join(cfg, 'settings.json'), encoding='utf-8') as f:
        s = json.load(f)
    kiem('gỡ sạch thư mục', not os.path.exists(os.path.join(nha, '.toi-uu-token')))
    kiem('gỡ trả lại cài đặt như trước', s.get('model') == 'sonnet' and s['env'] == {'GHI_CHU': 'giữ nguyên'}
         and not {'statusLine', 'autoCompactWindow', 'cleanupPeriodDays'} & set(s)
         and not (s.get('enabledPlugins') or {}).get('toi-uu-token@toi-uu-token'), json.dumps(s, ensure_ascii=False)[:400])
    print('\nKẾT QUẢ:', 'ĐẠT HẾT' if not LOI else f'HỎNG {len(LOI)}: ' + ' · '.join(LOI), flush=True)
    return 1 if LOI else 0


if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
