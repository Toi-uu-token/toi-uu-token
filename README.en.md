# toi-uu-token — make your Claude usage limit last longer

Free Claude Code plugin + skills for people on a paid Claude plan (Pro and up; not for free accounts): (1) new to
Claude Code and (2) people who keep hitting the 5-hour or weekly limit. Hooks run outside the model (0 tokens). We promise no percentage; measure your own with `/toi-uu-token:token-report`
(why: `MEASUREMENT.md`).

**Know this first:** the limit is per *account*, per 5-hour window plus a weekly cap. A new chat gives you no extra
budget. Every turn re-sends the whole conversation, so long sessions get more expensive per turn.

Install (Claude Code):
```
/plugin marketplace add Toi-uu-token/toi-uu-token
/plugin install toi-uu-token@toi-uu-token
```
Restart Claude Code.

- **Hooks**, each with its own `TOI_UU_TOKEN_NO_…=1` switch, or `TOI_UU_TOKEN_OFF=1` for all:
  - big-read guard
  - handoff nudge at 40 calls / 185k context (Claude saves the note and keeps going; it never asks you to `/clear`)
  - cold-session warning (back after >1 hour in a long chat: the only time the plugin suggests `/clear`)
  - 5-hour window report at session start
  - early auto-compaction: sets `"autoCompactWindow": 233000` in `~/.claude/settings.json`, so a long chat compacts at about 200k tokens instead of about 370k on 1M-window models. Skipped if you already set or disabled auto-compaction. A compaction can take up to about a minute, costs tokens and may drop small details; Anthropic recommends the default. Switch: `TOI_UU_TOKEN_NO_EARLYCOMPACT=1`. With `/plugin` installs it turns on when you run `/toi-uu-token:bat-dau`; after `/plugin uninstall`, delete that key
  - save-before-compact
  - endless wait-loop guard
  - "🧭 My understanding" nudge
  - plan check (warn-only)
  - effort nudge (light message at xhigh/max effort → suggest `/effort high`)
  - delegate nudge (5th file edit → hand clear mechanical work to the cheap `tho` agent)
- **Status line:** `calls · ctx · 5h % · wk % · model · effort`. Messages shown to you are Vietnamese by default — set `TOI_UU_TOKEN_LANG=en` for English. **Commands:** `/handoff`, `/toi-uu-token:token-report`.
- **Skills:**
  - `toi-uu-token` (12 rules)
  - `tu-duy-claude` (think first, do it once)
  - `dung-doi-ai` + agents `tho` / `kiem-tra`
- **Claude app** (no code): upload `dist/toi-uu-token-skill.zip` and `dist/tu-duy-claude-skill.zip` as skills.
  Paste-in Project template: `BAT_DAU_5_PHUT.md` (Vietnamese).

Measured honestly on one heavy user: about −30% weighted tokens per tool call (21.9k → 15.3k, same method), partly
from changing model and work. An earlier "−76%" claim was wrong and is withdrawn.

Python 3.9+, stdlib only, no network. MIT. Tests: `python3 tests/test_hooks.py`. Free; if it helps, see the
"Ủng hộ" (support) section of `README.md`.
