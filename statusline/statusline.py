#!/usr/bin/env python3
"""toi-uu-token status line (0 model tokens):  bước 12/40 · chat ~85 nghìn chữ · opus-4 · high  (TOI_UU_TOKEN_LANG=en -> English)

calls <- counter kept by hooks/session_budget.py; ctx + model <- last assistant usage in the transcript.
With claude.ai Pro/Max the JSON has rate_limits -> adds `5h NN% · wk NN%`.
Effort comes from the status-line JSON when Claude Code provides it. Any failing part is dropped, never hangs.
Enable in settings.json:  "statusLine": {"type": "command", "command": "python3 <path>/statusline/statusline.py"}
"""
import json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'hooks'))
from _transcript import last_usage, vi  # noqa: E402

CALLS = int(os.environ.get('TOI_UU_TOKEN_CALLS', 40))
CTX = int(os.environ.get('TOI_UU_TOKEN_CTX', 150_000))


def calls(sid):
    p = os.path.join(tempfile.gettempdir(), 'toi-uu-token-budget', sid.replace('/', '_') + '.json')
    try:
        with open(p, encoding='utf-8') as f:
            n = json.load(f)['calls']
    except Exception:
        n = 0
    return vi(f'bước {n}/{CALLS}', f'calls {n}/{CALLS}') + (vi(' ⚠ bàn giao', ' ⚠ hand off') if n >= CALLS else '')


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        d = {}
    out = []
    if d.get('session_id'):
        out.append(calls(d['session_id']))
    ctx, model, _ = last_usage(d.get('transcript_path') or '')
    if ctx:
        out.append(vi(f'chat ~{ctx // 1000} nghìn chữ', f'ctx {ctx // 1000}k') + (' ⚠' if ctx >= CTX else ''))
    m = (d.get('model') or {}).get('display_name') if isinstance(d.get('model'), dict) else None
    if m or model:
        out.append(m or model)
    eff = d.get('effort')
    if isinstance(eff, dict):
        eff = eff.get('level')
    if eff:  # chữ người dùng thấy phải tiếng Việt đời thường (14/12)
        out.append(vi({'low': 'nghĩ nhanh', 'medium': 'nghĩ vừa', 'high': 'nghĩ kỹ', 'xhigh': 'nghĩ rất kỹ',
                        'max': 'nghĩ tối đa'}.get(str(eff), str(eff)), str(eff)))
    rl = d.get('rate_limits') if isinstance(d.get('rate_limits'), dict) else {}
    for key, label in (('five_hour', vi('5 giờ', '5h')), ('seven_day', vi('tuần', 'wk'))):
        try:
            pct = float((rl.get(key) or {}).get('used_percentage'))
        except (TypeError, ValueError, AttributeError):
            continue
        out.append(f'{label} {pct:.0f}%' + (' ⚠' if pct >= 90 else ''))
    print(' · '.join(out) or vi('Tối ưu token', 'toi-uu-token'))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print('Tối ưu token')
