---
description: Báo cáo token tuần — bạn tốn ở đâu, mỗi lần Claude làm việc tốn bao nhiêu, nên đổi 1 thói quen nào
allowed-tools: Bash(python3:*)
---
Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/token_report.py" $ARGUMENTS`. Do NOT paste the raw table unless the user asks
("xem bảng" / "show table"). Answer in the user's language (default Vietnamese), short sentences, no jargon, ≤8 lines:
- Translate the numbers the script printed into plain words, quoting them exactly (never recompute):
  `W/call` = "mỗi lần Claude làm 1 việc tốn ~X nghìn token" · `ctx_med` = "mỗi lần Claude đọc lại ~X nghìn chữ của cuộc
  trò chuyện" · `>150k` = "X% số lần là lúc chat đã quá dài (đắt nhất)" · `par` = "X% số lần làm nhiều việc cùng lúc" ·
  `hit` = "X% được tính giá rẻ nhờ bộ nhớ đệm". Several weeks → say which way each number moved.
- Then ONE habit to change this week, tied to the worst number (`>150k` high → nói "bật nén sớm" nếu chưa bật; chỉ khuyên /clear khi quay lại sau hơn 1 giờ;
  `par` low → bảo Claude làm các việc độc lập cùng lúc; `W/call` high → gọn CLAUDE.md/plugin, đọc file từng đoạn).
- Any command the user must type (e.g. `/clear`, `tiếp`, `/effort high`) → its own fenced code block so the app shows a Copy button; never inline in a sentence.
- "No API calls found" → say there is not enough history yet; try again after 2–3 days of use.
