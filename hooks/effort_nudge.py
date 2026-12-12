#!/usr/bin/env python3
"""toi-uu-token: light message while thinking effort is xhigh/max -> one plain line suggesting /effort medium (UserPromptSubmit).

Hooks cannot change the model or effort; only the user can (type /effort). So this hook only READS the effort the
session is running at (each assistant line in the transcript carries `effort`) and speaks when it is mismatched:
a short, plain message (<= 40 chars, no question / analysis words) while effort is xhigh or max. Silent otherwise,
and at most once per 45 minutes per session. Never blocks; any error -> exit 0 silently.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_EFFORT=1.
"""
import json, os, re, sys, tempfile, time

HIGH = ('xhigh', 'max')
QUIET_MIN = 45
NOT_LIGHT = re.compile(r'\?|tại\s+sao|vì\s+sao|phân\s+tích|so\s+sánh|giải\s+thích|kết\s+luận|thiết\s+kế|kế\s+hoạch'
                       r'|why|analy[sz]e|compare|explain|design|plan', re.I)


def current_effort(tp):
    try:
        with open(tp, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 1048576))
            lines = f.read().decode('utf-8', 'ignore').splitlines()
    except Exception:
        return None
    for l in reversed(lines):
        if '"effort"' not in l:
            continue
        try:
            o = json.loads(l)
        except Exception:
            continue
        if o.get('type') == 'assistant' and o.get('effort'):
            return o['effort']
    return None


def said_recently(sid):
    d = os.path.join(tempfile.gettempdir(), 'toi-uu-token-effort')
    f = os.path.join(d, ''.join(c for c in sid if c.isalnum() or c in '-_') or 'no-sid')
    now = time.time()
    try:
        if now - os.path.getmtime(f) < QUIET_MIN * 60:
            return True
    except OSError:
        pass
    os.makedirs(d, exist_ok=True)
    open(f, 'w').close()
    return False


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_EFFORT') == '1':
        return
    d = json.load(sys.stdin)
    p = (d.get('prompt') or '').strip()
    if not p or len(p) > 40 or p.startswith(('/', '<', '!')) or NOT_LIGHT.search(p):
        return
    eff = current_effort(d.get('transcript_path') or '')
    if eff not in HIGH or said_recently(str(d.get('session_id') or '')):
        return
    en = os.environ.get('TOI_UU_TOKEN_LANG') == 'en'
    line = ('⚙️ Light task — type /effort medium (Claude thinks less deeply, uses less of your limit).' if en else
            '⚙️ Việc nhẹ — gõ /effort medium (Claude bớt nghĩ sâu, đỡ tốn lượt).')
    msg = ('[toi-uu-token] Short, light message while thinking effort is %s. Answer normally; end your reply with this '
           'exact line in the user\'s language: "%s"' % (eff, line))
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': msg}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
