#!/usr/bin/env python3
"""toi-uu-token: save the working state before auto-compaction, reload it right after (PreCompact + SessionStart).

  PreCompact                  -> writes <TOI_UU_TOKEN_HOME>/before-compact/<session_id>.md
                                 (last 5 user requests, files edited, last assistant answer; transcript tail only)
  SessionStart source=compact -> prints that note so it lands in the context as additionalContext.
Zero model tokens. Never blocks, always exit 0.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_PRECOMPACT=1. Save dir: TOI_UU_TOKEN_HOME (default ~/.claude/toi-uu-token).
"""
import json
import os
import sys
import time

TAIL = 2_000_000


def home():
    return os.environ.get('TOI_UU_TOKEN_HOME') or os.path.expanduser('~/.claude/toi-uu-token')


def save_dir():
    return os.path.join(home(), 'before-compact')


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return '\n'.join(b.get('text', '') for b in content if isinstance(b, dict) and b.get('type') == 'text')
    return ''


def extract(path):
    reqs, files, last = [], [], ''
    with open(path, 'rb') as f:
        f.seek(0, 2)
        n = f.tell()
        f.seek(max(0, n - TAIL))
        lines = f.read().decode('utf-8', 'ignore').splitlines()
    if n > TAIL:
        lines = lines[1:]
    for line in lines:
        try:
            d = json.loads(line)
        except Exception:
            continue
        if not isinstance(d, dict) or d.get('isMeta') or d.get('isSidechain'):
            continue
        m = d.get('message') or {}
        if d.get('type') == 'user' and m.get('role') == 'user':
            t = text_of(m.get('content')).strip()
            if t and not t.startswith('<') and 'tool_use_id' not in str(m.get('content'))[:200]:
                reqs.append(t)
        elif d.get('type') == 'assistant':
            c = m.get('content') or []
            t = text_of(c).strip()
            if t:
                last = t
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('name') in ('Edit', 'Write'):
                    p = (b.get('input') or {}).get('file_path')
                    if p:
                        if p in files:
                            files.remove(p)
                        files.append(p)
    return reqs[-5:], files[-15:], last


def short(s, n):
    s = ' '.join(s.split())
    return s if len(s) <= n else s[:n] + '...'


def save(ev):
    tp, sid = ev.get('transcript_path'), ev.get('session_id') or '?'
    if not tp or not os.path.isfile(tp):
        return
    reqs, files, last = extract(tp)
    d = save_dir()
    os.makedirs(d, exist_ok=True)
    out = ['[toi-uu-token] State saved before compaction (%s, %s)' % (
        time.strftime('%Y-%m-%d %H:%M'), ev.get('trigger') or '?')]
    out.append('Last 5 user requests (oldest -> newest):')
    out += ['  - ' + short(x, 300) for x in reqs] or ['  (none)']
    out.append('Files edited this session:')
    out += ['  - ' + p for p in files] or ['  (none)']
    out.append('Last assistant answer before compaction: ' + short(last, 600))
    out.append('=> Compare your summary against the lines above; if work was in progress, continue it without asking again.')
    with open(os.path.join(d, sid.replace('/', '_') + '.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    for name in os.listdir(d):          # prune notes older than 7 days
        p = os.path.join(d, name)
        if time.time() - os.path.getmtime(p) > 7 * 86400:
            os.remove(p)


def reload(ev):
    p = os.path.join(save_dir(), (ev.get('session_id') or '?').replace('/', '_') + '.md')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f:
            sys.stdout.write(f.read())


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_PRECOMPACT') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    if ev.get('hook_event_name') == 'SessionStart':
        if ev.get('source') == 'compact':
            reload(ev)
    else:
        save(ev)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
