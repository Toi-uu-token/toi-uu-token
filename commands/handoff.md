---
description: Ghi bàn giao ngắn (HANDOFF.md, ≤10 dòng) để gõ /clear rồi "tiếp" mà không mất việc đang làm
---
Write `./HANDOFF.md` (overwrite) with at most 10 lines, using numbers that were actually measured in this session:

```
# HANDOFF <date time>
Goal: <one line>
Done: <what is finished, with key numbers>
State: <files changed / branch / what is running>
Next: <the exact next step>
Watch out: <one trap, if any>
```

Do not paste file contents or long logs into it — point to file paths instead. Then reply with exactly ONE line in the
user's language, each typed command in its own fenced code block so the app shows a Copy button: `Đã lưu bàn giao. Bấm Copy, dán, gửi:` then block `/clear`, then `rồi gửi:` then block `tiếp`, then `(hoặc chỉ gõ t)` (English: `Handoff saved. Copy, paste, send:` block `/clear`, `then:` block `continue`)
— the plugin reloads HANDOFF.md by itself after /clear.
