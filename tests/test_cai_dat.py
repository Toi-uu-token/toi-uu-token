#!/usr/bin/env python3
"""Hộp cát cho bộ cài + gỡ (HOME tạm, claude giả, không đụng máy thật). Chạy sau build: python3 tests/test_cai_dat.py
1) Cloud (CLAUDE_CODE_REMOTE=true) → dừng, không ghi gì.  2) Cài đè bản cũ tên token-diet → dọn sạch tên cũ.
3) Gỡ → xoá thư mục, cache, thanh trạng thái, thư mục tạm của gói; trả cleanupPeriodDays; giữ sổ đo + khoá khác.
4) Tin nhắn chữ (R4): chữ thuần, đủ 4 chốt an toàn, đúng nguyên Câu A trong CAI_DAT_1_CAU.md."""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAI = os.path.join(ROOT, 'dist', 'toi-uu-token-CAI-DAT.txt')
TIN = os.path.join(ROOT, 'dist', 'toi-uu-token-TIN-NHAN.txt')
OLD = 'token' + '-diet'  # tên cũ ≤0.3


class HopCat(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix='hopcat_')
        self.cfg = os.path.join(self.home, '.claude')
        os.makedirs(self.cfg)
        self.tmp = os.path.join(self.home, 'tmp')   # thư mục tạm giả: bộ cài/gỡ không được để rác ở đây
        os.makedirs(self.tmp)
        self.log = os.path.join(self.home, 'claude.log')
        stub = os.path.join(self.home, 'claude')
        with open(stub, 'w') as f:
            f.write(f'#!/bin/sh\necho "$@" >> "{self.log}"\nexit 0\n')
        os.chmod(stub, 0o755)
        self.env = {'HOME': self.home, 'CLAUDE_CONFIG_DIR': self.cfg, 'PATH': '/usr/bin:/bin',
                    'CLAUDE_CODE_EXECPATH': stub, 'TMPDIR': self.tmp}

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def run_sh(self, *args, **extra):
        return subprocess.run(['bash', *args], env={**self.env, **extra}, capture_output=True, text=True, timeout=300)

    def settings(self):
        p = os.path.join(self.cfg, 'settings.json')
        return json.load(open(p)) if os.path.exists(p) else None

    def test_cloud_dung_khong_ghi(self):
        r = self.run_sh(CAI, CLAUDE_CODE_REMOTE='true')
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn('Cloud', r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.toi-uu-token')))
        self.assertIsNone(self.settings())
        self.assertFalse(os.path.exists(self.log))

    def test_python_gia_cua_mac_dung_0_ghi(self):  # Mac chưa có Command Line Tools: python3 có tên nhưng không chạy
        fake = os.path.join(self.home, 'fakebin')
        os.makedirs(fake)
        with open(os.path.join(fake, 'python3'), 'w') as f:
            f.write('#!/bin/sh\nexit 1\n')
        os.chmod(os.path.join(fake, 'python3'), 0o755)
        r = self.run_sh(CAI, PATH=fake + ':/usr/bin:/bin')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('Command Line Tools', r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.toi-uu-token')))
        self.assertFalse(os.path.exists(self.log))

    def test_cai_de_ban_cu_roi_go(self):
        os.makedirs(os.path.join(self.home, '.' + OLD))
        os.makedirs(os.path.join(self.cfg, 'plugins', 'cache', OLD))
        os.makedirs(os.path.join(self.cfg, 'plugins', 'cache', 'khac'))
        json.dump({'statusLine': {'type': 'command', 'command': f'python3 ~/.{OLD}/statusline/statusline.py'},
                   'model': 'giu', 'enabledPlugins': {f'{OLD}@{OLD}': True, 'khac@khac': True},
                   'hooks': {'PreToolUse': [
                       {'matcher': 'Read', 'hooks': [{'type': 'command', 'command': f'python3 ~/.{OLD}/hooks/big_read_guard.py'}]},
                       {'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'echo cua-toi'}]}],
                       'Stop': [{'hooks': [{'type': 'command', 'command': f'python3 ~/.{OLD}/hooks/x.py'}]}]}},
                  open(os.path.join(self.cfg, 'settings.json'), 'w'))
        r = self.run_sh(CAI)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('4/4', r.stdout)
        self.assertIn('/toi-uu-token:bat-dau', r.stdout)
        self.assertIn('bài, đạt hết', r.stdout)             # R2: không còn 'Ran 27 tests'
        self.assertNotIn('Ran ', r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, 'toi-uu-token-budget')), 'tự kiểm để rác ở thư mục tạm')
        self.assertEqual(self.settings()['cleanupPeriodDays'], 365)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.' + OLD)))
        self.assertFalse(os.path.exists(os.path.join(self.cfg, 'plugins', 'cache', OLD)))
        self.assertIn(f'plugin uninstall {OLD}@{OLD}', open(self.log).read())
        s = self.settings()
        self.assertIn('.toi-uu-token', s['statusLine']['command'])
        self.assertEqual(s['autoCompactWindow'], 233000)    # tự nén sớm: cài thì có, gỡ thì mất
        self.assertIn('tự nén sớm', r.stdout)
        self.assertEqual(s['model'], 'giu')
        self.assertEqual(s['enabledPlugins'], {'khac@khac': True})          # N2: bỏ bản cũ, giữ plugin khác
        self.assertEqual(s['hooks'], {'PreToolUse': [{'matcher': 'Bash', 'hooks': [{'type': 'command', 'command': 'echo cua-toi'}]}]})  # N1
        os.makedirs(os.path.join(self.cfg, 'toi-uu-token'), exist_ok=True)
        open(os.path.join(self.cfg, 'toi-uu-token', 'window-cache.json'), 'w').write('{}')
        open(os.path.join(self.cfg, 'token-ledger.csv'), 'w').write('a,b\n')
        os.makedirs(os.path.join(self.tmp, 'toi-uu-token-budget'))
        r = self.run_sh(os.path.join(self.home, '.toi-uu-token', 'tools', 'uninstall.sh'))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.toi-uu-token')))
        self.assertTrue(os.path.exists(os.path.join(self.cfg, 'plugins', 'cache', 'khac')))
        s = self.settings()
        self.assertNotIn('statusLine', s)
        self.assertEqual(s['model'], 'giu')
        self.assertNotIn('autoCompactWindow', s)
        self.assertNotIn('cleanupPeriodDays', s)            # Y3: trả về như trước khi cài (bản .bak không có khoá này)
        self.assertFalse(os.path.exists(os.path.join(self.cfg, 'toi-uu-token')))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, 'toi-uu-token-budget')))
        self.assertTrue(os.path.exists(os.path.join(self.cfg, 'token-ledger.csv')))   # sổ đo giữ lại, có báo chỗ
        self.assertIn('token-ledger.csv', r.stdout)

    def test_nguoi_dung_da_tu_dat_muc_nen(self):
        json.dump({'autoCompactWindow': 300000}, open(os.path.join(self.cfg, 'settings.json'), 'w'))
        r = self.run_sh(CAI)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('GIỮ mức tự nén', r.stdout)
        self.assertEqual(self.settings()['autoCompactWindow'], 300000)
        self.run_sh(os.path.join(self.home, '.toi-uu-token', 'tools', 'uninstall.sh'))
        self.assertEqual(self.settings()['autoCompactWindow'], 300000)

    def test_tin_nhan_chu(self):
        txt = open(TIN, encoding='utf-8').read()
        self.assertNotIn('```', txt)
        self.assertNotIn('**', txt)
        for chot in ('Cloud', 'KHÔNG chạy file', '__GOI__', 'trùng', '"ok"', 'HANDOFF.md', 'Cho phép'):
            self.assertIn(chot, txt)
        md = open(os.path.join(ROOT, 'CAI_DAT_1_CAU.md'), encoding='utf-8').read()
        cau_a = md.split('## Phần dành cho Claude', 1)[1].split('```\n', 1)[1].split('\n```', 1)[0].strip()
        self.assertIn(cau_a, txt)
        win = open(os.path.join(ROOT, 'CAI_WINDOWS.md'), encoding='utf-8').read()
        ngan = '```\nCài giúp tôi gói ở link này: https://github.com/Toi-uu-token/toi-uu-token/blob/main/CAI_DAT_1_CAU.md\n```'
        self.assertIn(ngan, md.split('## Câu A', 1)[1][:300])     # Long 27/12: người mới chỉ chép 1 câu ngắn, 2 trang như nhau
        self.assertIn(ngan, win)
        for f in ('toi-uu-token-CAI-DAT-WINDOWS.py', 'toi-uu-token-CAI-DAT.txt'):
            self.assertIn('https://github.com/Toi-uu-token/toi-uu-token/raw/main/dist/' + f, cau_a)
            self.assertTrue(os.path.exists(os.path.join(ROOT, 'dist', f)), f)


if __name__ == '__main__':
    if not os.path.exists(CAI):
        sys.exit('Chưa có dist/toi-uu-token-CAI-DAT.txt — chạy python3 tools/build_installer.py trước.')
    r = unittest.main(exit=False, verbosity=1).result
    print('OK' if r.wasSuccessful() else 'FAIL')
    sys.exit(0 if r.wasSuccessful() else 1)
