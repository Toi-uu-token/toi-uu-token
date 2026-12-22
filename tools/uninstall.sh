#!/usr/bin/env bash
# Gỡ toi-uu-token: plugin + marketplace + thanh trạng thái + thư mục ~/.toi-uu-token + bộ đệm ~/.claude/toi-uu-token
# + 2 thư mục tạm; bỏ mức tự nén sớm gói đã đặt (bạn tự chỉnh thì giữ); trả cleanupPeriodDays về như trước khi cài (nếu còn bản sao lưu). GIỮ sổ đo token-ledger.csv.
DEST="${TOI_UU_TOKEN_HOME:-$HOME/.toi-uu-token}"
CLAUDE_BIN="$(command -v claude || true)"
# App Claude máy tính (tab Code) không đặt lệnh claude vào PATH → dùng bản Claude Code đang chạy lệnh gỡ này.
if [ -z "$CLAUDE_BIN" ] && [ -x "${CLAUDE_CODE_EXECPATH:-}" ]; then CLAUDE_BIN="$CLAUDE_CODE_EXECPATH"; fi
[ -n "$CLAUDE_BIN" ] || echo "⚠️ Không thấy Claude Code — chạy lệnh gỡ này trong tab Code của app Claude để gỡ cả plugin."
# Gỡ cả tên cũ (bản ≤0.3 tên "token-diet") lẫn tên mới.
for name in toi-uu-token token-diet; do
  for mk in "$name" "$name-local"; do
    "${CLAUDE_BIN:-claude}" plugin uninstall "$name@$mk" -s user -y >/dev/null 2>&1
    "${CLAUDE_BIN:-claude}" plugin marketplace remove "$mk" >/dev/null 2>&1
  done
done
# `plugin uninstall` để sót bản lưu tạm (cache) → xoá luôn.
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
rm -rf "$CFG/plugins/cache/toi-uu-token" "$CFG/plugins/cache/toi-uu-token-local" \
       "$CFG/plugins/cache/token-diet" "$CFG/plugins/cache/token-diet-local"
python3 - <<'PY'
import glob, json, os
p = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'settings.json')
if os.path.exists(p):
    s = json.load(open(p, encoding='utf-8'))
    changed = False
    sl = json.dumps(s.get('statusLine', ''))
    if 'toi-uu-token' in sl or 'token-diet' in sl:
        s.pop('statusLine')
        changed = True
    # cleanupPeriodDays: gói đặt 365 → trả về giá trị trong bản sao lưu CŨ NHẤT (trước lần cài đầu), nếu người dùng chưa tự đổi
    baks = sorted(glob.glob(p + '.bak-toi-uu-token-*'))
    if baks and s.get('cleanupPeriodDays') == 365:
        try:
            old = json.load(open(baks[0], encoding='utf-8'))
        except Exception:
            old = None
        if isinstance(old, dict) and old.get('cleanupPeriodDays') != 365:
            if 'cleanupPeriodDays' in old:
                s['cleanupPeriodDays'] = old['cleanupPeriodDays']
            else:
                s.pop('cleanupPeriodDays')
            changed = True
    # tự nén sớm: chỉ bỏ khi có dấu của gói VÀ giá trị còn đúng như gói đặt
    try:
        dau = json.load(open(os.path.join(os.path.dirname(p), 'toi-uu-token', 'nen-som.json'), encoding='utf-8'))
        if s.get('autoCompactWindow') == dau['autoCompactWindow']:
            s.pop('autoCompactWindow')
            changed = True
    except Exception:
        pass
    if changed:
        json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
PY
TMPD="$(python3 -c 'import tempfile; print(tempfile.gettempdir())' 2>/dev/null || echo /tmp)"
rm -rf "$DEST" "$HOME/.token-diet" "$CFG/toi-uu-token" "$TMPD/toi-uu-token-budget" "$TMPD/toi-uu-token-reads"
echo "✅ Đã gỡ toi-uu-token. Thoát Claude Code rồi mở lại."
[ -f "$CFG/token-ledger.csv" ] && echo "   Giữ lại sổ đo token: $CFG/token-ledger.csv (không cần thì xoá file này)."
exit 0
