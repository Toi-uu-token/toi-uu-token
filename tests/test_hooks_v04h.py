#!/usr/bin/env python3
"""v0.4h: effort_nudge + delegate_nudge. Run: python3 tests/test_hooks_v04h.py"""
import json, os, subprocess, sys, tempfile, time, unittest

H = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks')


def run(script, ev, env=None):
    e = {k: v for k, v in os.environ.items() if not k.startswith('TOI_UU_TOKEN_')}
    e.update(env or {})
    r = subprocess.run([sys.executable, os.path.join(H, script)], input=json.dumps(ev), capture_output=True,
                       text=True, env=e, timeout=20)
    return r.returncode, r.stdout


class EffortNudge(unittest.TestCase):
    def tp(self, effort):
        f = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False)
        f.write(json.dumps({'type': 'assistant', 'effort': effort, 'message': {'id': 'm1'}}) + '\n')
        f.close()
        return f.name

    def sid(self):
        return 't%d' % time.time_ns()

    def test_light_at_xhigh_then_quiet(self):
        sid, tp = self.sid(), self.tp('xhigh')
        rc, out = run('effort_nudge.py', {'prompt': 'ok', 'transcript_path': tp, 'session_id': sid})
        self.assertEqual(rc, 0)
        self.assertIn('/effort medium', out)
        self.assertIn('đỡ tốn lượt', out)
        self.assertEqual(run('effort_nudge.py', {'prompt': 'tiếp', 'transcript_path': tp, 'session_id': sid})[1], '')

    def test_silent_cases(self):
        tp = self.tp('xhigh')
        for prompt in ('vì sao hết lượt?', 'phân tích giúp tôi', '/clear', 'x' * 60):
            self.assertEqual(run('effort_nudge.py', {'prompt': prompt, 'transcript_path': tp,
                                                     'session_id': self.sid()})[1], '', prompt)
        self.assertEqual(run('effort_nudge.py', {'prompt': 'ok', 'transcript_path': self.tp('medium'),
                                                 'session_id': self.sid()})[1], '')
        self.assertEqual(run('effort_nudge.py', {'prompt': 'ok', 'transcript_path': tp, 'session_id': self.sid()},
                             {'TOI_UU_TOKEN_NO_EFFORT': '1'})[1], '')


class DelegateNudge(unittest.TestCase):
    def test_fifth_edit_only(self):
        sid = 'd%d' % time.time_ns()
        outs = [run('delegate_nudge.py', {'tool_name': 'Edit', 'session_id': sid})[1] for _ in range(6)]
        self.assertEqual([bool(o) for o in outs], [False] * 4 + [True, False])
        self.assertIn('toi-uu-token:tho', outs[4])

    def test_skip_subagent_and_switch(self):
        sid = 's%d' % time.time_ns()
        for _ in range(6):
            self.assertEqual(run('delegate_nudge.py', {'tool_name': 'Edit', 'session_id': sid, 'agent_id': 'a'})[1], '')
            self.assertEqual(run('delegate_nudge.py', {'tool_name': 'Write', 'session_id': sid + 'x'},
                                 {'TOI_UU_TOKEN_NO_DELEGATE': '1'})[1], '')


if __name__ == '__main__':
    unittest.main()
