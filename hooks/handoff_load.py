#!/usr/bin/env python3
"""toi-uu-token: after /clear (or opening a new session) load ./HANDOFF.md into the context, so the user only types "tiếp".

  SessionStart source=clear|startup -> if <cwd>/HANDOFF.md was written < 12 hours ago and has not been loaded yet
                                       (same path + same mtime), print it as additionalContext + tell the model that a short
                                       go-ahead ("tiếp", "continue", "ok") means: do the Next step without asking again.
Only the folder the session is opened in is read (no handoff from another project). Zero model tokens, never blocks, exit 0.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_HANDOFFLOAD=1. Max age: TOI_UU_TOKEN_HANDOFF_HOURS (default 12).
State: TOI_UU_TOKEN_HOME (default ~/.claude/toi-uu-token)/handoff-loaded.json
"""
import json
import os
import sys
import time

MAX_CHARS = 3000


def home():
    return os.environ.get('TOI_UU_TOKEN_HOME') or os.path.expanduser('~/.claude/toi-uu-token')


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_HANDOFFLOAD') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    if ev.get('source') not in ('clear', 'startup'):
        return
    path = os.path.join(ev.get('cwd') or os.getcwd(), 'HANDOFF.md')
    if not os.path.isfile(path):
        return
    mtime = os.path.getmtime(path)
    age_h = (time.time() - mtime) / 3600
    try:
        max_h = float(os.environ.get('TOI_UU_TOKEN_HANDOFF_HOURS') or 12)
    except ValueError:
        max_h = 12
    if age_h > max_h:
        return
    state_p = os.path.join(home(), 'handoff-loaded.json')
    try:
        with open(state_p, encoding='utf-8') as f:
            state = json.load(f)
    except Exception:
        state = {}
    if state.get(path) == mtime:
        return
    with open(path, encoding='utf-8', errors='ignore') as f:
        text = f.read(MAX_CHARS + 1)
    if not text.strip():
        return
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + '\n...(cut)'
    state[path] = mtime
    try:
        os.makedirs(home(), exist_ok=True)
        with open(state_p, 'w', encoding='utf-8') as f:
            json.dump(state, f)
    except Exception:
        pass
    mins = int(age_h * 60)
    ctx = ('[toi-uu-token] Handoff from the previous session (%s, written %d min ago):\n%s\n'
           '=> If the user replies with a short go-ahead ("tiếp", "tiếp tục", "continue", "ok", "go"), do the Next step '
           'above right away without asking again; read only the files it points to. If they ask for something else, '
           'follow them instead.' % (path, mins, text.strip()))
    say = 'Tối ưu token: đã nạp bàn giao — gõ "tiếp" để làm tiếp.'
    if os.environ.get('TOI_UU_TOKEN_LANG', '').lower().startswith('en'):
        say = 'toi-uu-token: HANDOFF.md loaded — type "continue" to resume.'
    print(json.dumps({'systemMessage': say,
                      'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': ctx}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
