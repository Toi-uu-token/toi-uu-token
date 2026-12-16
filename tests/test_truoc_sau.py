#!/usr/bin/env python3
"""token_report: 1 dòng so 7 ngày trước / 7 ngày sau ngày cài (Duet soát 15/12 · v0.4.14). Chạy: python3 tests/test_truoc_sau.py"""
import os, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
os.environ.pop('TOI_UU_TOKEN_LANG', None)
import token_report as tr

INST = datetime(2026, 12, 1, tzinfo=timezone.utc)


def rows(start, n, cr):
    return [{'_t': start + timedelta(minutes=10 * i), 'project': 'p', 'session': f's{i // 10}', 'sub': 0,
             'inp': 100, 'out': 100, 'cw': 0, 'cr': cr, 'tools': 1} for i in range(n)]


class TruocSau(unittest.TestCase):
    def test_chua_cai(self):
        self.assertIsNone(tr.before_after([], None, INST))

    def test_chua_du_7_ngay(self):
        s = tr.before_after(rows(INST - timedelta(days=5), 30, 1000), INST, INST + timedelta(days=2, hours=1))
        self.assertIn('còn 5 ngày', s)

    def test_khong_co_moc_truoc(self):  # người mới tinh: không lịch sử trước cài
        s = tr.before_after(rows(INST + timedelta(hours=1), 30, 1000), INST, INST + timedelta(days=8))
        self.assertIn('không có mốc "trước"', s)

    def test_so_duoc(self):  # trước: 100+500+0.1*100000=10600/lượt · sau: 100+500+0.1*50000=5600 → -47%
        r = rows(INST - timedelta(days=6), 30, 100_000) + rows(INST + timedelta(days=1), 30, 50_000)
        s = tr.before_after(r, INST, INST + timedelta(days=8))
        self.assertIn('10.6k → 5.6k', s)
        self.assertIn('-47%', s)
        self.assertIn('mỗi bước công cụ', s)

    def test_doc_ngay_cai(self):
        d = tempfile.mkdtemp()
        os.environ['TOI_UU_TOKEN_HOME'] = d
        try:
            open(os.path.join(d, 'installed-at'), 'w').write(str(int(INST.timestamp())))
            self.assertEqual(tr.install_time('/khong-co'), INST)
            os.remove(os.path.join(d, 'installed-at'))
            self.assertIsNone(tr.install_time('/khong-co'))
        finally:
            os.environ.pop('TOI_UU_TOKEN_HOME')


if __name__ == '__main__':
    unittest.main()
