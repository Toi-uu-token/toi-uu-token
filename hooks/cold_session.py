#!/usr/bin/env python3
"""toi-uu-token: warn when you come back to a big session after a long break (UserPromptSubmit). Never blocks.

If the last assistant reply is older than 60 minutes and the context is above 50k tokens, the prompt cache has
expired: this message re-pays the whole context at full price. Better: /clear and resume from a handoff note.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_COLD=1. Tune: TOI_UU_TOKEN_COLD_MIN, TOI_UU_TOKEN_COLD_CTX.
"""
import json, os, sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import last_usage, noi, vi  # noqa: E402

MINUTES = int(os.environ.get('TOI_UU_TOKEN_COLD_MIN', 60))
MIN_CTX = int(os.environ.get('TOI_UU_TOKEN_COLD_CTX', 50_000))


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_COLD') == '1':
        return
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    ctx, _, ts = last_usage(ev.get('transcript_path') or '')
    if not ts or ctx < MIN_CTX:
        return
    idle = (datetime.now(timezone.utc) - ts).total_seconds() / 60
    if idle < MINUTES:
        return
    msg = (f'toi-uu-token: this session was idle {idle:.0f} min with {ctx // 1000}k context — the cache has expired, '
           f'so this message re-pays all {ctx // 1000}k at full price. Cheaper: ask for a handoff note, /clear, '
           'and resume from the note. If the user agrees, write the note, then End your reply with the command `/clear` ALONE in its own fenced code block (the phone app then shows a Copy button), and right under it one line: "Phiên mới gõ: t" (English: "New session: type t"). ')
    say = vi(f'Tối ưu token: bạn nghỉ {idle:.0f} phút, chat đang dài — tin này tốn lượt gấp nhiều lần bình thường. '
             'Đỡ tốn: gõ "bàn giao", rồi /clear, rồi gõ: tiếp (hoặc chỉ gõ t) để làm tiếp việc đang dở', msg)
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit',
                                             'additionalContext': '[toi-uu-token] ' + msg +
                                             ' If the user wants to continue anyway, keep this turn short.' + noi(say)}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
