#!/usr/bin/env python3
"""Cổng soát màn hình (Long 3A 14/12): gói phải 0 lỗi mới phát hành."""
import os, subprocess, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Soat(unittest.TestCase):
    def test_goi_0_loi(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'soat_man_hinh.py'), ROOT],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_bat_duoc_loi(self):
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import soat_man_hinh as s
        self.assertTrue(s.chu_anh('Tối ưu token: this session was saved'))
        self.assertFalse(s.chu_anh('Tối ưu token: gõ /toi-uu-token:handoff rồi /clear'))


if __name__ == '__main__':
    unittest.main()
