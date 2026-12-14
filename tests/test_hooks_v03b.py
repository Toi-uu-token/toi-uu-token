#!/usr/bin/env python3
"""Tests for window_budget, restate_nudge, plan_check, statusline rate limits. Run: python3 tests/test_hooks_v03b.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'hooks')
PY = sys.executable


def run(script, ev, env=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith('TOI_UU_TOKEN_'):
            e.pop(k)
    e.update(env or {})
    r = subprocess.run([PY, script], input=json.dumps(ev), capture_output=True, text=True, env=e, timeout=30)
    return r.returncode, r.stdout, r.stderr


def write(p, text, mode='w'):
    with open(p, mode) as f:
        f.write(text)


def transcript(path, entries):
    """entries: list of (minutes_ago, message_id, input, output)."""
    with open(path, 'w') as f:
        for mins, mid, i, o in entries:
            ts = (datetime.now(timezone.utc) - timedelta(minutes=mins)).isoformat().replace('+00:00', 'Z')
            f.write(json.dumps({'type': 'assistant', 'timestamp': ts, 'message': {
                'id': mid, 'role': 'assistant', 'content': [],
                'usage': {'input_tokens': i, 'output_tokens': o, 'cache_creation_input_tokens': 0,
                          'cache_read_input_tokens': 0}}}) + '\n')


def seen(o):
    """Câu người dùng thấy = phần Claude được dặn nói (14/12: không còn systemMessage)."""
    return json.loads(o)['hookSpecificOutput']['additionalContext'].split('[tell the user]', 1)[1]


class WindowBudget(unittest.TestCase):
    S = os.path.join(H, 'window_budget.py')

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.p = os.path.join(self.d, 'projects', 'p1')
        os.makedirs(self.p)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_numbers(self):
        # old window (6h ago): 1 call, 1000 weighted ; current: 2 distinct calls (+1 duplicate id) = 100+500+... 
        transcript(os.path.join(self.p, 'old.jsonl'), [(360, 'a', 1000, 0)])
        transcript(os.path.join(self.p, 'new.jsonl'), [(1, 'b', 100, 100), (1, 'b', 100, 100), (0, 'c', 200, 0)])
        rc, out, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d})
        self.assertEqual(rc, 0)
        msg = json.loads(out)['hookSpecificOutput']['additionalContext']
        self.assertIn('2 API calls', msg)         # duplicate id dropped
        self.assertIn('0.00M weighted', msg)       # 100+500+200 = 800
        self.assertIn('median per window 0.00M', msg)
        self.assertIn('per account', msg)
        say = seen(out)           # user-facing: Vietnamese by default
        self.assertIn('Khung 5 giờ', say)
        self.assertNotIn('lượt,', say)                    # R1: bỏ "đã dùng X lượt, Y triệu token"
        self.assertNotIn('triệu', say)
        self.assertIn('khung bình thường của bạn', say)   # so với khung thường ngày (có lịch sử)
        self.assertIn('tài khoản', say)
        _, again, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d})
        self.assertNotIn('Mở phiên mới', seen(again))   # Y1: 1 lần/ngày
        _, out_en, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d, 'TOI_UU_TOKEN_LANG': 'en'})
        self.assertIn('2 API calls', seen(out_en))

    def test_cache_second_run_same(self):
        transcript(os.path.join(self.p, 'new.jsonl'), [(1, 'b', 100, 100), (0, 'c', 200, 0)])
        _, out1, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d})
        self.assertTrue(os.path.exists(os.path.join(self.d, 'toi-uu-token', 'window-cache.json')))
        _, out2, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d})
        strip = lambda o: json.loads(o)['hookSpecificOutput']['additionalContext'].split('[tell the user]')[0].split(' left · ')[1]
        self.assertEqual(strip(out1), strip(out2))

    def test_empty_dir(self):
        rc, out, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d})
        self.assertEqual((rc, out), (0, ''))

    def test_switches_off(self):
        transcript(os.path.join(self.p, 'n.jsonl'), [(1, 'b', 100, 100)])
        for k in ('TOI_UU_TOKEN_OFF', 'TOI_UU_TOKEN_NO_WINDOW'):
            rc, out, _ = run(self.S, {}, {'CLAUDE_CONFIG_DIR': self.d, k: '1'})
            self.assertEqual((rc, out), (0, ''))


class RestateNudge(unittest.TestCase):
    S = os.path.join(H, 'restate_nudge.py')
    BIGMSG = 'Please rework the export so that every report lists totals per month and per team, ' * 3

    def test_fires_on_lengthy(self):
        rc, out, _ = run(self.S, {'prompt': self.BIGMSG})
        self.assertEqual(rc, 0)
        self.assertIn('🧭 Tôi hiểu', json.loads(out)['hookSpecificOutput']['additionalContext'])

    def test_quiet_on_short_slash_paste(self):
        for p in ('ok', 'A', 'continue', '/compact ' + self.BIGMSG,
                  '<pasted_content>' + 'x' * 500 + '</pasted_content> ok'):
            self.assertEqual(run(self.S, {'prompt': p})[1], '', p[:20])

    def test_switch_off(self):
        for k in ('TOI_UU_TOKEN_OFF', 'TOI_UU_TOKEN_NO_RESTATE'):
            self.assertEqual(run(self.S, {'prompt': self.BIGMSG}, {k: '1'})[1], '')


FULL = ('# Plan\n⚡ Physics: essential work ≈ 10 min (measured) · plan 25 min · biggest obstacle: slow build → remove\n'
        '✂️ Simplify: 6→3 steps — cut the manual copy and the extra review\n'
        '⚖️ 80/20: build takes 70% of time → 20% of the work (cache) gives 80% of the result → pick cache\n')


class PlanCheck(unittest.TestCase):
    S = os.path.join(H, 'plan_check.py')

    def ev(self, plan):
        return {'tool_name': 'ExitPlanMode', 'tool_input': {'plan': plan}}

    def test_full_plan_silent(self):
        self.assertEqual(run(self.S, self.ev(FULL))[1:], ('', ''))

    def test_na_reason_ok(self):
        plan = ('⚡ Physics: not applicable — pure refactor, nothing to measure here\n'
                '✂️ Simplify: not applicable — plan is already one step\n'
                '⚖️ 80/20: not applicable — single small change, no bottleneck\n')
        self.assertEqual(run(self.S, self.ev(plan))[1], '')

    def test_missing_warns(self):
        plan = '\n'.join(FULL.splitlines()[:2])
        rc, out, _ = run(self.S, self.ev(plan))
        self.assertEqual(rc, 0)
        j = json.loads(out)
        self.assertIn('80/20', j['hookSpecificOutput']['additionalContext'])
        self.assertNotIn('systemMessage', j)
        self.assertIn('Vật lý', j['hookSpecificOutput']['additionalContext'])   # Y7: dòng viết bằng tiếng người dùng

    def test_strict_blocks(self):
        rc, _, err = run(self.S, self.ev('# nothing here'), {'TOI_UU_TOKEN_PLAN_STRICT': '1'})
        self.assertEqual(rc, 2)
        self.assertIn('toi-uu-token', err)

    def test_other_tool_and_switch_off(self):
        self.assertEqual(run(self.S, {'tool_name': 'Bash', 'tool_input': {}})[1], '')
        for k in ('TOI_UU_TOKEN_OFF', 'TOI_UU_TOKEN_NO_PLANCHECK'):
            self.assertEqual(run(self.S, self.ev('# nothing'), {k: '1', 'TOI_UU_TOKEN_PLAN_STRICT': '1'})[:2], (0, ''))


class StatuslineRate(unittest.TestCase):
    S = os.path.join(ROOT, 'statusline', 'statusline.py')

    def test_with_rate_limits(self):
        rc, out, _ = run(self.S, {'rate_limits': {'five_hour': {'used_percentage': 42.3},
                                                  'seven_day': {'used_percentage': 91}}})
        self.assertEqual(rc, 0)
        self.assertIn('5 giờ 42%', out)
        self.assertIn('tuần 91% ⚠', out)
        self.assertNotIn('5 giờ 42% ⚠', out)
        en = run(self.S, {'rate_limits': {'five_hour': {'used_percentage': 42.3}}}, {'TOI_UU_TOKEN_LANG': 'en'})[1]
        self.assertIn('5h 42%', en)

    def test_without_rate_limits(self):
        rc, out, _ = run(self.S, {'effort': 'high'})
        self.assertEqual(out.strip(), 'nghĩ kỹ')   # 14/12: chữ người dùng thấy = tiếng Việt
        self.assertNotIn('5 giờ', out)

    def test_partial_and_garbage(self):
        self.assertIn('tuần 10%', run(self.S, {'rate_limits': {'seven_day': {'used_percentage': 10}}})[1])
        rc, out, _ = run(self.S, {'rate_limits': 'x'})
        self.assertEqual((rc, out.strip()), (0, 'Tối ưu token'))


if __name__ == '__main__':
    unittest.main(verbosity=1)
