#!/usr/bin/env python3
"""toi-uu-token: block shell wait loops that can never end (PreToolUse: Bash).

1. A while/until loop that sleeps and polls with `pgrep -f "pattern"`: pgrep -f also matches the loop's own
   command line (it contains the pattern), so the loop never exits. Fix: put one character in brackets, e.g.
   `pgrep -f "[h]ttp.server 8000"`, or `while kill -0 <PID>`, or run in the background / use a monitor tool.
2. A while/until + sleep loop with no upper bound (no counter, $SECONDS, timeout, seq, kill -0). Fix: add a cap,
   e.g. `i=0; until <cond> || [ $i -ge 240 ]; do sleep 15; i=$((i+1)); done`. Escape: add `# KEEP-RUNNING`.
Any unexpected error -> allow. Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_LOOPGUARD=1.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import vi  # noqa: E402


def block(msgs):
    sys.stderr.write(vi('[Tối ưu token] đã chặn một vòng chờ có thể chạy mãi không dừng:\n- ',
                        '[toi-uu-token] blocked a wait loop that may never end:\n- ') + '\n- '.join(msgs) + '\n')
    sys.exit(2)


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_LOOPGUARD') == '1':
        return
    try:
        cmd = (json.load(sys.stdin).get('tool_input') or {}).get('command', '') or ''
    except Exception:
        return
    if 'KEEP-RUNNING' in cmd:
        return
    errs = []
    is_loop = re.search(r'\b(while|until)\b', cmd) and re.search(r'[;\n]\s*do\b', cmd) and re.search(r'\bsleep\b', cmd)
    if is_loop and re.search(r'\b(while|until)\b[^;]*\bpgrep\b', cmd):
        for m in re.finditer(r'pgrep\s+(?:-\w+\s+)*-\w*f\w*\s+(?:-\w+\s+)*(\"[^\"]*\"|\'[^\']*\'|\S+)', cmd):
            if '[' not in m.group(1):
                errs.append(vi('Vòng chờ dùng `pgrep -f %s` — lệnh này khớp cả chính vòng chờ nên không bao giờ thoát. '
                               'Sửa: đóng ngoặc 1 chữ, vd `pgrep -f "[h]ttp.server 8000"`, hoặc `while kill -0 <PID>`, '
                               'hoặc chạy nền / dùng monitor thay vòng sleep.',
                               'The wait loop uses `pgrep -f %s`, which also matches the loop itself, so it never exits. '
                               'Fix: bracket one character, e.g. `pgrep -f "[h]ttp.server 8000"`, or use '
                               '`while kill -0 <PID>`, or run in the background / use a monitor instead of a sleep loop.')
                            % m.group(1))
                break
    capped = re.search(r'-lt\b|-le\b|-gt\b|-ge\b|SECONDS|\bseq\b|\{1\.\.|\btimeout\b|kill -0', cmd)
    if is_loop and not capped and not errs:
        errs.append(vi('Vòng while/until + sleep không có giới hạn. Thêm trần, vd '
                       '`i=0; until <cond> || [ $i -ge 240 ]; do sleep 15; i=$((i+1)); done` (tối đa 1 giờ), hoặc '
                       '`[ $SECONDS -lt 3600 ]`; tốt hơn: chạy nền hoặc dùng monitor. '
                       'Nếu cố ý chờ không giới hạn: thêm `# KEEP-RUNNING` vào cuối lệnh.',
                       'A while/until + sleep loop has no upper bound. Add a cap, e.g. '
                       '`i=0; until <cond> || [ $i -ge 240 ]; do sleep 15; i=$((i+1)); done` (max 1h), or '
                       '`[ $SECONDS -lt 3600 ]`; better: run in the background or use a monitor. '
                       'If an unbounded wait is intended, add `# KEEP-RUNNING` at the end of the command.'))
    if errs:
        block(errs)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
