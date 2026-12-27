#!/usr/bin/env python3
"""Tự nén sớm (hooks/early_compact.py) trong thư mục cấu hình tạm, không đụng máy thật. Chạy: python3 tests/test_nen_som.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'hooks', 'early_compact.py')
B = os.path.join(ROOT, 'hooks', 'session_budget.py')
BO = ('CLAUDE_CODE_AUTO_COMPACT_WINDOW', 'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE', 'DISABLE_AUTO_COMPACT', 'DISABLE_COMPACT')


class NenSom(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='nensom_')
        self.cfg = os.path.join(self.d, 'cfg')
        self.cwd = os.path.join(self.d, 'duan')
        os.makedirs(self.cfg)
        os.makedirs(os.path.join(self.cwd, '.claude'))
        self.p = os.path.join(self.cfg, 'settings.json')
        self.dau = os.path.join(self.cfg, 'toi-uu-token', 'nen-som.json')

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def chay(self, script, *args, vao='', **env):
        e = {k: v for k, v in os.environ.items() if k not in BO and not k.startswith('TOI_UU_TOKEN_')}
        e.update(CLAUDE_CONFIG_DIR=self.cfg, TMPDIR=self.d, **env)
        r = subprocess.run([sys.executable, script, *args], input=vao, env=e, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, '')
        return r.stdout

    def ghi(self, s, p=None):
        with open(p or self.p, 'w', encoding='utf-8') as f:
            json.dump(s, f)

    def doc(self):
        with open(self.p, encoding='utf-8') as f:
            return json.load(f)

    def nhac(self, model='claude-opus-5-6', **env):
        """Lời nhắc 40 bước: True = 'máy sẽ tự nén', False = 'Claude tự ghi bàn giao rồi làm tiếp'."""
        tp = os.path.join(self.d, 't.jsonl')
        self.ghi({'type': 'assistant', 'message': {'model': model, 'usage': {'input_tokens': 9}}}, tp)
        self.n = getattr(self, 'n', 0) + 1
        o = self.chay(B, vao=json.dumps({'session_id': f's{self.n}', 'transcript_path': tp, 'cwd': self.cwd}),
                      TOI_UU_TOKEN_CALLS='1', **env)
        self.assertIn('additionalContext', o)
        return 'Máy sẽ tự nén' in o

    def test_bat_khi_trong_giu_khoa_khac(self):
        self.ghi({'model': 'opus', 'env': {'A': '1'}})
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat'))
        self.assertEqual(self.doc(), {'model': 'opus', 'env': {'A': '1'}, 'autoCompactWindow': 233000})
        self.assertTrue(os.path.exists(self.dau))
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat'))        # chạy lần 2 không đổi gì

    def test_chua_co_settings(self):
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat'))
        self.assertEqual(self.doc(), {'autoCompactWindow': 233000})

    def test_khong_de_len_thu_nguoi_dung_da_dat(self):
        for s in ({'autoCompactWindow': 300000}, {'autoCompactWindow': 'auto'}, {'autoCompactEnabled': False},
                  {'modelSettings': {'claude-opus-5-6': {'autoCompactWindow': 'auto'}}},
                  {'env': {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '170000'}}, {'env': {'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE': '60'}},
                  {'env': {'DISABLE_AUTO_COMPACT': '1'}}, {'env': {'TOI_UU_TOKEN_NO_EARLYCOMPACT': '1'}}):
            self.ghi(s)
            self.assertNotIn('NEN_SOM=bat', self.chay(S, 'bat'), s)
            self.assertEqual(self.doc(), s)
            self.assertFalse(os.path.exists(self.dau))
        self.ghi({})
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat', CLAUDE_CODE_AUTO_COMPACT_WINDOW='170000'))   # Mức 2 đang lo
        self.chay(S, 'bat', CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='60')
        self.assertEqual(self.doc(), {})

    def test_json_hong_giu_nguyen(self):
        with open(self.p, 'w') as f:
            f.write('{"a": 1,')
        for lenh in ('bat', 'tat'):
            self.assertIn('NEN_SOM=loi', self.chay(S, lenh))
        self.chay(S, TOI_UU_TOKEN_NO_EARLYCOMPACT='1')
        self.assertEqual(open(self.p).read(), '{"a": 1,')

    def test_tat_nho_y_nguoi_dung_va_bat_lai(self):
        self.chay(S, 'bat')
        self.assertIn('NEN_SOM=tat', self.chay(S, 'tat'))
        self.assertEqual(self.doc(), {'env': {'TOI_UU_TOKEN_NO_EARLYCOMPACT': '1'}})
        self.assertIn('NEN_SOM=tat', self.chay(S, 'bat'))        # cài lại không tự bật
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat', '--lai', TOI_UU_TOKEN_NO_EARLYCOMPACT='1'))
        self.assertEqual(self.doc(), {'autoCompactWindow': 233000})

    def test_nguoi_dung_tu_xoa_hoac_tu_doi(self):
        self.chay(S, 'bat')
        self.ghi({})                                             # tự xoá khoá → lần cài sau không đặt lại
        self.assertIn('NEN_SOM=tat', self.chay(S, 'bat'))
        self.assertEqual(self.doc(), {})
        self.ghi({'autoCompactWindow': 250000})                  # tự đổi số → tắt không xoá số của họ
        self.chay(S, 'tat')
        self.assertEqual(self.doc()['autoCompactWindow'], 250000)

    def test_moc_mo_phien(self):
        self.chay(S)
        self.assertFalse(os.path.exists(self.p))                 # móc không tự bật cho ai
        self.chay(S, 'bat')
        self.assertEqual(self.chay(S), '')
        self.assertEqual(self.doc(), {'autoCompactWindow': 233000})
        self.chay(S, TOI_UU_TOKEN_NO_EARLYCOMPACT='1')
        self.assertEqual(self.doc(), {})
        self.assertFalse(os.path.exists(self.dau))

    def test_nang_muc_cu_cua_goi(self):
        # 0.4.21: máy đã cài bản cũ (170000 + dấu của gói) → cài lại thì nâng; số người dùng tự đặt thì không đụng
        os.makedirs(os.path.dirname(self.dau), exist_ok=True)
        json.dump({'autoCompactWindow': 170000}, open(self.dau, 'w'))
        self.ghi({'autoCompactWindow': 170000})
        self.assertIn('NEN_SOM=bat', self.chay(S, 'bat'))
        self.assertEqual(self.doc(), {'autoCompactWindow': 233000})
        self.assertEqual(json.load(open(self.dau)), {'autoCompactWindow': 233000})
        self.ghi({'autoCompactWindow': 170000}); os.remove(self.dau)      # không có dấu = người dùng tự đặt
        self.chay(S, 'bat')
        self.assertEqual(self.doc(), {'autoCompactWindow': 170000})

    def test_moc_nhac_truoc_luc_nen(self):
        sys.path.insert(0, os.path.join(os.path.dirname(S)))
        import session_budget as b
        cu = {k: os.environ.pop(k, None) for k in ('CLAUDE_CODE_AUTO_COMPACT_WINDOW', 'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE')}
        try:
            for w, moc in (('233000', 185_000), ('170000', 122_000), ('1m', 185_000)):
                os.environ['CLAUDE_CODE_AUTO_COMPACT_WINDOW'] = w
                self.assertEqual(b.moc_ctx(self.cwd, 'opus-5-6'), moc, w)
        finally:
            os.environ.pop('CLAUDE_CODE_AUTO_COMPACT_WINDOW', None)
            os.environ.update({k: v for k, v in cu.items() if v is not None})

    def test_loi_nhac_40_buoc(self):
        self.assertFalse(self.nhac())
        self.assertTrue(self.nhac(CLAUDE_CODE_AUTO_COMPACT_WINDOW='170000'))
        self.assertTrue(self.nhac(CLAUDE_CODE_AUTO_COMPACT_WINDOW='200k'))
        self.assertFalse(self.nhac(CLAUDE_CODE_AUTO_COMPACT_WINDOW='1m'))
        self.assertFalse(self.nhac(CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='50'))   # 50% của 1 triệu = 500k, không sớm
        self.assertTrue(self.nhac(CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='20'))
        self.assertTrue(self.nhac(CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='60', CLAUDE_CODE_AUTO_COMPACT_WINDOW='400k'))
        self.ghi({'autoCompactWindow': 233000})
        self.assertTrue(self.nhac())
        self.assertFalse(self.nhac(DISABLE_AUTO_COMPACT='1'))
        self.ghi({'autoCompactWindow': 233000, 'autoCompactEnabled': False})
        self.assertFalse(self.nhac())
        self.ghi({'autoCompactWindow': 233000, 'modelSettings': {'claude-opus-5-6': {'autoCompactWindow': 'auto'}}})
        self.assertFalse(self.nhac())
        self.assertTrue(self.nhac('claude-haiku-5-5'))           # bản riêng của model khác không ảnh hưởng
        self.ghi({'autoCompactWindow': 233000})
        self.ghi({'autoCompactWindow': 900000}, os.path.join(self.cwd, '.claude', 'settings.json'))
        self.assertFalse(self.nhac())                            # dự án thắng máy


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    print('OK' if r.wasSuccessful() else 'FAIL')
    sys.exit(0 if r.wasSuccessful() else 1)
