---
name: kiem-an-toan
description: Safety-check a skill, plugin, MCP server, npm/pip package or copied code BEFORE installing it. Use whenever the user is about to run `claude plugin install`, `npx <unknown package>`, `npm install`, `pip install`, add an MCP server, or copy a skill/agent/hook from the internet — or says "cài skill", "cài plugin", "có an toàn không", "is this safe", "check before install". Read-only scanner; never runs the package.
---

# Safety check before installing (kiem-an-toan)

Public skills and plugins can carry hidden commands: hooks that run on every session start, `curl … | sh`,
code that reads `~/.ssh` or API keys, invisible characters that smuggle instructions into the model.
New users install things the moment a post says "best skill ever". Check first — it takes 2 minutes.

## 4 steps
1. **Fetch WITHOUT running, at the exact version you will pin.** npm → `npm pack <pkg>@<version> --ignore-scripts`
   in a temp folder, then `tar -xzf`; GitHub → download/clone into a temp folder, run nothing; an already-added
   plugin marketplace → read `~/.claude/plugins/marketplaces/<market>/plugins/<name>` directly.
   Has dependencies → scan the whole tree.
2. **Scan:** `python3 "<this skill's folder>/scan.py" <folder> --name "<name> <version>"`
   (outside the plugin: `python3 <this skill folder>/scan.py …`). Exit 0 🟢 clean · 1 🟡 yellow · 2 🔴 red.
3. **Read by hand:** every red and yellow line in place, and ALL auto-run files in full (`hooks.json`,
   `.mcp.json`, `settings.json`, `scripts` in `package.json`). A red flag may be ignored only with a written
   reason why it is harmless (e.g. `sudo` appears only in an optional installer command we will never run).
4. **Log one row** in `ledger.md` (copy it to the user's own folder, e.g. `~/.claude/kiem-an-toan-ledger.md`),
   then install pinned to that version (lockfile, `--ignore-scripts`). Same item + same version already in the
   ledger → reuse the result, no rescan.

## Rules
- Prefer big, accountable sources (Anthropic's official marketplace, `github.com/anthropics/skills`, major
  vendors) and pin versions. Anything else → show the user the scan result + an A/B recommendation and let
  them decide.
- 🟢 CLEAN means "no known pattern found", NOT proof of safety. Minified/obfuscated code you cannot read → treat
  as red.
- Executable binaries (`.node`, `.dylib`, `.exe`, bundled browsers) cannot be read → skip them unless the user
  explicitly approves. `.wasm` runs in a sandbox → say what it is.
- Never run commands that need `sudo` as part of installing a skill/plugin.
- Watch the per-session cost too: an MCP server that loads ~20 tools into EVERY session is expensive even if
  safe (see toi-uu-token rule 2).
- Scanning this skill's own folder shows RED — normal: the patterns live inside the scanner.
- After editing `scan.py`, run `python3 scan.py --self-test` → must print `PASS`.

## Report to the user (plain words, ≤6 lines)
`<name> <version> — 🟢/🟡/🔴` · what runs automatically (if anything) · network hosts · what you read by hand ·
recommendation **A install pinned / B skip** with one reason.
