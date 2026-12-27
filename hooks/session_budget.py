#!/usr/bin/env python3
"""toi-uu-token: nudge once when a session reaches 40 tool calls or 185k context (PostToolUse). Never blocks.

Counts tool calls per session in a temp file; context = last assistant usage in the transcript.
The nudge asks the model to write a <=10-line handoff note (HANDOFF.md) and keep going. It never suggests /clear:
only cold_session.py does, when the user comes back after more than 1 hour.
The context mark sits ~15k below the auto-compaction point, so the note is written before the chat is summarised.
Repeats every further 40 calls. Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_BUDGET=1. Tune: TOI_UU_TOKEN_CALLS, TOI_UU_TOKEN_CTX.
"""
import json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import last_usage, noi, vi  # noqa: E402
from early_compact import diem_nen, nen_som  # noqa: E402

CALLS = int(os.environ.get('TOI_UU_TOKEN_CALLS', 40))
CTX = int(os.environ.get('TOI_UU_TOKEN_CTX', 185_000))
TRUOC_NEN = 15_000      # nén ở ~200k → nhắc ở 185k; máy đặt mức nén thấp hơn thì nhắc sớm theo


def state_path(sid):
    d = os.path.join(tempfile.gettempdir(), 'toi-uu-token-budget')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, (sid or 'unknown').replace('/', '_') + '.json')


def moc_ctx(cwd, model):
    d = None if 'TOI_UU_TOKEN_CTX' in os.environ else diem_nen(cwd, model)
    return min(CTX, max(d - TRUOC_NEN, 50_000)) if d else CTX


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
    moc = moc_ctx(ev.get('cwd') or '', model)
    why = why_vi = None
    if st['calls'] >= st['next']:
        why, why_vi = f'{st["calls"]} tool calls', f'Claude đã làm {st["calls"]} bước trong phiên này'
        st['next'] += CALLS
    elif ctx >= moc and not st['ctx_warned']:
        why, why_vi = f'context {ctx // 1000}k tokens', 'chat đã quá dài'
    if why and ctx >= moc:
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
    auto = nen_som(ev.get('cwd') or '', model)
    msg = (f'[toi-uu-token] This session has reached {why}. Finish the current small step, then write a <=10-line HANDOFF.md '
           '(goal, done + key numbers, state, exact next step) so the work survives a compaction, and keep going. '
           'Do not suggest /clear: this plugin suggests it only when the user comes back after more than 1 hour. ')
    msg += ('Auto-compaction is on: tell the user at most one short line, in their language: "máy tự nén, không cần /clear" '
            '(English: "auto-compaction on, no /clear needed").' if auto else
            'Tell the user at most one short line, in their language: "đã lưu bàn giao, làm tiếp" (English: "handoff saved, continuing").')
    out = {'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': msg}}
    if said:
        out['hookSpecificOutput']['additionalContext'] += (' The user already saw this tip once in this session — '
                                                            'mention it in one short line at most.')
    else:
        out['hookSpecificOutput']['additionalContext'] += noi(vi(f'Tối ưu token: {why_vi}. Máy sẽ tự nén, bạn không cần /clear.',
                                   f'toi-uu-token: {why} — auto-compaction on, no /clear needed.') if auto else
                                vi(f'Tối ưu token: {why_vi}. Claude tự ghi bàn giao rồi làm tiếp, bạn không phải làm gì.',
                                   f'toi-uu-token: {why} — Claude saves a handoff note and keeps going.'))
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
