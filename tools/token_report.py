#!/usr/bin/env python3
"""token_report.py — how many tokens does Claude Code really burn per action, week by week? (0 model tokens)

- Reads every transcript in ~/.claude/projects (main sessions + subagents) and counts each API call ONCE
  (dedupe by message id: resumed sessions copy old messages into a new file).
- Weights tokens like the API price list: input 1 · output 5 · cache write 1.25 · cache read 0.1
  ("weighted tokens" ~ cost / usage-limit burn for one model).
- Merges every call into a small ledger CSV, so history survives Claude Code's transcript cleanup
  (default `cleanupPeriodDays` = 30: older transcripts are deleted at startup).
- Baseline = ~/.claude/stats-cache.json (written by /stats) when it covers an earlier period than the ledger.

Usage: python3 token_report.py [--weeks 8] [--ledger PATH] [--no-merge] [--claude-dir PATH]
"""
import argparse
import csv
import glob
import json
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks'))
try:
    from _transcript import vi  # chữ người dùng thấy: tiếng Việt mặc định, TOI_UU_TOKEN_LANG=en → English
except Exception:  # chạy lẻ ngoài gói
    def vi(viet, anh):
        return anh if os.environ.get('TOI_UU_TOKEN_LANG', '').lower().startswith('en') else viet

W = {'inp': 1.0, 'out': 5.0, 'cw': 1.25, 'cr': 0.1}
FIELDS = ['id', 'ts', 'project', 'session', 'sub', 'model', 'inp', 'out', 'cw', 'cr', 'tools']
NUM = ('sub', 'inp', 'out', 'cw', 'cr', 'tools')


def scan(claude_dir):
    """API calls found in transcripts: {message id: row}. Tools = distinct tool_use ids of that call."""
    root = os.path.join(claude_dir, 'projects')
    calls, tool_ids = {}, {}
    for path in glob.glob(os.path.join(root, '**', '*.jsonl'), recursive=True):
        rel = os.path.relpath(path, root).split(os.sep)
        if len(rel) < 2:
            continue
        project, session, in_sub = rel[0], rel[1].removesuffix('.jsonl'), 'subagents' in rel
        try:
            fh = open(path, encoding='utf-8', errors='replace')
        except OSError:
            continue
        with fh:
            for line in fh:
                if '"usage"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get('message')
                if d.get('type') != 'assistant' or not isinstance(m, dict):
                    continue
                u = m.get('usage')
                key = m.get('id') or d.get('requestId') or d.get('uuid')
                if not u or not key or m.get('model') == '<synthetic>':
                    continue
                ids = tool_ids.setdefault(key, set())
                for c in m.get('content') or []:
                    if isinstance(c, dict) and c.get('type') == 'tool_use':
                        ids.add(c.get('id'))
                row = {'id': key, 'ts': d.get('timestamp') or '', 'project': project, 'session': session,
                       'sub': int(in_sub or bool(d.get('isSidechain'))), 'model': m.get('model') or '',
                       'inp': u.get('input_tokens') or 0, 'out': u.get('output_tokens') or 0,
                       'cw': u.get('cache_creation_input_tokens') or 0,
                       'cr': u.get('cache_read_input_tokens') or 0}
                old = calls.get(key)
                if old is None:
                    calls[key] = row
                else:
                    for k in ('inp', 'out', 'cw', 'cr', 'sub'):
                        old[k] = max(old[k], row[k])
    for key, row in calls.items():
        row['tools'] = len(tool_ids.get(key, ()))
    return calls


def load_ledger(path):
    rows = {}
    if os.path.exists(path):
        with open(path, newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                for k in NUM:
                    r[k] = int(float(r.get(k) or 0))
                rows[r['id']] = r
    return rows


def merge(ledger, fresh):
    added = 0
    for key, row in fresh.items():
        old = ledger.get(key)
        if old is None:
            ledger[key] = row
            added += 1
        else:
            for k in NUM:
                old[k] = max(old[k], row[k])
    return added


def save_ledger(path, rows):
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in sorted(rows.values(), key=lambda r: r['ts']):
            w.writerow({k: r.get(k, '') for k in FIELDS})
    os.replace(tmp, path)


def weighted(r):
    return sum(W[k] * r[k] for k in W)


def ctx(r):
    return r['inp'] + r['cw'] + r['cr']


def summarize(rs):
    if not rs:
        return None
    wt = [weighted(r) for r in rs]
    total, tools, cx = sum(wt), sum(r['tools'] for r in rs), [ctx(r) for r in rs]
    per_sess = {}
    for r in rs:
        if not r['sub']:
            per_sess[(r['project'], r['session'])] = per_sess.get((r['project'], r['session']), 0) + 1
    acting = [r for r in rs if r['tools']]
    return {'calls': len(rs), 'sessions': len(per_sess), 'tools': tools, 'W': total,
            'W_call': total / len(rs), 'W_tool': total / tools if tools else float('nan'),
            'ctx_med': statistics.median(cx), 'ctx_150': sum(c > 150_000 for c in cx) / len(rs),
            'hit': sum(r['cr'] for r in rs) / max(1, sum(cx)),
            'par': sum(r['tools'] >= 2 for r in acting) / max(1, len(acting)),
            'sub': sum(w for w, r in zip(wt, rs) if r['sub']) / total if total else 0.0,
            'len_med': statistics.median(per_sess.values()) if per_sess else 0}


def cleanup_days(claude_dir):
    try:
        with open(os.path.join(claude_dir, 'settings.json'), encoding='utf-8') as f:
            return json.load(f).get('cleanupPeriodDays', 30)
    except (OSError, ValueError):
        return 30


DONATE_WHERE = 'mục "Ủng hộ" trong README của toi-uu-token'
DONATE_EVERY_DAYS = 30


def donate_hint(first, last, claude_dir, now):
    """One gentle line, only when the user's own tool-call cost dropped ≥30%, at most once per 30 days.
    Off: TOI_UU_TOKEN_NO_DONATE=1. Makes no claim that toi-uu-token caused the drop."""
    if os.environ.get('TOI_UU_TOKEN_NO_DONATE') == '1' or not first.get('W_tool') or not last.get('W_tool'):
        return ''
    drop = 1 - last['W_tool'] / first['W_tool']
    if drop < 0.30:
        return ''
    stamp = os.path.join(os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(claude_dir, 'toi-uu-token'), 'donate-shown')
    try:
        if now.timestamp() - os.path.getmtime(stamp) < DONATE_EVERY_DAYS * 86400:
            return ''
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(stamp), exist_ok=True)
        open(stamp, 'w').write(now.isoformat())
    except OSError:
        return ''
    return vi(f'💛 Mỗi bước công cụ của bạn nay tốn ít hơn {100 * drop:.0f}% so với tuần cũ nhất. Nếu Tối ưu token có '
              f'ích, bạn có thể ủng hộ tuỳ tâm — xem {DONATE_WHERE}. (Tối đa 1 lần/30 ngày; tắt: TOI_UU_TOKEN_NO_DONATE=1.)',
              f'💛 Your cost per tool call is {100 * drop:.0f}% lower than in your oldest week. If toi-uu-token helped, '
              f'you can support it with any amount — see {DONATE_WHERE}. (Shown at most once per 30 days; '
              'hide with TOI_UU_TOKEN_NO_DONATE=1.)')


def plain_week(rows, now):
    """Người mới: 3 con số đời thường của 7 ngày qua (code tính, AI chỉ chép lại)."""
    week = [r for r in rows if now - timedelta(days=7) <= r['_t'] < now]
    if len(week) < 20:
        return None
    sess = {}
    for r in sorted(week, key=lambda r: r['_t']):
        sess.setdefault((r['project'], r['session']), []).append(r)
    total = sum(weighted(r) for r in week)
    early, late = [], []
    for rs in sess.values():
        main_rs = [r for r in rs if not r['sub']]
        for i, r in enumerate(main_rs):
            if i < 10:
                early.append(weighted(r))
            elif i >= 40:
                late.append(weighted(r))
    top = sorted((sum(weighted(r) for r in rs) for rs in sess.values()), reverse=True)[:3]
    ctx_med = statistics.median(ctx(r) for r in week)
    return {'chats': len(sess), 'steps': len(week), 'ctx_med': ctx_med, 'pages': ctx_med / 650,
            'ratio': (statistics.median(late) / statistics.median(early)) if len(late) >= 20 and early else None,
            'top3': sum(top) / total if total else 0.0}


def print_plain(p):
    n = lambda x: f'{x:,.0f}'.replace(',', '.')
    if not p:
        print(vi('Máy chưa có đủ lịch sử 7 ngày qua để đo.', 'Not enough history in the last 7 days.'))
        return
    print(vi(f'7 ngày qua: {n(p["chats"])} cuộc chat, Claude làm {n(p["steps"])} bước.',
             f'Last 7 days: {n(p["chats"])} chats, {n(p["steps"])} Claude steps.'))
    print(vi(f'① Mỗi bước, Claude đọc lại cả cuộc chat: trung bình ~{p["ctx_med"] / 1e3:.0f} nghìn token '
             f'(token = mẩu chữ Claude đếm để trừ lượt), cỡ {n(round(p["pages"], -1))} trang sách.',
             f'① Each step re-reads the whole chat: ~{p["ctx_med"] / 1e3:.0f}k tokens on average '
             f'(token = the text unit usage is counted in), about {n(round(p["pages"], -1))} book pages.'))
    if p['ratio']:
        print(vi(f'② Chat càng dài càng đắt: từ bước thứ 40 trở đi, mỗi bước tốn gấp {str(round(p["ratio"], 1)).replace(".", ",")} lần '
                 f'10 bước đầu chat.',
                 f'② Long chats cost more: from step 40 on, each step costs {p["ratio"]:.1f}× the first 10.'))
    else:
        print(vi('② Chat của bạn thường ngắn (ít khi quá 40 bước) — tốt, giữ vậy.',
                 '② Your chats are usually short (rarely past 40 steps) — good.'))
    print(vi(f'③ 3 cuộc chat tốn nhất ăn {pct(p["top3"])} lượng dùng cả tuần.',
             f'③ Your 3 most expensive chats used {pct(p["top3"])} of the week.'))


def pct(x):
    return f'{100 * x:.0f}%'


def install_time(claude_dir):
    """Ngày cài = file installed-at do móc day7_note ghi ở lần mở đầu tiên sau khi cài (nội dung = giây epoch)."""
    p = os.path.join(os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(claude_dir, 'toi-uu-token'), 'installed-at')
    try:
        raw = open(p, encoding='utf-8').read().strip()
        return datetime.fromtimestamp(int(raw) if raw else os.path.getmtime(p), timezone.utc)
    except (OSError, ValueError):
        return None


def before_after(rows, inst, now):
    """1 dòng: 7 ngày TRƯỚC ngày cài so với 7 ngày SAU ngày cài, trên chính máy người dùng (code tính, 0 token)."""
    if inst is None:
        return None
    d = f'{inst.astimezone():%d/%m}'
    if now < inst + timedelta(days=7):
        left = max(1, (inst + timedelta(days=7) - now).days + 1)
        return vi(f'📏 Cài ngày {d}: còn {left} ngày nữa mới đủ 7 ngày sau cài để so với 7 ngày trước cài.',
                  f'📏 Installed {d}: {left} more day(s) until 7 days after install can be compared with 7 days before.')
    b = summarize([r for r in rows if inst - timedelta(days=7) <= r['_t'] < inst])
    a = summarize([r for r in rows if inst <= r['_t'] < inst + timedelta(days=7)])
    if not b or b['calls'] < 20:
        return vi(f'📏 Cài ngày {d}: máy chưa có đủ lịch sử 7 ngày TRƯỚC khi cài nên không có mốc "trước" để so — '
                  'xem các tuần trong bảng thay thế.',
                  f'📏 Installed {d}: not enough history in the 7 days BEFORE install, so there is no "before" baseline.')
    if not a or a['calls'] < 20:
        return vi(f'📏 Cài ngày {d}: 7 ngày sau cài dùng quá ít (<20 lượt gọi) để so.',
                  f'📏 Installed {d}: too little use in the 7 days after install (<20 calls) to compare.')
    key = 'W_tool' if b['tools'] and a['tools'] else 'W_call'
    ch = 100 * (a[key] / b[key] - 1)
    unit = vi('mỗi bước công cụ', 'per tool call') if key == 'W_tool' else vi('mỗi lượt gọi', 'per call')
    return vi(f'📏 7 ngày trước cài ({d}) → 7 ngày sau cài: {unit} {b[key] / 1e3:.1f}k → {a[key] / 1e3:.1f}k token '
              f'({ch:+.0f}%); chat trung vị {b["ctx_med"] / 1e3:.0f}k → {a["ctx_med"] / 1e3:.0f}k. '
              'Số của chính máy bạn; thay đổi có thể do việc làm khác nhau, không chắc chỉ do gói.',
              f'📏 7 days before install ({d}) → 7 days after: {unit} {b[key] / 1e3:.1f}k → {a[key] / 1e3:.1f}k tokens '
              f'({ch:+.0f}%); median chat {b["ctx_med"] / 1e3:.0f}k → {a["ctx_med"] / 1e3:.0f}k. '
              'Your own numbers; the change may come from different work, not only from the package.')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--weeks', type=int, default=8)
    ap.add_argument('--claude-dir', default=os.path.expanduser('~/.claude'))
    ap.add_argument('--ledger', default=None, help='default: <claude-dir>/token-ledger.csv')
    ap.add_argument('--no-merge', action='store_true', help='do not write the ledger')
    ap.add_argument('--de-hieu', '--plain', dest='plain', action='store_true',
                    help='3 con số đời thường cho người mới (7 ngày qua)')
    a = ap.parse_args()
    ledger_path = a.ledger or os.path.join(a.claude_dir, 'token-ledger.csv')

    ledger = load_ledger(ledger_path)
    added = merge(ledger, scan(a.claude_dir))
    if not a.no_merge:
        save_ledger(ledger_path, ledger)
    rows = []
    for r in ledger.values():
        try:
            r['_t'] = datetime.fromisoformat(r['ts'].replace('Z', '+00:00'))
        except ValueError:
            continue
        rows.append(r)
    if not rows:
        print(vi('Chưa có lịch sử để đo — dùng Claude Code 2–3 ngày rồi đo lại.',
                 'No API calls found under ' + os.path.join(a.claude_dir, 'projects')))
        return
    rows.sort(key=lambda r: r['_t'])
    ba = before_after(rows, install_time(a.claude_dir), datetime.now(timezone.utc))
    if a.plain:
        print_plain(plain_week(rows, datetime.now(timezone.utc)))
        if ba:
            print(ba)
        return
    start = rows[0]['_t'].astimezone()
    print(vi(f'Sổ {ledger_path}: {len(rows):,} lượt gọi từ {start:%d/%m/%Y} (+{added:,} mới lần này).'.replace(',', '.'),
             f'Ledger {ledger_path}: {len(rows):,} API calls since {start:%Y-%m-%d} (+{added:,} new this run).'))
    keep = cleanup_days(a.claude_dir)
    if keep <= 60:
        print(vi(f'⚠ Claude Code tự xoá lịch sử chat cũ hơn {keep} ngày — chạy lệnh đo ít nhất {keep - 5} ngày/lần, '
                 'hoặc tăng "cleanupPeriodDays" trong settings.json.',
                 f'⚠ Claude Code deletes transcripts older than {keep} days — run this at least every '
                 f'{keep - 5} days, or set "cleanupPeriodDays" higher in settings.json.'))

    now = datetime.now(timezone.utc)
    print(vi('\ntuần từ   phiên   gọi  c.cụ  ssg  chat_tv  >150k  đệm  W(tr)  W/gọi  W/c.cụ  phụ  gọi/phiên',
             '\nweek from   sess  calls  tools  par  ctx_med  >150k  hit   W(M)  W/call  W/tool  sub   calls/sess'))
    weeks = []
    for k in range(a.weeks - 1, -1, -1):
        hi = now - timedelta(days=7 * k)
        lo = hi - timedelta(days=7)
        s = summarize([r for r in rows if lo <= r['_t'] < hi])
        if s:
            weeks.append(s)
            print(f"{lo.astimezone():%Y-%m-%d} {s['sessions']:5d} {s['calls']:6d} {s['tools']:6d} {pct(s['par']):>4}"
                  f" {s['ctx_med'] / 1e3:7.0f}k {pct(s['ctx_150']):>5} {pct(s['hit']):>4} {s['W'] / 1e6:6.1f}"
                  f" {s['W_call'] / 1e3:6.1f}k {s['W_tool'] / 1e3:6.1f}k {pct(s['sub']):>4} {s['len_med']:6.0f}")
    if len(weeks) >= 2:
        f, l = weeks[0], weeks[-1]
        d_call, d_tool = 100 * (l['W_call'] / f['W_call'] - 1), 100 * (l['W_tool'] / f['W_tool'] - 1)
        print(vi(f"\nTuần cũ nhất → 7 ngày qua: {f['W_call'] / 1e3:.1f}k → {l['W_call'] / 1e3:.1f}k mỗi lượt gọi "
                 f"({d_call:+.0f}%), {f['W_tool'] / 1e3:.1f}k → {l['W_tool'] / 1e3:.1f}k mỗi bước công cụ ({d_tool:+.0f}%).",
                 f"\nOldest week → last 7 days: {f['W_call'] / 1e3:.1f}k → {l['W_call'] / 1e3:.1f}k per call "
                 f"({d_call:+.0f}%), {f['W_tool'] / 1e3:.1f}k → {l['W_tool'] / 1e3:.1f}k per tool call ({d_tool:+.0f}%)."))
    if ba:
        print('\n' + ba)
    if len(weeks) >= 2:
        hint = donate_hint(weeks[0], weeks[-1], a.claude_dir, now)
        if hint:
            print('\n' + hint)
    print(vi('\nW = token quy đổi (vào 1 · ra 5 · ghi đệm 1,25 · đọc đệm 0,1). ssg = tỉ lệ lượt chạy ≥2 công cụ song song. '
             'chat_tv = độ dài chat trung vị mỗi lượt. đệm = phần đọc lại từ bộ đệm. phụ = phần của agent phụ.',
             '\nW = weighted tokens (in 1 · out 5 · cache write 1.25 · cache read 0.1). par = share of acting calls '
             'with ≥2 tools in parallel. ctx = prompt size per call. hit = cache read / prompt. sub = subagent share.'))


if __name__ == '__main__':
    main()
