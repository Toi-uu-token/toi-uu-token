#!/usr/bin/env python3
"""toi-uu-token: on the 5th file edit in a session, suggest handing the mechanical rest to the cheap `tho` agent (PostToolUse: Write|Edit).

The `tho` agent (agents/tho.md) runs on a cheaper model at low effort: clear, step-by-step edits cost far less there
than in the main session. Said once per session; skipped inside subagents. The user does nothing — this is for Claude.
Never blocks; any error -> exit 0 silently. Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_DELEGATE=1.
"""
import json, os, sys, tempfile

AT = 5
MSG = ('[toi-uu-token] 5 file edits in this session. If the remaining work is mechanical and already clear step by '
       'step, hand it to the `toi-uu-token:tho` agent (cheaper model) with exact steps; otherwise ignore this.')


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_DELEGATE') == '1':
        return
    ev = json.load(sys.stdin)
    if ev.get('agent_id') or (ev.get('tool_name') or '') not in ('Write', 'Edit'):
        return
    sid = ''.join(c for c in str(ev.get('session_id') or 'no-sid') if c.isalnum() or c in '-_')
    d = os.path.join(tempfile.gettempdir(), 'toi-uu-token-delegate')
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, sid + '.json')
    try:
        n = json.load(open(f)).get('n', 0)
    except Exception:
        n = 0
    n += 1
    json.dump({'n': n}, open(f, 'w'))
    if n == AT:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': MSG}},
                         ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
