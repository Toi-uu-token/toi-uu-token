#!/usr/bin/env python3
"""toi-uu-token: tự nén sớm — để Claude Code tự tóm tắt chat dài ở ~200 nghìn token, không phải gõ /clear.

Cách làm: đặt khoá chính thức "autoCompactWindow": 233000 trong ~/.claude/settings.json. Chỉ đặt khi người dùng CHƯA tự
chỉnh gì về tự nén (kể cả đã tắt). Ghi dấu vào <CLAUDE_CONFIG_DIR>/toi-uu-token/nen-som.json để lúc tắt/gỡ chỉ bỏ đúng
giá trị gói đã đặt.

Vì sao không dùng CLAUDE_AUTOCOMPACT_PCT_OVERRIDE: tài liệu Claude Code (env-vars, đọc 22/12/2026) ghi với model cửa sổ
1 triệu, biến này làm cửa sổ mặc định thành 1 triệu → 50% = ~500k, MUỘN hơn mức mặc định auto (~367k).

  early_compact.py             móc SessionStart: có TOI_UU_TOKEN_NO_EARLYCOMPACT=1 thì bỏ giá trị gói đã đặt
  early_compact.py bat [--lai] bật (--lai: người dùng chủ động xin bật lại sau khi đã tắt)
  early_compact.py tat         tắt, và nhớ là đã tắt để lần cài sau không bật lại
"""
import json, os, shutil, sys

WINDOW = 233_000        # cửa sổ; Claude Code nén khi còn cách mép ~33k → ~200k (0.4.21; đo với 170000: nén ở 131–143k)
CU = (170_000,)         # mức gói đặt ở bản trước (0.4.15–0.4.20): cài lại thì nâng lên, tắt/gỡ thì vẫn bỏ được
LE = 33_000
SOM = 250_000           # nén ở dưới mức này mới coi là "sớm" → khỏi nhắc /clear
CONG_TAC = 'TOI_UU_TOKEN_NO_EARLYCOMPACT'
TAT_NEN = ('DISABLE_AUTO_COMPACT', 'DISABLE_COMPACT')
BIEN = ('CLAUDE_CODE_AUTO_COMPACT_WINDOW', 'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE')


def cfg():
    return os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')


def duong():
    return os.path.join(cfg(), 'settings.json')


def dau():
    return os.path.join(cfg(), 'toi-uu-token', 'nen-som.json')


def doc(path):
    """-> dict; {} khi chưa có file/không phải object. JSON hỏng → ném lỗi (người gọi không được ghi đè)."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        txt = f.read().strip()
    s = json.loads(txt) if txt else {}
    if not isinstance(s, dict):
        raise ValueError('settings.json không phải dạng { }')
    return s


def ghi(s):
    p = os.path.realpath(duong())
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp-nen-som'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    if os.path.exists(p):
        shutil.copymode(p, tmp)
    os.replace(tmp, p)


def so(v):
    """170000 · '170000' · '200k' · '1m' → số token; 'auto'/sai → None."""
    if isinstance(v, bool) or v is None:
        return None
    t = str(v).strip().lower()
    nhan = {'k': 1_000, 'm': 1_000_000}.get(t[-1:], 1)
    try:
        return int(float(t[:-1] if nhan > 1 else t) * nhan)
    except ValueError:
        return None


def _bien(s, ten):
    e = s.get('env')
    return os.environ.get(ten) or (str(e.get(ten) or '') if isinstance(e, dict) else '')


def _bat(v):
    return str(v).lower() in ('1', 'true', 'yes', 'on')


def _cua_so(s, model=''):
    """Cửa sổ ghi trong 1 file settings: bản riêng của model thắng bản chung. model='' → bất kỳ model nào."""
    ms = s.get('modelSettings')
    for ten, o in (ms.items() if isinstance(ms, dict) else ()):
        if isinstance(o, dict) and o.get('autoCompactWindow') is not None:
            if not model or ten.replace('claude-', '') == model:
                return o['autoCompactWindow']
    return s.get('autoCompactWindow')


def tinh_trang(s):
    """-> 'cong-tac' · 'tat-nen' · 'cua-goi' · 'tu-dat' · 'da-bo' · 'trong' (chưa ai đặt gì)."""
    co_dau = os.path.exists(dau())
    if _bat(_bien(s, CONG_TAC)):
        return 'cong-tac'
    if s.get('autoCompactEnabled') is False or any(_bat(_bien(s, k)) for k in TAT_NEN):
        return 'tat-nen'
    if any(_bien(s, k) for k in BIEN):
        return 'tu-dat'
    if co_dau and s.get('autoCompactWindow') in (WINDOW,) + CU:
        return 'cua-goi'
    if _cua_so(s) is not None:
        return 'tu-dat'
    return 'da-bo' if co_dau else 'trong'      # có dấu mà khoá mất = người dùng tự xoá → không đặt lại


def dat(s):
    """Thêm khoá vào s khi còn trống, hoặc nâng mức cũ của chính gói. -> True nếu có đổi (người gọi tự ghi s rồi gọi danh_dau())."""
    t = tinh_trang(s)
    if t != 'trong' and not (t == 'cua-goi' and s['autoCompactWindow'] in CU):
        return False
    s['autoCompactWindow'] = WINDOW
    return True


def danh_dau():
    os.makedirs(os.path.dirname(dau()), exist_ok=True)
    with open(dau(), 'w', encoding='utf-8') as f:
        json.dump({'autoCompactWindow': WINDOW}, f)


def bo(s):
    """Bỏ đúng giá trị gói đã đặt. -> True nếu có đổi."""
    if os.path.exists(dau()) and s.get('autoCompactWindow') in (WINDOW,) + CU:
        s.pop('autoCompactWindow')
        return True
    return False


def xoa_dau():
    if os.path.exists(dau()):
        os.remove(dau())


def diem_nen(cwd='', model=''):
    """Phiên này tự nén ở khoảng bao nhiêu token? None = đã tắt hoặc để mặc định. Đọc theo thứ tự Claude Code dùng:
    biến môi trường → dự án → máy."""
    if any(_bat(os.environ.get(k, '')) for k in TAT_NEN):
        return None
    tep = [os.path.join(cwd, '.claude', t) for t in ('settings.local.json', 'settings.json')] if cwd else []
    rong, bat = None, None
    for p in tep + [duong()]:
        try:
            s = doc(p)
        except Exception:
            continue
        if bat is None and isinstance(s.get('autoCompactEnabled'), bool):
            bat = s['autoCompactEnabled']
        if rong is None:
            rong = _cua_so(s, model or '?')
    if bat is False:
        return None
    w = so(os.environ.get(BIEN[0])) or so(rong)
    pct = so(os.environ.get(BIEN[1]))
    diem = [w - LE] if w else []
    if pct and 0 < pct <= 100:
        diem.append((w or 1_000_000) * pct // 100)     # không có cửa sổ riêng → tính theo 1 triệu (ca xấu nhất)
    return min(diem) if diem else None


def nen_som(cwd='', model=''):
    """Phiên này có tự nén sớm không (≤ SOM)?"""
    d = diem_nen(cwd, model)
    return d is not None and d <= SOM


CAU = {
    'cua-goi': ('bat', 'Chat dài tới khoảng 200 nghìn token thì Claude tự tóm tắt rồi làm tiếp, bạn không cần gõ /clear.'),
    'tu-dat': ('tu-dat', 'Máy bạn đã có mức tự nén riêng, gói giữ nguyên.'),
    'tat-nen': ('tat', 'Bạn đang tắt tự nén của Claude Code, gói giữ nguyên.'),
    'cong-tac': ('tat', 'Tự nén sớm đang tắt theo ý bạn.'),
    'da-bo': ('tat', 'Bạn đã bỏ tự nén sớm, gói không đặt lại.'),
    'trong': ('tat', 'Tự nén sớm đang tắt.'),
}


def lenh(argv):
    s = doc(duong())
    if argv[0] == 'bat':
        doi = False
        if '--lai' in argv:
            e = s.get('env')
            if isinstance(e, dict) and e.pop(CONG_TAC, None) is not None:
                doi = True
                if not e:
                    s.pop('env')
            os.environ.pop(CONG_TAC, None)
            if s.get('autoCompactWindow') is None:
                xoa_dau()
        if dat(s):
            ghi(s)
            danh_dau()
        elif doi:
            ghi(s)
    elif argv[0] == 'tat':
        bo(s)
        e = s.setdefault('env', {})
        if isinstance(e, dict):
            e[CONG_TAC] = '1'
        ghi(s)
        xoa_dau()
    ma, cau = CAU[tinh_trang(s)]
    if ma == 'tu-dat' and nen_som(os.getcwd()):
        ma, cau = 'bat', 'Máy bạn đã có sẵn mức tự nén sớm: chat dài thì Claude tự tóm tắt rồi làm tiếp. Gói giữ nguyên mức đó.'
    print(f'NEN_SOM={ma}\n{cau}')


def moc():
    if _bat(os.environ.get(CONG_TAC, '')) and os.path.exists(dau()):
        s = doc(duong())
        if bo(s):
            ghi(s)
        xoa_dau()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        try:
            lenh(sys.argv[1:])
        except Exception as e:
            print(f'NEN_SOM=loi\nKhông sửa được settings.json ({e}); đã giữ nguyên file.')
    else:
        try:
            moc()
        except Exception:
            pass
    sys.exit(0)
