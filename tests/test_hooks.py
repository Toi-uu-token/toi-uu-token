#!/usr/bin/env python3
"""Tests for toi-uu-token hooks + token_report (stdlib only). Run: python3 tests/test_hooks.py"""
import json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'hooks')
PY = sys.executable


def run(script, ev, env=None):
    e = dict(os.environ)
    e.pop('TOI_UU_TOKEN_OFF', None)
    e.pop('TOI_UU_TOKEN_LANG', None)
    e.update(env or {})
    r = subprocess.run([PY, script], input=json.dumps(ev), capture_output=True, text=True, env=e, timeout=30)
    return r.returncode, r.stdout, r.stderr


def write(p, text, mode='w'):
    with open(p, mode) as f:
        f.write(text)


def transcript(path, ctx, minutes_ago):
    ts = (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat().replace('+00:00', 'Z')
    line = {'type': 'assistant', 'timestamp': ts,
            'message': {'id': 'm1', 'model': 'claude-test', 'role': 'assistant', 'content': [],
                        'usage': {'input_tokens': 10, 'cache_read_input_tokens': ctx - 10,
                                  'cache_creation_input_tokens': 0, 'output_tokens': 5}}}
    with open(path, 'w') as f:
        f.write(json.dumps({'type': 'user', 'message': {'role': 'user', 'content': 'hi'}}) + '\n')
        f.write(json.dumps(line) + '\n')


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.sid = 'test-%d-%d' % (os.getpid(), time.time_ns())
        self.big = os.path.join(self.d, 'big.csv')
        self.mid = os.path.join(self.d, 'mid.txt')
        self.small = os.path.join(self.d, 'small.txt')
        write(self.big, 'x' * 20_000)
        write(self.mid, 'y' * 6_000)
        write(self.small, 'z' * 100)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)


class BigReadGuard(Base):
    S = os.path.join(H, 'big_read_guard.py')

    def ev(self, tool, ti):
        return {'tool_name': tool, 'tool_input': ti, 'session_id': self.sid, 'cwd': self.d}

    def test_blocks_whole_read_of_big_file(self):
        rc, _, err = run(self.S, self.ev('Read', {'file_path': self.big}))
        self.assertEqual(rc, 2)
        self.assertIn('Tối ưu token', err)          # R2: lời chặn tiếng Việt mặc định
        self.assertIn('Đã chặn đọc cả file', err)
        self.assertNotIn('bytes', err)
        rc, _, err = run(self.S, self.ev('Read', {'file_path': self.big}), {'TOI_UU_TOKEN_LANG': 'en'})
        self.assertIn('[toi-uu-token]', err)

    def test_allows_read_with_limit(self):
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.big, 'limit': 50}))[0], 0)

    def test_allows_small_file(self):
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.small}))[0], 0)

    def test_blocks_cat_big_file(self):
        self.assertEqual(run(self.S, self.ev('Bash', {'command': f'cat {self.big}'}))[0], 2)

    def test_allows_cat_piped_to_filter(self):
        self.assertEqual(run(self.S, self.ev('Bash', {'command': f'cat {self.big} | grep foo'}))[0], 0)

    def test_escape_hatch_full_read(self):
        self.assertEqual(run(self.S, self.ev('Bash', {'command': f'cat {self.big}  # FULL-READ'}))[0], 0)

    def test_blocks_reread_unchanged(self):
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.mid}))[0], 0)
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.mid}))[0], 2)

    def test_allows_reread_after_change(self):
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.mid}))[0], 0)
        write(self.mid, 'more', 'a')
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.mid}))[0], 0)

    def test_off_switch(self):
        self.assertEqual(run(self.S, self.ev('Read', {'file_path': self.big}), {'TOI_UU_TOKEN_OFF': '1'})[0], 0)

    def test_garbage_input_fails_open(self):
        r = subprocess.run([PY, self.S], input='not json', capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)


class SessionBudget(Base):
    S = os.path.join(H, 'session_budget.py')

    def ev(self, tp=''):
        return {'hook_event_name': 'PostToolUse', 'tool_name': 'Bash', 'session_id': self.sid, 'transcript_path': tp}

    def test_quiet_below_threshold(self):
        rc, out, _ = run(self.S, self.ev())
        self.assertEqual((rc, out.strip()), (0, ''))

    def test_nudges_at_call_threshold_once(self):
        outs = [run(self.S, self.ev(), {'TOI_UU_TOKEN_CALLS': '3'})[1] for _ in range(4)]
        self.assertEqual([bool(o.strip()) for o in outs], [False, False, True, False])
        self.assertIn('HANDOFF', json.loads(outs[2])['hookSpecificOutput']['additionalContext'])
        self.assertIn('Claude đã làm 3 bước trong phiên này', json.loads(outs[2])['systemMessage'])   # R1
        self.assertNotIn('lượt', json.loads(outs[2])['systemMessage'])
        self.assertIn('/clear rồi gõ: tiếp', json.loads(outs[2])['systemMessage'])

    def test_user_sees_nudge_once_per_session(self):
        # Y1: lần nhắc thứ 2 (bước 6) chỉ còn additionalContext cho Claude, không hiện lại cho người dùng
        outs = [run(self.S, self.ev(), {'TOI_UU_TOKEN_CALLS': '3'})[1] for _ in range(6)]
        self.assertIn('systemMessage', json.loads(outs[2]))
        j = json.loads(outs[5])
        self.assertNotIn('systemMessage', j)
        self.assertIn('HANDOFF', j['hookSpecificOutput']['additionalContext'])
        self.assertIn('already saw', j['hookSpecificOutput']['additionalContext'])

    def test_nudges_on_big_context_once(self):
        tp = os.path.join(self.d, 't.jsonl')
        transcript(tp, 160_000, 1)
        o1 = run(self.S, self.ev(tp))[1]
        o2 = run(self.S, self.ev(tp))[1]
        self.assertIn('160k', json.loads(o1)['hookSpecificOutput']['additionalContext'])
        self.assertIn('chat đã quá dài', json.loads(o1)['systemMessage'])   # R3: không nói "ngữ cảnh 160k"
        self.assertNotIn('160k', json.loads(o1)['systemMessage'])
        self.assertEqual(o2.strip(), '')

    def test_off_switch(self):
        rc, out, _ = run(self.S, self.ev(), {'TOI_UU_TOKEN_OFF': '1', 'TOI_UU_TOKEN_CALLS': '1'})
        self.assertEqual((rc, out.strip()), (0, ''))


class ColdSession(Base):
    S = os.path.join(H, 'cold_session.py')

    def go(self, ctx, minutes, env=None):
        tp = os.path.join(self.d, 't.jsonl')
        transcript(tp, ctx, minutes)
        return run(self.S, {'hook_event_name': 'UserPromptSubmit', 'session_id': self.sid,
                            'transcript_path': tp, 'prompt': 'hi'}, env)

    def test_warns_when_cold_and_big(self):
        rc, out, _ = self.go(120_000, 90)
        self.assertEqual(rc, 0)
        say = json.loads(out)['systemMessage']
        self.assertIn('nghỉ 90 phút', say)
        self.assertIn('/clear', say)
        self.assertIn('chat đang dài', say)                      # R3: không làm người dùng lo "giá đầy đủ"
        for bad in ('giá đầy đủ', '120k', 'tính lại'):
            self.assertNotIn(bad, say)
        self.assertIn('idle', json.loads(self.go(120_000, 90, {'TOI_UU_TOKEN_LANG': 'en'})[1])['systemMessage'])

    def test_quiet_when_recent(self):
        self.assertEqual(self.go(120_000, 5)[1].strip(), '')

    def test_quiet_when_small(self):
        self.assertEqual(self.go(20_000, 120)[1].strip(), '')

    def test_off_switch(self):
        self.assertEqual(self.go(120_000, 90, {'TOI_UU_TOKEN_OFF': '1'})[1].strip(), '')


class StatusLine(Base):
    def test_prints_ctx_and_calls(self):
        tp = os.path.join(self.d, 't.jsonl')
        transcript(tp, 85_000, 1)
        rc, out, _ = run(os.path.join(ROOT, 'statusline', 'statusline.py'),
                         {'session_id': self.sid, 'transcript_path': tp})
        self.assertEqual(rc, 0)
        self.assertIn('chat ~85 nghìn chữ', out)   # R1: chữ người thường hiểu
        self.assertIn('bước 0/40', out)
        self.assertNotIn('lượt', out)
        self.assertNotIn('ngữ cảnh', out)
        en = run(os.path.join(ROOT, 'statusline', 'statusline.py'),
                 {'session_id': self.sid, 'transcript_path': tp}, {'TOI_UU_TOKEN_LANG': 'en'})[1]
        self.assertIn('ctx 85k', en)
        self.assertIn('calls 0/40', en)


class TokenReport(Base):
    S = os.path.join(ROOT, 'tools', 'token_report.py')

    def test_empty_claude_dir(self):
        r = subprocess.run([PY, self.S, '--claude-dir', self.d, '--no-merge'], capture_output=True, text=True,
                           timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Chưa có lịch sử để đo', r.stdout)   # R2: 0 chữ Anh khi người dùng gọi lệnh
        r = subprocess.run([PY, self.S, '--claude-dir', self.d, '--no-merge'], capture_output=True, text=True,
                           timeout=30, env=dict(os.environ, TOI_UU_TOKEN_LANG='en'))
        self.assertIn('No API calls', r.stdout)

    def test_one_transcript(self):
        proj = os.path.join(self.d, 'projects', 'p1')
        os.makedirs(proj)
        transcript(os.path.join(proj, 's1.jsonl'), 30_000, 10)
        r = subprocess.run([PY, self.S, '--claude-dir', self.d], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('1 lượt gọi', r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.d, 'token-ledger.csv')))

    def test_plain_mode_newbie_words(self):
        proj = os.path.join(self.d, 'projects', 'p1')
        os.makedirs(proj)
        with open(os.path.join(proj, 's1.jsonl'), 'w') as f:
            for i in range(60):
                ts = (datetime.now(timezone.utc) - timedelta(minutes=120 - i)).isoformat().replace('+00:00', 'Z')
                f.write(json.dumps({'type': 'assistant', 'timestamp': ts, 'message': {
                    'id': 'm%d' % i, 'model': 'claude-test', 'role': 'assistant', 'content': [],
                    'usage': {'input_tokens': 10, 'cache_read_input_tokens': 1000 * (i + 1),
                              'cache_creation_input_tokens': 500, 'output_tokens': 50}}}) + '\n')
        r = subprocess.run([PY, self.S, '--claude-dir', self.d, '--no-merge', '--de-hieu'], capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('1 cuộc chat', r.stdout)
        self.assertIn('gấp', r.stdout)            # ② có đủ ≥20 bước sau bước 40
        self.assertIn('100%', r.stdout)            # ③ chỉ 1 chat → ăn cả tuần
        for jargon in ('W/', 'ssg', 'đệm', 'cache'):
            self.assertNotIn(jargon, r.stdout)


class DonateHint(Base):
    def setUp(self):
        super().setUp()
        import importlib.util
        spec = importlib.util.spec_from_file_location('tr', os.path.join(ROOT, 'tools', 'token_report.py'))
        self.tr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tr)
        from datetime import datetime, timezone
        self.now = datetime.now(timezone.utc)
        os.environ.pop('TOI_UU_TOKEN_NO_DONATE', None)
        os.environ.pop('TOI_UU_TOKEN_HOME', None)

    def test_shows_once_then_waits_30_days(self):
        h = self.tr.donate_hint({'W_tool': 20000}, {'W_tool': 12000}, self.d, self.now)
        self.assertIn('ít hơn 40%', h)
        self.assertIn('TOI_UU_TOKEN_NO_DONATE', h)
        self.assertEqual(self.tr.donate_hint({'W_tool': 20000}, {'W_tool': 12000}, self.d, self.now), '')

    def test_quiet_below_30_percent(self):
        self.assertEqual(self.tr.donate_hint({'W_tool': 20000}, {'W_tool': 15000}, self.d, self.now), '')

    def test_switch_off(self):
        os.environ['TOI_UU_TOKEN_NO_DONATE'] = '1'
        try:
            self.assertEqual(self.tr.donate_hint({'W_tool': 20000}, {'W_tool': 1000}, self.d, self.now), '')
        finally:
            os.environ.pop('TOI_UU_TOKEN_NO_DONATE', None)


class PerHookSwitches(Base):
    def test_each_old_hook_has_own_switch(self):
        rc, out, _ = run(os.path.join(H, 'big_read_guard.py'),
                         {'tool_name': 'Read', 'tool_input': {'file_path': self.big}}, {'TOI_UU_TOKEN_NO_BIGREAD': '1'})
        self.assertEqual((rc, out), (0, ''))
        for script, key in (('session_budget.py', 'TOI_UU_TOKEN_NO_BUDGET'), ('cold_session.py', 'TOI_UU_TOKEN_NO_COLD')):
            rc, out, _ = run(os.path.join(H, script), {'session_id': self.sid}, {key: '1'})
            self.assertEqual((rc, out), (0, ''), script)


class HandoffLoad(Base):
    S = os.path.join(H, 'handoff_load.py')

    def ev(self, source='clear'):
        return {'hook_event_name': 'SessionStart', 'source': source, 'session_id': self.sid, 'cwd': self.d}

    def env(self, **kw):
        e = {'TOI_UU_TOKEN_HOME': os.path.join(self.d, 'home')}
        e.update(kw)
        return e

    def test_loads_once_after_clear(self):
        write(os.path.join(self.d, 'HANDOFF.md'), 'Goal: x\nNext: run step 3\n')
        o1 = run(self.S, self.ev(), self.env())[1]
        ctx = json.loads(o1)['hookSpecificOutput']['additionalContext']
        self.assertIn('Next: run step 3', ctx)
        self.assertIn('tiếp', ctx)
        self.assertEqual(run(self.S, self.ev('startup'), self.env())[1].strip(), '')   # same file -> not again
        write(os.path.join(self.d, 'HANDOFF.md'), 'Next: step 4\n')
        os.utime(os.path.join(self.d, 'HANDOFF.md'), (time.time() + 5, time.time() + 5))
        self.assertIn('step 4', run(self.S, self.ev('startup'), self.env())[1])          # new handoff -> load

    def test_old_missing_resume_switch(self):
        self.assertEqual(run(self.S, self.ev(), self.env())[1].strip(), '')              # no file
        p = os.path.join(self.d, 'HANDOFF.md')
        write(p, 'Next: x\n')
        old = time.time() - 13 * 3600
        os.utime(p, (old, old))
        self.assertEqual(run(self.S, self.ev(), self.env())[1].strip(), '')              # > 12 h
        os.utime(p, None)
        self.assertEqual(run(self.S, self.ev('resume'), self.env())[1].strip(), '')      # resume keeps its context
        self.assertEqual(run(self.S, self.ev(), self.env(TOI_UU_TOKEN_NO_HANDOFFLOAD='1'))[1].strip(), '')


if __name__ == '__main__':
    unittest.main(verbosity=1)
