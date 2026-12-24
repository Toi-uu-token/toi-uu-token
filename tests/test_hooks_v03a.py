#!/usr/bin/env python3
"""Tests for pre_compact_save, loop_guard (stdlib only). Run: python3 tests/test_hooks_v03a.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'hooks')
PY = sys.executable


def run(script, ev, env=None):
    e = dict(os.environ)
    for k in [k for k in e if k.startswith('TOI_UU_TOKEN_') or k in ('CLAUDE_CODE_AUTO_COMPACT_WINDOW', 'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE')]:
        e.pop(k)
    e['CLAUDE_CONFIG_DIR'] = os.path.join(tempfile.gettempdir(), 'toi-uu-token-khong-co')  # nor their settings.json
    e.update(env or {})
    r = subprocess.run([PY, script], input=json.dumps(ev), capture_output=True, text=True, env=e, timeout=30)
    return r.returncode, r.stdout, r.stderr


def write(p, text, mode='w'):
    with open(p, mode) as f:
        f.write(text)


def transcript(path, entries):
    with open(path, 'w') as f:
        for e in entries:
            f.write(json.dumps(e) + '\n')


def human(t):
    return {'type': 'user', 'message': {'role': 'user', 'content': t}}


def turn(i, tool='Bash', n=1, path=None):
    c = [{'type': 'tool_use', 'id': 't%d_%d' % (i, k), 'name': tool,
          'input': {'file_path': path} if path else {'command': 'ls'}} for k in range(n)]
    return {'type': 'assistant', 'message': {'id': 'm%d' % i, 'role': 'assistant', 'content': c}}


def result(i):
    return {'type': 'user', 'message': {'role': 'user', 'content': [
        {'type': 'tool_result', 'tool_use_id': 't%d_0' % i, 'content': 'ok'}]}}


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)


class PreCompactSave(Base):
    S = os.path.join(H, 'pre_compact_save.py')

    def setUp(self):
        super().setUp()
        self.tp = os.path.join(self.d, 't.jsonl')
        transcript(self.tp, [
            human('first request'), human('add the parser please'),
            turn(1, 'Edit', 1, '/proj/parser.py'),
            {'type': 'assistant', 'message': {'id': 'x', 'role': 'assistant',
                                              'content': [{'type': 'text', 'text': 'Parser done, tests next.'}]}}])
        self.env = {'TOI_UU_TOKEN_HOME': self.d}
        self.note = os.path.join(self.d, 'before-compact', 's1.md')

    def pre(self, env=None):
        return run(self.S, {'hook_event_name': 'PreCompact', 'session_id': 's1', 'transcript_path': self.tp,
                            'trigger': 'auto'}, env or self.env)

    def test_saves_note(self):
        rc, _, _ = self.pre()
        self.assertEqual(rc, 0)
        body = open(self.note).read()
        self.assertIn('add the parser please', body)
        self.assertIn('/proj/parser.py', body)
        self.assertIn('Parser done', body)

    def test_session_start_compact_reloads(self):
        self.pre()
        rc, out, _ = run(self.S, {'hook_event_name': 'SessionStart', 'source': 'compact', 'session_id': 's1'}, self.env)
        self.assertEqual(rc, 0)
        self.assertIn('add the parser please', out)
        self.assertIn('[toi-uu-token]', out)

    def test_session_start_startup_silent(self):
        self.pre()
        rc, out, _ = run(self.S, {'hook_event_name': 'SessionStart', 'source': 'startup', 'session_id': 's1'}, self.env)
        self.assertEqual((rc, out), (0, ''))

    def test_switches_off(self):
        for k in ('TOI_UU_TOKEN_OFF', 'TOI_UU_TOKEN_NO_PRECOMPACT'):
            rc, _, _ = self.pre(dict(self.env, **{k: '1'}))
            self.assertEqual(rc, 0)
            self.assertFalse(os.path.exists(self.note), k)

    def test_bad_input_exit0(self):
        rc, _, err = run(self.S, {'hook_event_name': 'PreCompact', 'transcript_path': '/nonexistent'}, self.env)
        self.assertEqual((rc, err), (0, ''))


class LoopGuard(Base):
    S = os.path.join(H, 'loop_guard.py')

    def cmd(self, c, env=None):
        return run(self.S, {'tool_name': 'Bash', 'tool_input': {'command': c}}, env)

    SELF = 'while ' + 'pgrep -f "http.server 8000" >/dev/null; do sleep 2; done'

    def test_blocks_self_matching_pgrep(self):
        rc, _, err = self.cmd(self.SELF)
        self.assertEqual(rc, 2)
        self.assertIn('[Tối ưu token]', err)
        self.assertIn('[h]ttp', err)

    def test_blocks_unbounded_sleep_loop(self):
        rc, _, err = self.cmd('until [ -f /tmp/x ]; do sleep 5; done')
        self.assertEqual(rc, 2)
        self.assertIn('không có giới hạn', err)

    def test_allows_safe_commands(self):
        for c in ('ls -la', 'while pgrep -f "[h]ttp.server 8000" && [ $SECONDS -lt 60 ]; do sleep 2; done',
                  'i=0; until [ -f x ] || [ $i -ge 10 ]; do sleep 1; i=$((i+1)); done',
                  'until [ -f x ]; do sleep 5; done  # KEEP-RUNNING'):
            self.assertEqual(self.cmd(c)[0], 0, c)

    def test_switches_off(self):
        for k in ('TOI_UU_TOKEN_OFF', 'TOI_UU_TOKEN_NO_LOOPGUARD'):
            self.assertEqual(self.cmd(self.SELF, {k: '1'})[0], 0, k)


if __name__ == '__main__':
    unittest.main(verbosity=1)
