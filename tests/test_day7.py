import json, os, sys, tempfile, time, unittest
sys.path.insert(0, os.path.dirname(__file__))
from test_hooks import run, H

S = os.path.join(H, 'day7_note.py')


def seen(o):
    """Câu người dùng thấy = phần Claude được dặn nói (14/12: không còn systemMessage)."""
    return json.loads(o)['hookSpecificOutput']['additionalContext'].split('[tell the user]', 1)[1]


class Day7(unittest.TestCase):
    def setUp(self):
        self.h = tempfile.mkdtemp()
        self.env = {'TOI_UU_TOKEN_HOME': self.h, 'TOI_UU_TOKEN_LANG': 'vi'}
        self.ev = {'hook_event_name': 'SessionStart', 'source': 'startup'}

    def out(self, ev=None, **extra):
        r = run(S, ev or self.ev, dict(self.env, **extra))
        return r[1]

    def age(self, days):
        p = os.path.join(self.h, 'installed-at')
        t = time.time() - days * 86400
        os.utime(p, (t, t))

    def test_first_run_stamps_silently(self):
        self.assertEqual(self.out().strip(), '')
        self.assertTrue(os.path.exists(os.path.join(self.h, 'installed-at')))

    def test_before_7_days_silent(self):
        self.out(); self.age(6)
        self.assertEqual(self.out().strip(), '')

    def test_day7_shows_once(self):
        self.out(); self.age(7.1)
        o = self.out()
        msg = seen(o)
        self.assertIn('Mức 2', msg); self.assertIn('vietqr.jpg', msg)
        self.assertEqual(self.out().strip(), '')

    def test_no_donate_drops_qr(self):
        self.out(); self.age(8)
        msg = seen(self.out(TOI_UU_TOKEN_NO_DONATE='1'))
        self.assertNotIn('vietqr', msg); self.assertIn('Mức 2', msg)

    def test_off_and_resume(self):
        self.out(); self.age(8)
        self.assertEqual(self.out(TOI_UU_TOKEN_NO_DAY7='1').strip(), '')
        self.assertEqual(self.out({'source': 'resume'}).strip(), '')


if __name__ == '__main__':
    unittest.main()
