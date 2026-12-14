#!/usr/bin/env python3
"""toi-uu-token: at SessionStart, rebuild the account's current 5-hour usage window from all transcripts (0 model tokens).

The limit is per ACCOUNT on a 5-hour window, not per session: opening a new session gives no new budget.
Reads <claude_dir>/projects/**/*.jsonl (subagents included, deduped by message id, files touched in the last 8 days);\nunchanged files are served from <TOI_UU_TOKEN_HOME or claude_dir/toi-uu-token>/window-cache.json.
Weighted tokens = input x1 + output x5 + cache_write x1.25 + cache_read x0.1.
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_WINDOW=1. claude_dir = $CLAUDE_CONFIG_DIR or ~/.claude.
"""
import glob, json, os, sys, time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _transcript import noi, vi  # noqa: E402

WINDOW = timedelta(hours=5)
DAYS = 8
HIST_DAYS = 7
HARD_S = 3.0     # stop reading OLDER files after this many seconds; history is then hidden, never shown wrong
W = (1.0, 5.0, 1.25, 0.1)


def read_file(path, since_s, seen):
    """Return {hour_epoch: [weighted, calls]} for one transcript. Windows start on the hour and last 5 whole
    hours, so hourly buckets give exactly the same window totals as individual events."""
    buckets = {}
    try:
        f = open(path, errors='replace')
    except OSError:
        return buckets
    with f:
        for line in f:
            if '"usage"' not in line:
                continue
            i = line.find('"timestamp":"')
            if i >= 0 and line[i + 13:i + 33] < since_s:
                continue                      # cheap pre-filter before json parsing
            try:
                d = json.loads(line)
                t = datetime.fromisoformat(d['timestamp'].replace('Z', '+00:00'))
            except Exception:
                continue
            if d.get('type') != 'assistant':
                continue
            m = d.get('message') or {}
            u = m.get('usage')
            if not u:
                continue
            key = m.get('id') or d.get('requestId')
            if key:
                if key in seen:
                    continue
                seen.add(key)
            w = (W[0] * u.get('input_tokens', 0) + W[1] * u.get('output_tokens', 0)
                 + W[2] * u.get('cache_creation_input_tokens', 0) + W[3] * u.get('cache_read_input_tokens', 0))
            if w:
                h = str(int(t.replace(minute=0, second=0, microsecond=0).timestamp()))
                b = buckets.setdefault(h, [0.0, 0])
                b[0] += w
                b[1] += 1
    return buckets


def collect(claude_dir, now):
    """Hourly buckets from all recent transcripts. Unchanged files come from a small cache (mtime+size), so only
    the files that changed since the last session start are read again. Returns (sorted events, partial)."""
    since = now - timedelta(days=DAYS)
    since_s = since.strftime('%Y-%m-%dT%H:%M:%S')
    home = os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(claude_dir, 'toi-uu-token')
    cache_p = os.path.join(home, 'window-cache.json')
    try:
        cache = json.load(open(cache_p))
    except Exception:
        cache = {}
    files, seen, partial, new_cache = [], set(), False, {}
    t0 = time.time()
    for path in glob.glob(os.path.join(claude_dir, 'projects', '**', '*.jsonl'), recursive=True):
        try:
            st = os.stat(path)
        except OSError:
            continue
        if st.st_mtime >= since.timestamp():
            files.append((st.st_mtime, st.st_size, path))
    files.sort(reverse=True)
    total = {}
    for mt, size, path in files:
        c = cache.get(path)
        if c and c[0] == mt and c[1] == size:
            buckets = c[2]                    # unchanged since last run (cross-file dedupe skipped for these)
        elif time.time() - mt > 6 * 3600 and time.time() - t0 > HARD_S:
            partial = True                    # history incomplete this time; the cache fills up over later runs
            continue
        else:
            buckets = read_file(path, since_s, seen)
        new_cache[path] = [mt, size, buckets]
        for h, (w, n) in buckets.items():
            if int(h) >= since.timestamp() - 3600:
                tb = total.setdefault(int(h), [0.0, 0])
                tb[0] += w
                tb[1] += n
    try:
        os.makedirs(home, exist_ok=True)
        tmp = cache_p + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(new_cache, f)
        os.replace(tmp, cache_p)
    except OSError:
        pass
    events = [(datetime.fromtimestamp(h, timezone.utc), w, n) for h, (w, n) in sorted(total.items())]
    return events, partial


def windows(events):
    out = []
    for t, w, n in events:
        if not out or t >= out[-1]['start'] + WINDOW:
            out.append({'start': t, 'tok': 0.0, 'n': 0})
        out[-1]['tok'] += w
        out[-1]['n'] += n
    return out


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_WINDOW') == '1':
        return
    try:
        json.load(sys.stdin)
    except Exception:
        pass
    claude_dir = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
    now = datetime.now(timezone.utc)
    events, partial = collect(claude_dir, now)
    ws = windows(events)
    if not ws:
        return
    c = ws[-1]
    end = c['start'] + WINDOW
    if end <= now:
        return
    left = int((end - now).total_seconds())
    old = sorted(x['tok'] for x in ws[:-1])
    hist = ''
    if old and not partial:
        hist = f' · last {HIST_DAYS} days median per window {old[len(old) // 2] / 1e6:.2f}M (max {old[-1] / 1e6:.2f}M)'
    msg = (f"[toi-uu-token] 5h window: {c['start'].astimezone():%H:%M} → {end.astimezone():%H:%M}, "
           f"{left // 3600}h{left % 3600 // 60:02d}m left · used: {c['n']} API calls · "
           f"{c['tok'] / 1e6:.2f}M weighted tokens{hist}. "
           'Opening a new session does NOT give a new budget — the limit is per account.')
    # Người thường không hiểu "lượt API / triệu token" → chỉ so với khung bình thường của chính họ (có lịch sử mới nói).
    so_sanh = ''
    med = old[len(old) // 2] if old and not partial else 0
    if med > 0:
        r = c['tok'] / med
        so_sanh = (f' · đã dùng gấp {r:.1f}'.replace('.', ',') + ' lần một khung bình thường của bạn' if r >= 1.15
                   else ' · đã dùng ngang một khung bình thường của bạn' if r >= 0.95
                   else f' · đã dùng ~{max(1, round(r * 100))}% một khung bình thường của bạn')
    # Y1: câu "mở phiên mới" chỉ nói 1 lần/ngày (cờ ngày trong thư mục bộ đệm)
    home = os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(claude_dir, 'toi-uu-token')
    flag, today = os.path.join(home, 'da-nhac-phien-moi.txt'), datetime.now().strftime('%Y-%m-%d')
    try:
        with open(flag, encoding='utf-8') as f:
            first_today = f.read().strip() != today
    except Exception:
        first_today = True
    if first_today:
        try:
            os.makedirs(home, exist_ok=True)
            with open(flag, 'w', encoding='utf-8') as f:
                f.write(today)
        except Exception:
            pass
    say = vi(f"Khung 5 giờ: {c['start'].astimezone():%H:%M} → {end.astimezone():%H:%M}, còn {left // 3600} giờ "
             f"{left % 3600 // 60:02d} phút{so_sanh}."
             + (' Mở phiên mới KHÔNG được thêm lượt — hạn mức tính chung cả tài khoản.' if first_today else ''), msg)
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': msg + noi(say)}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
