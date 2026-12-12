"""Frozen ChatGPT edition tests (not maintained; run: python3 extras/chatgpt/test_chatgpt.py)."""
import json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = sys.executable


def write(p, text, mode='w'):
    with open(p, mode) as f:
        f.write(text)


def gpt_chat(title, rows, off_branch=None):
    """ChatGPT-export conversation. rows: (minute, role, text, images[, overrides]) on the current branch."""
    t0 = 1_790_000_000
    mapping = {'root': {'id': 'root', 'message': None, 'parent': None, 'children': []}}
    parent = 'root'
    for i, row in enumerate(rows):
        minute, role, text, imgs = row[:4]
        o = row[4] if len(row) > 4 else {}
        nid = 'n%d' % i
        parts = [text] + [{'content_type': 'image_asset_pointer'}] * imgs
        mapping[nid] = {'id': nid, 'parent': parent, 'children': [], 'message': {
            'author': {'role': role}, 'create_time': t0 + minute * 60,
            'content': {'content_type': o.get('ctype', 'multimodal_text' if imgs else 'text'), 'parts': parts},
            'metadata': {'is_visually_hidden_from_conversation': o.get('hidden', False)}}}
        mapping[parent]['children'].append(nid)
        parent = nid
    if off_branch:
        mapping['x'] = {'id': 'x', 'parent': 'n3', 'children': [], 'message': {
            'author': {'role': 'user'}, 'create_time': t0 + off_branch * 60,
            'content': {'content_type': 'text', 'parts': ['edited branch']}, 'metadata': {}}}
    return {'title': title, 'mapping': mapping, 'current_node': parent}


def gpt_export():
    a = gpt_chat('A correction', [
        (-2, 'system', 'sys', 0, {'hidden': True}), (-1, 'user', 'about me', 0, {'ctype': 'user_editable_context'}),
        (0, 'user', 'write a summary', 0), (1, 'assistant', 'Here it is.', 0),
        (5, 'user', "No, that's wrong: use bullets", 0), (6, 'assistant', 'Fixed.', 0),
        (8, 'user', 'thanks', 0), (9, 'assistant', 'You are welcome.', 0)], off_branch=3)
    b = gpt_chat('B questions', [
        (0, 'user', 'make a report', 0), (1, 'assistant', 'Which format do you want?', 0),
        (2, 'user', 'csv', 0), (3, 'assistant', 'Which columns?', 0),
        (4, 'user', 'all', 0), (6, 'assistant', 'Done: report.csv', 0)])
    rows = []
    for i in range(45):
        t = 2 * i + (118 if i >= 25 else 0)
        rows += [(t, 'user', 'x' * 5000 if i == 0 else 'step %d' % i, 1 if i == 3 else 0), (t + 1, 'assistant', 'ok.', 0)]
    return [a, b, gpt_chat('C long', rows)]


class ChatGPTReport(unittest.TestCase):
    S = os.path.join(ROOT, 'extras', 'chatgpt', 'toi_uu_token_report.py')

    def test_numbers(self):
        sys.path.insert(0, os.path.dirname(self.S))
        import toi_uu_token_report as T
        st = [T.chat_stats(c) for c in gpt_export()]
        self.assertEqual([s['user_msgs'] for s in st], [3, 3, 45])     # hidden, context, edited branch skipped
        self.assertEqual([s['active'] / 60 for s in st], [9, 6, 88])   # 119-min break not counted
        self.assertEqual((st[0]['corr'], st[0]['corr_s'] / 60), (1, 5))
        self.assertEqual((st[1]['corr'], st[1]['extra'], st[1]['extra_s'] / 60), (0, 1, 2))
        c = st[2]
        self.assertEqual((c['cold'], c['big'], c['imgs'], c['past_long_s'] / 60, c['corr'], c['extra']),
                         (1, 1, 1, 9, 0, 0))
        r = T.analyze(gpt_export())
        self.assertEqual((r['recent_chats'], r['active_min'], r['waste_min'], r['ideal_min'], r['long_n']),
                         (3, 103, 7, 96, 1))
        self.assertTrue(r['blocker'][0].startswith('corrections'))

    def test_cli_zip_and_auto_find(self):
        d = tempfile.mkdtemp()
        try:
            j = os.path.join(d, 'conversations.json')
            write(j, json.dumps(gpt_export()))
            z = os.path.join(d, 'export.zip')
            import zipfile
            with zipfile.ZipFile(z, 'w') as f:
                f.write(j, 'conversations.json')
            for args, cwd in (([z], None), ([], d)):
                r = subprocess.run([PY, self.S] + args, capture_output=True, text=True, timeout=30, cwd=cwd)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn('toi-uu-token report: 3 chats', r.stdout)
                self.assertIn('gap 7%', r.stdout)
                self.assertIn('INSTRUCTIONS FOR THE ASSISTANT', r.stdout)
                self.assertNotIn('write a summary', r.stdout)                # chat contents never printed
        finally:
            shutil.rmtree(d, ignore_errors=True)


class ChatGPTPage(unittest.TestCase):
    def blocks(self, rel):
        with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
            return re.findall(r'```\n(.*?)```', f.read(), re.S)

    def test_paste_blocks_same_and_fit_the_box(self):
        en, vi = self.blocks('extras/chatgpt/INSTRUCTIONS.md'), self.blocks('extras/chatgpt/toi-uu-token-chatgpt.md')
        self.assertGreaterEqual(len(en), 2)
        self.assertEqual(en[:2], vi[:2])
        for b in en[:2]:
            self.assertLessEqual(len(b), 1450)



if __name__ == '__main__':
    unittest.main()
