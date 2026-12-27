---
name: toi-uu-token
description: Cut the token cost of Claude sessions without losing output quality, and stop hitting the usage limit. Use when a session is getting long (≈40 tool calls or ≥150k context), before reading a big file/log/CSV/JSON or an image, when editing a large file, when planning many tool calls, when returning to a chat after a break of an hour or more, when the user says "out of tokens", "hit the usage limit", "5-hour limit", "weekly limit", "hết token", "hết lượt", "hết limit", "tốn token", "too expensive", "slow", "save tokens", "tắt nén sớm", "bật nén sớm", or asks how to measure token usage. Works in Claude Code, the Claude apps (claude.ai / Desktop / phone) and the Claude API.
---

# toi-uu-token — 12 rules to stop the big token wastes in Claude

Each rule: do · why · number. The numbers come from one heavy Claude Code user; we promise no percentage (on that
machine the honest, same-method drop was about −30% per tool call, partly from changing model and work — see
`MEASUREMENT.md`). Measure your own with `/token-report`.

## The one formula

```
cost of a session ≈ Σ over turns (fixed base + everything already in the context)
```

Every turn re-sends the whole conversation. A session of N turns costs roughly **N²/2 × average message size**,
plus **N × base** (system prompt, instruction files, memory, tool/MCP/skill descriptions). Prompt caching makes
re-sent context ~10× cheaper but not free, and the cache expires after a few minutes to an hour of inactivity.
So: **short sessions, small base, nothing big pasted into the context.** Every rule below follows from this.

## The 12 rules

### 1. One task per session; hand off at ~40 calls or ≥150k context
- **Do:** when a session hits ~40 tool calls or ~150k context, write a ≤10-line handoff note (goal, done, numbers,
  next step, files) and keep going; early auto-compaction shortens the chat. Suggest `/clear` only when the user comes back after more than 1 hour. In the chat apps, move to a new chat instead. After a `/clear`, resume with one word: "tiếp"/"continue" (with the plugin installed, HANDOFF.md is reloaded after /clear; without it, say "Read HANDOFF.md and continue").
- **Why:** turn 41 re-pays for turns 1–40. Quadratic growth means two 30-turn sessions cost about half of one 60-turn session.
- **Number:** context median fell to ~90k and the share of calls above 150k from 16% to 5% after adopting this.

### 2. Keep the fixed base small
- **Do:** trim always-loaded instruction files (CLAUDE.md, AGENTS.md, custom instructions, memory). Turn off MCP
  servers and skills you have not used in 30 days; enable heavy MCP servers only in the project that needs them.
  Keep rules, move stories/history into files read on demand.
- **Why:** the base is multiplied by every single call.
- **Number:** measure it with a one-shot headless call (`claude -p "hi" --output-format json`, read input + cache
  tokens). One user went 48.8k → 43.1k (−12%) by switching off unused servers/skills, with no loss of capability.

### 3. Never load a big file whole
- **Do:** files >15KB or >200 lines: `grep -n`, `sed -n 'A,Bp'`, `head`, Read with offset/limit, or a script that
  prints a summary (counts, totals, min/max, the 5 worst rows). Do not re-read a file that has not changed.
  When reading JSON/tool output, whitelist the keys you need — never dump the whole object.
- **Why:** whatever enters the context stays until the session ends and is paid again on every later turn.
- **Number:** in one week of logs, whole-file reads cost 80k tokens and re-reading unchanged files another 14k —
  100% waste. One stray JSON key holding a text blob was ~15k tokens.

### 4. Images are the most expensive input
- **Do:** verify with numbers/text first (values, coordinates, DOM text, logs). Look at an image only when the
  user asks or the bug is visual and cannot be checked numerically. Never open the same image twice. Save
  screenshots to disk and pass the path instead of the pixels when possible.
- **Why:** one screenshot costs about as much as several pages of text and stays in the context.

### 5. Edit big files with diffs, never rewrite them
- **Do:** replace only the changed lines (Edit/patch tools, `apply_patch`, a find-and-replace with a unique anchor).
  Abort if the anchor does not match; check line count after.
- **Why:** re-sending a 34KB file to change 3 lines is ~10k tokens in, and it then sits in the context.

### 6. Batch independent tool calls in one turn
- **Do:** if calls do not depend on each other (read 3 files, run 2 checks), issue them together in one turn.
- **Why:** each separate turn re-sends the full context; 3 calls in 1 turn ≈ 1/3 of the context cost.

### 7. Do not resume a cold session
- **Do:** after a break of more than ~1 hour, start a fresh session from the handoff note instead of continuing.
- **Why:** the prompt cache has expired, so the first message back re-pays the whole context at full price
  (~10× a cached turn). On a 200k session that one message can cost more than an entire fresh session.

### 8. Match model and effort to the job
- **Do:** mechanical work with clear steps (rename, move, run a script, format) → a cheaper model or a sub-agent
  on a cheaper model; deep reasoning (design, statistics, decisions) → the strong model. Use high reasoning effort
  only where judgement matters.
- **Why:** price per token differs several-fold between model tiers; reasoning tokens are billed as output (×5).
- **Caution:** never hand decisions, statistics or anything with money at stake to the cheap tier.

### 9. Let code do the arithmetic
- **Do:** totals, averages, win rates, position sizes, reports → write/run a script and read its 10-line output.
- **Why:** reading 5,000 rows to "compute in your head" costs huge context *and* gets numbers wrong. A script costs
  a few hundred tokens and is exact. This is a correctness rule as much as a cost rule.

### 10. Measure weekly; a mistake that repeats twice becomes a hook
- **Do:** once a week check tokens per call, context size, cache hit rate, parallel-call share (Claude Code:
  `/token-report` in the plugin, or `python3 tools/token_report.py`). When the same waste happens twice, turn the
  rule into an automatic guard (a hook or a checklist line) instead of relying on memory.
- **Why:** hooks run outside the model — they cost 0 tokens and never forget. Transcripts are deleted after 30
  days by default; the report keeps a ledger so history survives (or raise `cleanupPeriodDays`).

### 11. The limit belongs to your ACCOUNT, in 5-hour windows (plus a weekly cap)
- **Do:** look at how much of the current 5-hour window is already used before starting a heavy job (the plugin
  prints it at session start and shows `5h NN%` / `wk NN%` in the status line). Start big jobs early in a fresh
  window; when the window is ~80% used, switch to cheap work (reading, planning on paper) or stop until it resets.
- **Why:** a new chat, tab or session does NOT get a new budget — every session, sub-agent and parallel window
  draws from the same account pool. Opening 3 sessions "to go faster" burns the window 3× faster.

### 12. Chain dependent steps into one command or script
- **Do:** when 3+ turns in a row each run one small command (read → grep → run → check), write the next steps as
  ONE script or one chained command that prints only what you need (`python3 - <<'EOF' … EOF`, or `a && b && c`).
- **Why:** every turn re-sends the whole context; 5 one-line turns cost ~5× the context of one 5-line script.
  Rule 6 covers calls that do not depend on each other; this rule covers the ones that do.
- **Number:** on one user's logs about 4 in 10 single-command turns could have been merged.

## Applying it

### Claude Code (plugin `toi-uu-token`)
Hooks run outside the model: 0 tokens. Every hook can be switched off alone, or all with `TOI_UU_TOKEN_OFF=1`.
| Hook | Rule | What it does | Switch off |
|---|---|---|---|
| big_read_guard | 3 | blocks reading a >15KB file whole; says how to read a slice | `TOI_UU_TOKEN_NO_BIGREAD=1` |
| early_compact | 1 | `autoCompactWindow: 170000` → long chats auto-compact at ~140k; never overrides the user's own setting | `TOI_UU_TOKEN_NO_EARLYCOMPACT=1` |
| session_budget | 1 | nudge to hand off at 40 calls / 150k context (saves the note, keeps going, never suggests /clear) | `TOI_UU_TOKEN_NO_BUDGET=1` |
| cold_session | 7 | warns when you resume a session idle >1h; the only hook that suggests /clear | `TOI_UU_TOKEN_NO_COLD=1` |
| window_budget | 11 | session start: how much of the account's 5h window is used | `TOI_UU_TOKEN_NO_WINDOW=1` |
| pre_compact_save | 1 | before auto-compact saves your last requests, edited files and last answer; reloads them after | `TOI_UU_TOKEN_NO_PRECOMPACT=1` |
| loop_guard | — | blocks wait-loops that never end (`while pgrep -f …` matching itself) | `TOI_UU_TOKEN_NO_LOOPGUARD=1` |
| restate_nudge | tu-duy | long new request → reply opens with "🧭 My understanding" | `TOI_UU_TOKEN_NO_RESTATE=1` |
| plan_check | tu-duy | plan without ⚡ / ✂️ / ⚖️ lines → reminder (warn-only; `TOI_UU_TOKEN_PLAN_STRICT=1` blocks) | `TOI_UU_TOKEN_NO_PLANCHECK=1` |
User says "tắt nén sớm" / "turn off early compaction" → run `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/early_compact.py" tat`; "bật nén sớm" → same
file with `bat --lai` (path not found → `~/.toi-uu-token/hooks/early_compact.py`). Tell them the printed sentence; it applies from the next start.

Plus: status line (calls · context · 5h % · week % · model · effort), `/handoff`, `/token-report`, skills
`tu-duy-claude` (think first, do it once). Separate download: `kiem-an-toan-skill.zip` (scan a skill/plugin before installing).
Use sub-agents for wide searches so only the conclusion returns to the main context.

### Claude app (claude.ai, Desktop, phone)
- Upload this folder as a skill (Settings → Capabilities → Skills), or paste rules 1–9 and 11 into a Project's
  instructions (template: `BAT_DAU_5_PHUT.md` in the package).
- Use Projects for stable reference files; start a new chat per task; ask for a handoff summary before a long chat
  passes ~40 messages and paste it into a new chat.
- Paste extracts, not whole files; for spreadsheets ask for code (analysis tool) instead of reading rows.

## Handoff note template (≤10 lines)

```
# HANDOFF <date time>
Goal: <one line>
Done: <what is finished, with key numbers>
State: <files changed / branch / what is running>
Next: <the exact next step>
Watch out: <one trap, if any>
Resume with: "tiếp" / "continue" (plugin reloads HANDOFF.md after /clear); without the plugin: "Read HANDOFF.md and continue from Next."
```
