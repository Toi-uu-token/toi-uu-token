#!/usr/bin/env python3
"""toi-uu-token: after /clear (or opening a new session) load ./HANDOFF.md into the context, so the user only types "tiếp".

  SessionStart source=clear|startup -> if <cwd>/HANDOFF.md was written < 12 hours ago and has not been loaded yet
                                       (same path + same mtime), add it SILENTLY as additionalContext (no line on screen)
                                       + tell the model that a short go-ahead ("tiếp", "continue", "ok") means: say
                                       "Đã nạp bàn giao: <task>" in one line, then do the Next step without asking again.
  Deferred mode (TOI_UU_TOKEN_HANDOFF_DEFER=1, set by Mức 2 — several tabs in one folder):
    SessionStart only marks the session as waiting; UserPromptSubmit loads the handoff ONLY if the first message is a
    short go-ahead (<= 40 chars). Any other first message leaves the handoff for the tab it belongs to.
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


GO = ('t', 'tiếp', 'tiep', 'tiếp tục', 'tiep tuc', 'làm tiếp', 'lam tiep', 'continue', 'go', 'ok', 'okay', 'resume', 'next')


def is_go_ahead(prompt):
    p = prompt.strip().lower().rstrip('.!… ')
    return 0 < len(p) <= 40 and any(p == g or p.startswith(g + ' ') or p.endswith(' ' + g) for g in GO)


def state_path():
    return os.path.join(home(), 'handoff-loaded.json')


def load_state():
    try:
        with open(state_path(), encoding='utf-8') as f:
            st = json.load(f)
        return st if isinstance(st, dict) else {}
    except Exception:
        return {}


def save_state(state):
    try:
        os.makedirs(home(), exist_ok=True)
        with open(state_path(), 'w', encoding='utf-8') as f:
            json.dump(state, f)
    except Exception:
        pass


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_HANDOFFLOAD') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    defer = os.environ.get('TOI_UU_TOKEN_HANDOFF_DEFER') == '1'
    event = ev.get('hook_event_name') or 'SessionStart'
    sid = str(ev.get('session_id') or '')
    if event == 'UserPromptSubmit':
        if not defer:
            return
        waiting = load_state().get('_waiting', {})
        if sid not in waiting:
            return
        state = load_state()
        state.get('_waiting', {}).pop(sid, None)
        save_state(state)
        if not is_go_ahead(ev.get('prompt') or ''):
            return
    elif ev.get('source') not in ('clear', 'startup'):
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
    state = load_state()
    if state.get(path) == mtime:
        return
    if event == 'SessionStart' and defer:
        w = state.setdefault('_waiting', {})
        now = time.time()
        for k in [k for k, v in w.items() if now - v > 86400]:
            w.pop(k)
        w[sid] = now
        save_state(state)
        return
    with open(path, encoding='utf-8', errors='ignore') as f:
        text = f.read(MAX_CHARS + 1)
    if not text.strip():
        return
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + '\n...(cut)'
    state[path] = mtime
    save_state(state)
    mins = int(age_h * 60)
    ctx = ('[toi-uu-token] Handoff from the previous session (%s, written %d min ago):\n%s\n'
           '=> If the user replies with a short go-ahead ("tiếp", "t", "tiếp tục", "continue", "ok", "go"): start your reply '
           'with ONE line in their language, e.g. "Đã nạp bàn giao: <task in a few words>", then do the Next step above '
           'right away without asking again; read only the files it points to. If this handoff clearly belongs to another '
           'role/tab than yours, say so in one line and do not do it. If they ask for something else, follow them '
           'instead.' % (path, mins, text.strip()))
    print(json.dumps({'hookSpecificOutput': {'hookEventName': event, 'additionalContext': ctx}}, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
