#!/usr/bin/env python3
"""toi-uu-token: nudge to batch tool calls (PostToolUse: Bash|Read|Grep|Glob|Edit|Write).

Every API turn re-reads the whole context. When the last >= 3 consecutive assistant turns each made only one
small tool call, add one line of additionalContext (at streak 3, 8, 13, ...: at most once per 5 calls).
Reads the transcript tail only. Never blocks; skips subagents; any error -> exit 0 silently.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_BATCH=1.
"""
import json
import os
import sys

SMALL = {'Bash', 'Read', 'Grep', 'Glob', 'Edit', 'Write'}
TAIL = 600000
MSG = ('[toi-uu-token] %d turns in a row made a single small tool call each (every turn re-reads the whole context). '
       'Batch independent reads/commands into one turn, or one script (`python3 - <<\'EOF\'` or chain with `;`) '
       'that prints only what you need.')


def streak(tp, name, tid):
    with open(tp, 'rb') as f:
        f.seek(0, 2)
        n = f.tell()
        f.seek(max(0, n - TAIL))
        lines = f.read().decode('utf-8', 'ignore').split('\n')
    if n > TAIL:
        lines = lines[1:]
    reqs, order = {}, []        # order: assistant message ids; None = a human message
    for l in lines:
        if not l.strip():
            continue
        try:
            m = json.loads(l)
        except Exception:
            continue
        if not isinstance(m, dict) or m.get('isSidechain'):
            continue
        t, msg = m.get('type'), m.get('message') or {}
        if t == 'assistant':
            mid = msg.get('id') or m.get('uuid')
            if mid not in reqs:
                reqs[mid] = []
                order.append(mid)
            for b in msg.get('content') or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    reqs[mid].append((b.get('name'), b.get('id')))
        elif t == 'user' and not m.get('isMeta') and not m.get('isCompactSummary'):
            c = msg.get('content')
            if isinstance(c, str) or not any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c or []):
                order.append(None)
    if tid and not any(i == tid for ds in reqs.values() for _, i in ds):
        reqs['__current__'] = [(name, tid)]     # in case the running turn is not written yet
        order.append('__current__')
    n_turns = 0
    for mid in reversed(order):
        if mid is None:
            break
        ds = reqs[mid]
        if len(ds) == 1 and ds[0][0] in SMALL:
            n_turns += 1
        else:
            break
    return n_turns


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_BATCH') == '1':
        return
    try:
        ev = json.load(sys.stdin)
        name = ev.get('tool_name') or ''
        if ev.get('agent_id') or name not in SMALL or not ev.get('transcript_path'):
            return
        c = streak(ev['transcript_path'], name, ev.get('tool_use_id'))
        if c >= 3 and (c - 3) % 5 == 0:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse',
                                                     'additionalContext': MSG % c}}))
    except Exception:
        pass


if __name__ == '__main__':
    main()
    sys.exit(0)
