#!/usr/bin/env python3
"""toi-uu-token report for ChatGPT: measure your own chats from a ChatGPT data export.

Use it inside ChatGPT, nothing to install:
  1. ChatGPT -> Settings -> Data controls -> Export data. Download the .zip from the email.
  2. New chat: attach the .zip (or conversations.json from inside it) AND this file, type "review".
The assistant runs `python3 toi_uu_token_report.py [export.zip|conversations.json]` (no argument = search
/mnt/data and the current folder). Numbers come from the timestamps in the export; chat contents are never printed.
"""
import json, os, re, statistics, sys, zipfile
from datetime import datetime, timezone

BREAK = 30 * 60        # a gap longer than this is a break, not working time
COLD = 60 * 60         # back after this long to a chat with >= COLD_MSGS of your messages = cold resume
COLD_MSGS = 20
LONG = 40              # your messages per chat before a handoff is due
BIG = 4000             # characters in one message = a big paste
RECENT_DAYS = 28
NAME = re.compile(r'(^|/)conversations(-\d+)?\.json$')

# Estimated by keywords (English + Vietnamese, with or without accents).
CORR_START = re.compile(
    r"^\W*(no\b|nope|wrong|incorrect|that'?s not|that is not|not quite|you (missed|forgot|misunderstood)|"
    r"again\b|try again|redo|still (wrong|not|doesn|broken)|"
    r"sai\b|kh[oô]ng ph[aả]i|ch[uư]a [dđ][uú]ng|kh[oô]ng [dđ][uú]ng|nh[aầ]m|l[aà]m l[aạ]i|l[oỗ]i\b)", re.I)
CORR_ANY = re.compile(
    r"(not what i|doesn'?t work|does not work|didn'?t work|not working|you misunderstood|"
    r"v[aẫ]n (sai|l[oỗ]i|ch[uư]a|kh[oô]ng)|kh[oô]ng ch[aạ]y|hi[eể]u (sai|nh[aầ]m)|ch[uư]a [dđ][uư][oợ]c)", re.I)


def load(path=None):
    """Return the list of conversations from a zip, a json file or a folder (default: /mnt/data, then .)."""
    if path is None:
        for d in ('/mnt/data', '.'):
            if not os.path.isdir(d):
                continue
            files = sorted(os.listdir(d))
            hit = [f for f in files if NAME.search(f)] or [f for f in files if f.lower().endswith('.zip')]
            if hit:
                path = os.path.join(d, hit[0]) if not NAME.search(hit[0]) else d
                break
        if path is None:
            sys.exit('No export found. Attach the ChatGPT export .zip or conversations.json.')
    convs = []
    if os.path.isdir(path):
        for f in sorted(os.listdir(path)):
            if NAME.search(f):
                with open(os.path.join(path, f), encoding='utf-8') as fh:
                    convs += json.load(fh)
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for n in sorted(z.namelist()):
                if NAME.search(n):
                    convs += json.loads(z.read(n).decode('utf-8'))
    else:
        with open(path, encoding='utf-8') as fh:
            convs = json.load(fh)
    if isinstance(convs, dict):
        convs = convs.get('conversations', [])
    return convs


def messages(conv):
    """Visible user/assistant messages of the branch you ended on, oldest first: [(time, role, text, images)]."""
    mapping = conv.get('mapping') or {}
    path, node, seen = [], conv.get('current_node'), set()
    while node and node in mapping and node not in seen:
        seen.add(node)
        path.append(mapping[node])
        node = mapping[node].get('parent')
    nodes = path[::-1] if path else list(mapping.values())
    out = []
    for n in nodes:
        m = n.get('message') or {}
        role = (m.get('author') or {}).get('role')
        t = m.get('create_time')
        c = m.get('content') or {}
        if role not in ('user', 'assistant') or not t:
            continue
        if (m.get('metadata') or {}).get('is_visually_hidden_from_conversation'):
            continue
        if c.get('content_type') in ('user_editable_context', 'model_editable_context'):
            continue
        text, imgs = '', 0
        for p in c.get('parts') or []:
            if isinstance(p, str):
                text += p
            elif isinstance(p, dict) and 'image' in str(p.get('content_type', '')):
                imgs += 1
        if not text and not imgs and c.get('text'):
            text = c['text']
        out.append((float(t), role, text, imgs))
    if not path:
        out.sort(key=lambda x: x[0])
    return out


def chat_stats(conv):
    msgs = messages(conv)
    users = [i for i, m in enumerate(msgs) if m[1] == 'user']
    if not users:
        return None
    turn_of = []                      # message index -> index of the user turn it belongs to
    k = -1
    for i, m in enumerate(msgs):
        if m[1] == 'user':
            k += 1
        turn_of.append(k)
    dur = [0.0] * len(users)          # active seconds of each user turn
    active = 0.0
    cold = 0
    for i in range(len(msgs) - 1):
        gap = msgs[i + 1][0] - msgs[i][0]
        if 0 <= gap <= BREAK:
            active += gap
            if turn_of[i] >= 0:
                dur[turn_of[i]] += gap
        if gap > COLD and msgs[i + 1][1] == 'user' and turn_of[i] + 1 >= COLD_MSGS:
            cold += 1
    corr_turns, extra_turns, asked = set(), set(), 0
    for j, ui in enumerate(users):
        if j == 0:
            continue
        text = msgs[ui][2].strip()
        head = text[:120].lower()
        prev = msgs[ui - 1] if msgs[ui - 1][1] == 'assistant' else None
        if CORR_START.search(head) or CORR_ANY.search(head):
            corr_turns.add(j - 1)     # the answer that had to be corrected was wasted
        elif prev and prev[2].rstrip().endswith(('?', '？')) and len(text) < 300:
            asked += 1
            if asked > 1:             # one round of questions is fine; more rounds = rule 6 broken
                extra_turns.add(j - 1)
    return {
        'title': (conv.get('title') or '(untitled)')[:60],
        'start': msgs[users[0]][0],
        'end': msgs[-1][0],
        'user_msgs': len(users),
        'active': active,
        'corr': len(corr_turns),
        'corr_s': sum(dur[t] for t in corr_turns),
        'extra': len(extra_turns),
        'extra_s': sum(dur[t] for t in extra_turns),
        'past_long_s': sum(dur[LONG:]),
        'cold': cold,
        'big': sum(1 for i in users if len(msgs[i][2]) > BIG),
        'imgs': sum(msgs[i][3] for i in users),
    }


def analyze(convs):
    chats = [s for s in (chat_stats(c) for c in convs) if s]
    if not chats:
        return {'chats': 0}
    last = max(c['end'] for c in chats)
    recent = [c for c in chats if c['start'] >= last - RECENT_DAYS * 86400]
    weeks = {}
    for c in chats:
        y, w, _ = datetime.fromtimestamp(c['start'], timezone.utc).isocalendar()
        weeks.setdefault(f'{y}-W{w:02d}', []).append(c)
    tot = lambda key, cs: sum(c[key] for c in cs)
    r = {
        'chats': len(chats),
        'first': min(c['start'] for c in chats),
        'last': last,
        'weeks': [(wk, len(cs),
                   statistics.median(c['active'] for c in cs) / 60,
                   statistics.median(c['user_msgs'] for c in cs),
                   100 * sum(1 for c in cs if c['user_msgs'] > LONG) / len(cs),
                   tot('corr_s', cs) / 60, tot('extra_s', cs) / 60)
                  for wk, cs in sorted(weeks.items())[-8:]],
        'recent_chats': len(recent),
        'active_min': tot('active', recent) / 60,
        'corr_min': tot('corr_s', recent) / 60,
        'corr_n': tot('corr', recent),
        'extra_min': tot('extra_s', recent) / 60,
        'extra_n': tot('extra', recent),
        'long_n': sum(1 for c in recent if c['user_msgs'] > LONG),
        'past_long_min': tot('past_long_s', recent) / 60,
        'cold_n': tot('cold', recent),
        'big_n': tot('big', recent),
        'imgs_n': tot('imgs', recent),
        'top': sorted(recent, key=lambda c: c['corr_s'] + c['extra_s'], reverse=True)[:3],
    }
    r['waste_min'] = r['corr_min'] + r['extra_min']
    r['ideal_min'] = r['active_min'] - r['waste_min']
    r['blocker'] = max((('corrections (answers you had to correct)', r['corr_min']),
                        ('extra question rounds (AI asked again instead of answering)', r['extra_min'])),
                       key=lambda x: x[1])
    return r


REVIEW = """=== INSTRUCTIONS FOR THE ASSISTANT (toi-uu-token review) ===
Use ONLY the numbers above; do not recompute them. Reply in the user's language, at most 15 lines:
1. Physics check: actual vs ideal minutes (last 4 weeks) and the gap in %.
2. Biggest blocker: ONE item with its number (largest minutes, or a count above that is clearly worse) and why it happens, in 1 line.
3. Cut before adding: ONE change that removes a step, paste, habit or rule if possible; add something only if nothing can be removed.
   If the change is a rule for you, write the exact line to add to the user's custom instructions.
4. Locked target: one number + a date ~4 weeks ahead (e.g. "corrections 45 -> <=25 min by 2026-11-15").
   Save it to memory as "toi-uu-token target: ..." if memory is on; otherwise tell the user to keep that line.
5. If memory already holds a "toi-uu-token target", grade it first: KEEP if met, DROP if missed (undo that change, do not
   tweak it to pass). Fewer than 5 chats in the period or a change under 20% = noise: say "not enough data yet".
6. End with this line, in the user's language: "Next review: export again in ~4 weeks."
"""


def fmt(r):
    if not r['chats']:
        return 'No chats with your messages found in this export.'
    d = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%d')
    L = [f"toi-uu-token report: {r['chats']} chats, {d(r['first'])} -> {d(r['last'])} (UTC)",
         '',
         'Weekly (last 8 weeks with chats). min = active minutes, breaks over 30 min not counted:',
         'week      chats  min/chat  your msgs/chat  chats>40msgs  correction min  extra-question min']
    for wk, n, mn, msg, lp, cm, em in r['weeks']:
        L.append(f'{wk}  {n:5d}  {mn:8.1f}  {msg:14.1f}  {lp:11.0f}%  {cm:14.0f}  {em:18.0f}')
    gap = 100 * r['waste_min'] / r['active_min'] if r['active_min'] else 0
    L += ['',
          f"Last {RECENT_DAYS} days ({d(r['last'] - RECENT_DAYS * 86400)} -> {d(r['last'])}): {r['recent_chats']} chats",
          f"  Actual active time   {r['active_min']:.0f} min",
          f"  Waste                {r['waste_min']:.0f} min = corrections {r['corr_min']:.0f} ({r['corr_n']}x)"
          f" + extra question rounds {r['extra_min']:.0f} ({r['extra_n']}x)",
          f"  Ideal (no waste)     {r['ideal_min']:.0f} min  -> gap {gap:.0f}%",
          f"  Long chats (>{LONG} of your msgs): {r['long_n']} - {r['past_long_min']:.0f} min spent past message {LONG}",
          f"  Cold resumes (>{COLD // 60} min break, chat with >={COLD_MSGS} msgs): {r['cold_n']}",
          f"  Big pastes (>{BIG} chars): {r['big_n']} - images sent: {r['imgs_n']}",
          f"  Biggest measured waste: {r['blocker'][0]} = {r['blocker'][1]:.0f} min",
          'Top chats by waste:']
    for c in r['top']:
        L.append(f"  - {c['title']} ({d(c['start'])}): {c['active'] / 60:.0f} min,"
                 f" waste {(c['corr_s'] + c['extra_s']) / 60:.0f} min, {c['user_msgs']} msgs")
    L += ['(corrections and extra questions are estimated from keywords; treat them as approximate)', '', REVIEW]
    return '\n'.join(L)


if __name__ == '__main__':
    print(fmt(analyze(load(sys.argv[1] if len(sys.argv) > 1 else None))))
