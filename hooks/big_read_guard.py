#!/usr/bin/env python3
"""toi-uu-token: block whole-file reads of big files and re-reads of unchanged files (PreToolUse: Read, Bash).

Rules
  1. Reading a file > 15,000 bytes whole (Read without offset/limit, or cat/less/more/bat) -> block, suggest grep/sed.
  2. Reading a file > 4,000 bytes whole again in the same session while unchanged (mtime + size) -> block.
  3. Escape hatches: Read with offset/limit; a Bash command containing `# FULL-READ`.
Any unexpected error -> allow silently (fail open): this hook saves tokens, it must never block work.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_BIGREAD=1.
"""
import json, os, shlex, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import vi  # noqa: E402  (lời chặn hiện ở khung công cụ → tiếng Việt mặc định)

BIG = int(os.environ.get('TOI_UU_TOKEN_BIG_BYTES', 15_000))
REREAD = int(os.environ.get('TOI_UU_TOKEN_REREAD_BYTES', 4_000))
WHOLE = {'cat', 'less', 'more', 'bat'}
FILTERS = {'grep', 'rg', 'ugrep', 'head', 'tail', 'sed', 'awk', 'wc', 'jq', 'cut', 'sort',
           'uniq', 'tr', 'python3', 'python', 'diff'}
OPS = {'|', '||', '&&', ';', '&', '>', '>>'}
SKIP_EXT = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.pdf', '.ipynb')


def allow():
    sys.exit(0)


def block(msg):
    sys.stderr.write(msg + '\n')
    sys.exit(2)


def store(sid):
    d = os.path.join(tempfile.gettempdir(), 'toi-uu-token-reads')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, (sid or 'unknown').replace('/', '_') + '.json')


def seen(sid):
    try:
        with open(store(sid), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def remember(sid, p, st):
    d = seen(sid)
    d[p] = [int(st.st_mtime), st.st_size]
    try:
        with open(store(sid), 'w', encoding='utf-8') as f:
            json.dump(d, f)
    except Exception:
        pass


def check(p, sid, from_bash):
    try:
        st = os.stat(p)
    except OSError:
        allow()
    name = os.path.relpath(p) if p.startswith(os.getcwd()) else p
    old = seen(sid).get(p)
    if old and st.st_size >= REREAD and old == [int(st.st_mtime), st.st_size]:
        block(vi(f'[Tối ưu token] `{name}` đã đọc hết trong phiên này và chưa đổi — đọc lại là tốn lượt 2 lần cho cùng '
                 f'nội dung.\nLấy đúng phần cần: grep -n "<mẫu>" {name}  hoặc  sed -n \'<A>,<B>p\' {name}',
                 f'[toi-uu-token] `{name}` was already read in full this session and has not changed — reading it again '
                 f'pays twice for the same content.\nGet the part you need: grep -n "<pattern>" {name}  or  '
                 f"sed -n '<A>,<B>p' {name}"))
    if st.st_size > BIG:
        hatch = (vi('thêm `# FULL-READ` vào cuối lệnh.', 'add `# FULL-READ` at the end of the command.') if from_bash
                 else vi('truyền `limit` cho Read.', 'pass `limit` to Read.'))
        tok = f'{st.st_size // 3:,}'.replace(',', '.')
        block(vi(f'[Tối ưu token] Đã chặn đọc cả file `{name}` (~{tok} token) — đọc hết thì file nằm trong chat tới cuối '
                 f'phiên, mỗi tin sau đều tốn thêm.\n'
                 f"Đọc đúng phần cần: grep -n \"<mẫu>\" {name}  |  sed -n '<A>,<B>p' {name}  |  Read có offset/limit  |  "
                 f'script in tóm tắt.\nNếu thật sự cần cả file: {hatch}',
                 f'[toi-uu-token] `{name}` is {st.st_size:,} bytes (~{st.st_size // 3:,} tokens). Read whole, it stays in '
                 f'the context until the session ends and is paid again on every later turn.\n'
                 f"Use: grep -n \"<pattern>\" {name}  |  sed -n '<A>,<B>p' {name}  |  Read with offset/limit  |  "
                 f'a script that prints a summary.\nIf you really need the whole file: {hatch}'))
    remember(sid, p, st)
    allow()


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_BIGREAD') == '1':
        allow()
    try:
        ev = json.load(sys.stdin)
    except Exception:
        allow()
    tool = ev.get('tool_name') or ''
    ti = ev.get('tool_input') or {}
    sid = ev.get('session_id') or ''
    try:
        os.chdir(ev.get('cwd') or os.getcwd())
    except OSError:
        pass

    if tool == 'Read':
        if ti.get('offset') or ti.get('limit') or ti.get('pages'):
            allow()
        p = str(ti.get('file_path') or '')
        if not p or p.lower().endswith(SKIP_EXT):
            allow()
        check(os.path.abspath(p), sid, False)

    if tool != 'Bash':
        allow()
    cmd = str(ti.get('command') or '')
    if 'FULL-READ' in cmd:
        allow()
    try:
        toks = shlex.split(cmd, comments=False)
    except ValueError:
        allow()
    parts, cur = [], []
    for t in toks:
        if t in OPS:
            parts.append((cur, t))
            cur = []
        else:
            cur.append(t)
    parts.append((cur, ''))
    for i, (seg, after) in enumerate(parts):
        if not seg or seg[0].split('/')[-1] not in WHOLE:
            continue
        if after in ('>', '>>'):
            continue                      # written to a file, not into the context
        if after == '|':
            nxt = parts[i + 1][0] if i + 1 < len(parts) else []
            if nxt and nxt[0].split('/')[-1] in FILTERS:
                continue                  # output is filtered before it reaches the context
        for t in seg[1:]:
            if t.startswith('-'):
                continue
            if os.name == 'nt' and t[:1] == '/' and t[2:3] == '/':
                t = t[1] + ':' + t[2:]       # Git Bash: /c/Users/... → c:/Users/...
            p = os.path.abspath(os.path.expanduser(t))
            if os.path.isfile(p):
                check(p, sid, True)
    allow()


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
