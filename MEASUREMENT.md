# MEASUREMENT — how much did these rules save?

> **Correction (v0.3, Dec 2026).** Earlier versions claimed "84k → 20k weighted tokens per tool call (−76%)".
> An independent re-check found that the July baseline came from Claude Code's `/stats` cache, which counts usage
> once per transcript line instead of once per API message, so it is inflated about 2× (on the one day both sources
> cover, 15 Jul: the same 12 tool calls, but 20,241 vs 10,070 input+output tokens). That claim is **withdrawn**.
> Below are only numbers measured the same way at both ends.

Subject: one heavy Claude Code user (thousands of API calls per week, several projects, Opus and Sonnet models).
Source: local transcripts and the ledger kept by `tools/token_report.py`, de-duplicated by message id.
Weighted tokens (W) = input ×1 · output ×5 · cache write ×1.25 · cache read ×0.1 — a rough proxy for usage-limit
burn on **one** model. It is not dollars, and it is not comparable across models.

## Result (re-computed independently)

| Scope | 14 Sep – 14 Oct 2026 | 3 – 9 Dec 2026 | Change |
|---|---|---|---|
| Whole machine, W per tool call | 21.9k | 15.3k | **−30%** |
| Whole machine, W per API call | 22.7k | 13.9k | −39% |
| Same project only (same kind of work, mostly the same model), W per tool call | 21.8k | 21.0k | **−4%** |

## What this means
- The honest sentence: *on one heavy user's machine, weighted tokens per tool call fell about 30% (21.9k → 15.3k,
  same method); part of that is from switching model and kind of work, not only from the rules.*
- Most of the drop came from **different work** (a new, cheaper project became 56% of tokens) and a **cheaper model**
  (Sonnet ≈ 10.9k vs Opus ≈ 18.6k per tool call). Within the same project the change is small (−4%).
- So we do **not** promise a percentage. What the package reliably does is stop the big, avoidable wastes —
  reading a whole 200KB log, a 300-call session that re-sends everything each turn, resuming a cold session,
  an endless wait-loop — and show you the account's 5-hour window so you stop guessing why the limit ran out.

## Known holes
- One user, not a controlled experiment. Work and models changed between periods.
- Transcripts before mid-September were deleted by Claude Code's default 30-day cleanup, so the true "before rules"
  period cannot be re-measured with the same method.
- W ignores price differences between models.

## Measure it on your own machine
```
python3 tools/token_report.py --weeks 8
```
Compare your oldest week with the last 7 days, same method. Run it at least every 25 days (or set
`"cleanupPeriodDays": 365` in `~/.claude/settings.json`) so the ledger keeps history Claude Code would delete.
