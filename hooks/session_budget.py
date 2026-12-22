#!/usr/bin/env python3
"""toi-uu-token: nudge once when a session reaches 40 tool calls or 150k context (PostToolUse). Never blocks.

Counts tool calls per session in a temp file; context = last assistant usage in the transcript.
The nudge asks the model to write a <=10-line handoff note (HANDOFF.md) and tells the user to /clear.
When auto-compaction is set to run early (early_compact.nen_som) it says no /clear is needed instead.
Repeats every further 40 calls. Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_BUDGET=1. Tune: TOI_UU_TOKEN_CALLS, TOI_UU_TOKEN_CTX.
"""
import json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import last_usage, noi, vi  # noqa: E402
from early_compact import nen_som  # noqa: E402

CALLS = int(os.environ.get('TOI_UU_TOKEN_CALLS', 40))
CTX = int(os.environ.get('TOI_UU_TOKEN_CTX', 150_000))


def state_path(sid):
    d = os.path.join(tempfile.gettempdir(), 'toi-uu-token-budget')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, (sid or 'unknown').replace('/', '_') + '.json')


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_BUDGET') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    sid = ev.get('session_id') or ''
    p = state_path(sid)
    try:
        with open(p, encoding='utf-8') as f:
            st = json.load(f)
    except Exception:
        st = {'calls': 0, 'next': CALLS, 'ctx_warned': False, 'said': False}
    st['calls'] += 1
    ctx, model = last_usage(ev.get('transcript_path') or '')[:2]
    why = why_vi = None
    if st['calls'] >= st['next']:
        why, why_vi = f'{st["calls"]} tool calls', f'Claude đã làm {st["calls"]} bước trong phiên này'
        st['next'] += CALLS
    elif ctx >= CTX and not st['ctx_warned']:
        why, why_vi = f'context {ctx // 1000}k tokens', 'chat đã quá dài'
    if why and ctx >= CTX:
        st['ctx_warned'] = True
    said = st.get('said', False)   # Y1: người dùng chỉ thấy lời nhắc 1 lần/phiên; sau đó chỉ thanh trạng thái báo ⚠
    if why:
        st['said'] = True
    try:
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(st, f)
    except Exception:
        pass
    if not why:
        return
    msg = (f'[toi-uu-token] This session has reached {why}. Every further turn re-pays the whole context. '
           'Finish the current small step, then write a <=10-line HANDOFF.md (goal, done + key numbers, state, '
           'exact next step) and tell the user, in their language: "/clear rồi gõ: tiếp (hoặc chỉ gõ t) để làm tiếp việc đang dở" (English: "/clear, then type: continue"). '
           'End your reply with the command `/clear` ALONE in its own fenced code block (the phone app then shows a Copy button), and right under it one line: "Phiên mới gõ: t" (English: "New session: type t"). '
           'The handoff_load hook reloads HANDOFF.md after /clear, so nothing needs to be pasted.')
    auto = nen_som(ev.get('cwd') or '', model)
    if auto:
        msg = (f'[toi-uu-token] This session has reached {why}. Auto-compaction is on: no /clear needed. Finish the '
               'current small step, then write a <=10-line HANDOFF.md (goal, done + key numbers, state, exact next step) '
               'so the work survives the compaction, and keep going. Tell the user at most one short line, in their '
               'language: "máy tự nén, không cần /clear" (English: "auto-compaction on, no /clear needed").')
    out = {'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': msg}}
    if said:
        out['hookSpecificOutput']['additionalContext'] += (' The user already saw this tip once in this session — '
                                                            'mention it in one short line at most.')
    else:
        out['hookSpecificOutput']['additionalContext'] += noi(vi(f'Tối ưu token: {why_vi}. Máy sẽ tự nén, bạn không cần /clear.',
                                   f'toi-uu-token: {why} — auto-compaction on, no /clear needed.') if auto else
                                vi(f'Tối ưu token: {why_vi}. Claude sẽ tự ghi bàn giao — xong bạn gõ /clear rồi gõ: tiếp (hoặc chỉ gõ t) để làm tiếp việc đang dở',
                                   f'toi-uu-token: {why} — time to hand off and /clear.'))
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
