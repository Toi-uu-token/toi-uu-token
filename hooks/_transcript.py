"""Shared helper: read the last assistant usage entry from a Claude Code transcript (tail only, never the whole file)."""
import json
import os
from datetime import datetime

TAIL = 262_144


def vi(viet, anh):
    """Text the USER sees: Vietnamese by default; English when TOI_UU_TOKEN_LANG=en."""
    return anh if os.environ.get('TOI_UU_TOKEN_LANG', '').lower().startswith('en') else viet


def noi(say):
    """Câu NGƯỜI DÙNG cần thấy -> nhờ Claude nói ở đầu câu trả lời (chữ thường, không tiền tố).
    CẤM systemMessage: Claude Code gắn tiền tố tiếng Anh ("SessionStart:clear says:") vào MỖI dòng, khung ``` vỡ
    thành chữ, điện thoại không chép được (người dùng thử 14/12). Test test_khong_systemMessage giữ luật này."""
    return ('\n[tell the user] Start your next reply with this for the user, word for word, as plain text '
            '(no prefix, no code box): ' + say)


def last_usage(path):
    """-> (context_tokens, model, timestamp datetime|None) of the last assistant message, or (0, '', None)."""
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - TAIL))
            lines = f.read().decode('utf-8', 'ignore').splitlines()
    except Exception:
        return 0, '', None
    for line in reversed(lines):
        if '"usage"' not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        m = o.get('message') or {}
        u = m.get('usage')
        if o.get('type') != 'assistant' or not u:
            continue
        ctx = (u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0)
               + u.get('cache_creation_input_tokens', 0))
        ts = None
        try:
            ts = datetime.fromisoformat(str(o.get('timestamp')).replace('Z', '+00:00'))
        except ValueError:
            pass
        return ctx, (m.get('model') or '').replace('claude-', ''), ts
    return 0, '', None
