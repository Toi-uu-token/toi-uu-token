#!/usr/bin/env python3
"""Soát màn hình trước phát hành (0 token, chỉ đọc). Chạy: python3 tools/soat_man_hinh.py [thư_mục_gói]
Bắt 3 lỗi người dùng từng thấy (14/12): chữ tiếng Anh lọt vào câu tiếng Việt · nhắc /clear thiếu hộp copy ·
lộ thông tin cá nhân trong bản công khai. Thoát 1 nếu có lỗi (dùng làm cổng trước khi đẩy)."""
import ast, os, re, sys

ANH = {'the', 'your', 'you', 'this', 'that', 'with', 'session', 'handoff', 'continue', 'please', 'then',
       'and', 'is', 'are', 'of', 'for', 'was', 'has', 'not', 'will', 'saved', 'context', 'when', 'run'}
# Mẫu chung: đường dẫn máy riêng + email thật. Tên riêng của bạn: mỗi dòng 1 mẫu trong ~/.config/toi-uu-token/rieng.txt
# (file nằm NGOÀI gói, không bao giờ bị đẩy lên).
_MAU = [r'/Users/[a-z]', r'/home/[a-z]', 'private' + 'relay', r'[\w.+-]+@(?!users\.noreply\.github\.com)[\w-]+\.[a-z]{2,}']
_F = os.path.expanduser('~/.config/toi-uu-token/rieng.txt')
if os.path.exists(_F):
    _MAU += [re.escape(d.strip()) for d in open(_F, encoding='utf-8') if d.strip() and not d.startswith('#')]
RIENG = re.compile('|'.join(_MAU), re.I)
BO_QUA = {'.git', '__pycache__', 'dist', 'node_modules'}


def chu_anh(s):
    tu = [w.strip('.,;:!?()"\'«»—…*') for w in s.split() if not re.search(r'[/:._\-`=<>{}\[\]|@#]', w)]
    return sorted({w for w in tu if w.lower() in ANH})


def chuoi(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def soat(goc):
    loi = []
    for thu_muc, dirs, files in os.walk(goc):
        dirs[:] = [d for d in dirs if d not in BO_QUA and d != 'tests']
        for f in files:
            p = os.path.join(thu_muc, f); rel = os.path.relpath(p, goc)
            if not f.endswith(('.py', '.md', '.json', '.sh', '.txt')):
                continue
            text = open(p, encoding='utf-8', errors='ignore').read()
            for i, dong in enumerate(text.splitlines(), 1):
                if RIENG.search(dong):
                    loi.append(f'🔒 lộ thông tin riêng: {rel}:{i}: {dong.strip()[:90]}')
            if not f.endswith('.py'):
                continue
            try:
                cay = ast.parse(text)
            except SyntaxError as e:
                loi.append(f'💥 lỗi cú pháp: {rel}: {e}'); continue
            for n in ast.walk(cay):
                if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'vi' and n.args:
                    viet = ' '.join(chuoi(n.args[0]))
                    a = chu_anh(viet)
                    if a:
                        loi.append(f'🇬🇧 chữ Anh trong câu Việt: {rel}:{n.lineno}: {a} ← "{viet[:80]}"')
            if re.search(r'gõ: tiếp|chỉ gõ t|then type', text) and 'own fenced code block' not in text:
                loi.append(f'📋 nhắc /clear thiếu hộp copy: {rel} (dặn Claude: `/clear` một mình trong 1 hộp code)')
    return loi


if __name__ == '__main__':
    goc = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
    loi = soat(goc)
    print('\n'.join(loi) if loi else f'✅ Soát màn hình: 0 lỗi ({os.path.basename(goc)})')
    sys.exit(1 if loi else 0)
