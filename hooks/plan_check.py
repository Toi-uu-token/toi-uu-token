#!/usr/bin/env python3
"""toi-uu-token: check a plan has 3 lines before ExitPlanMode (PreToolUse, matcher ExitPlanMode).

  ⚡ Physics: <essential work ≈ X min (measured|estimated)> · plan Y min · biggest obstacle: <Z> → remove|keep   (>=2 numbers)
  ✂️ Simplify: A→B <steps|files|questions> — cut <...>
  ⚖️ 80/20: <bottleneck + number> → <20% of work> gives <80% of result> → pick/drop ...
Each may say "not applicable — <reason of >=20 chars>". Default: WARN only (never blocks).
TOI_UU_TOKEN_PLAN_STRICT=1 -> block (exit 2) instead. Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_PLANCHECK=1.
The plan is read from tool_input.plan, else the newest file (<1h old) in <claude_dir>/plans/*.md.
"""
import glob, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import vi  # noqa: E402

NA = re.compile(r'not\s+applicable|n/a|không\s*áp\s*dụng', re.I)
RE_PH = re.compile(r'(?:⚡️?|physics\s*:|v[ậa]t\s*l[ýy]\s*:)\s*(?:physics\s*:|v[ậa]t\s*l[ýy]\s*:)?(.*)', re.I)
RE_SI = re.compile(r'(?:✂️?|simplify\s*:|t[ốo]i\s*gi[ảa]n\s*:)\s*(?:simplify\s*:|t[ốo]i\s*gi[ảa]n\s*:)?(.*)', re.I)
RE_82 = re.compile(r'(?:⚖️?\s*)?80\s*/\s*20\s*:(.*)', re.I)
RE_DEC = re.compile(r'(?:→|->)\s*(remove|keep|gỡ|giữ)\b', re.I)
RE_CUT = re.compile(r'\b(cut|drop|remove|skip)\b|bỏ|—', re.I)
ARROW = re.compile(r'→|->')
NUM = re.compile(r'\d+(?:[.,]\d+)?')
TEMPLATE = ('\n  ⚡ Physics: <essential work ≈ X min (measured|estimated)> · plan Y min · biggest obstacle: <Z> → remove|keep'
            '\n  ✂️ Simplify: A→B <steps|files|questions> — cut <...>'
            '\n  ⚖️ 80/20: <bottleneck + number> → <20% of work> gives <80% of result> → pick/drop …'
            '\n  (any line may be: "not applicable — <reason, >=20 chars>")')


def na_ok(r):
    return bool(NA.search(r)) and len(r.strip()) >= 20


def lines(plan, rx):
    for d in plan.splitlines():
        m = rx.search(d)
        if m:
            yield m.group(1).strip()


def check_physics(plan):
    for r in lines(plan, RE_PH):
        if na_ok(r) or (len(NUM.findall(r)) >= 2 and RE_DEC.search(r)):
            return None
    return '⚡ Physics line (≥2 numbers + "→ remove|keep")'


def check_simplify(plan):
    for r in lines(plan, RE_SI):
        if na_ok(r) or (len(r) >= 15 and NUM.search(r) and RE_CUT.search(r)):
            return None
    return '✂️ Simplify line (A→B … — cut <what>)'


def check_8020(plan):
    for r in lines(plan, RE_82):
        if na_ok(r) or (len(r) >= 20 and NUM.search(r) and len(ARROW.findall(r)) >= 2):
            return None
    return '⚖️ 80/20 line (bottleneck + number → 20% of work → pick/drop)'


def get_plan(d):
    p = str((d.get('tool_input') or {}).get('plan') or '')
    if p.strip():
        return p
    cdir = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
    fs = [f for f in glob.glob(os.path.join(cdir, 'plans', '*.md')) if time.time() - os.path.getmtime(f) < 3600]
    return open(max(fs, key=os.path.getmtime), encoding='utf-8', errors='replace').read() if fs else ''


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_PLANCHECK') == '1':
        return
    try:
        d = json.load(sys.stdin)
    except Exception:
        return
    if d.get('tool_name') != 'ExitPlanMode':
        return
    plan = get_plan(d)
    if not plan.strip():
        return
    missing = [x for x in (check_physics(plan), check_simplify(plan), check_8020(plan)) if x]
    if not missing:
        return
    msg = ('[toi-uu-token] The plan is missing: ' + ' · '.join(missing) + '. Add to the plan:' + TEMPLATE +
           '\n  Write these lines in the user\'s language — for Vietnamese use the labels "⚡ Vật lý:", '
           '"✂️ Tối giản:", "⚖️ 80/20:" and the words "→ gỡ|giữ", "bỏ".')
    if os.environ.get('TOI_UU_TOKEN_PLAN_STRICT') == '1':
        sys.stderr.write(msg + '\n')
        sys.exit(2)
    short = [m.split(' line')[0] for m in missing]
    ten = {'⚡ Physics': '⚡ Vật lý', '✂️ Simplify': '✂️ Tối giản'}
    say = vi('Tối ưu token: Claude sẽ thêm vài dòng cân nhắc (' + ', '.join(ten.get(x, x) for x in short) +
             ') để kế hoạch gọn hơn',
             'toi-uu-token: plan is missing ' + ', '.join(short))
    print(json.dumps({'systemMessage': say,
                      'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'additionalContext': msg}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
