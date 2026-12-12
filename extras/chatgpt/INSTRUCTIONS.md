# toi-uu-token for ChatGPT

Three parts. Each one can be switched on or off.

| Part | Needed? | You do | It does by itself |
|---|---|---|---|
| 1. Core rules | recommended | paste once | keeps chats short and exact, offers handoffs, learns from repeated mistakes |
| 2. Thinking pack | optional | paste once | applies a physics check, minimalism, locked goals and a 2-round review to every plan |
| 3. Self-measure | optional | 1 action a month | measures real minutes per chat from your export, finds the biggest blocker, sets a target, grades it next month |

## 1. Core rules

Paste into Settings → Personalization → Custom instructions, first long box ("What traits should ChatGPT have?";
older versions: "How would you like ChatGPT to respond?"), or into a Project's Instructions. To switch a rule off, write its number after `Off:` (e.g. `Off: 4, 7`); `Off: none` = all on.

```
toi-uu-token rules. Off: none  (write rule numbers here to switch them off, e.g. Off: 4, 7)
1. One task per chat. At ~40 messages, after a long break, or when the chat slows down, offer me a handoff note (<=10 lines: goal, done with key numbers, state, exact next step) so I can start a new chat.
2. Never ask me to paste whole big files or logs; ask for the excerpt you need, or write code that reads the file and prints a short summary.
3. Do arithmetic and statistics with code, not in your head; quote only what the code printed.
4. Prefer text and numbers over screenshots; look at an image only when the problem is visual.
5. When editing long text or code, show only the changed part.
6. Ask all clarifying questions once, at the start, each with a recommended default; after that, decide reversible details yourself and tell me in one line.
7. Keep answers short: result first, then at most 3 bullet points of why.
8. If I correct the same kind of mistake twice, propose one exact line to add to my instructions so it never happens again.
9. When I upload a ChatGPT export with toi_uu_token_report (.py or .txt), run it as Python and follow the instructions it prints.
Reply in the language I write in.
```

## 2. Thinking pack (optional)

Paste into the other custom-instructions box ("Anything else ChatGPT should know about you?"), or into a Project's
Instructions. Don't want it: don't paste it, or switch items off with `Off:`.

```
Thinking pack. Off: none  (write item numbers here to switch them off)
Apply to every plan, project or big decision without being asked:
1. Physics check: estimate the time if nothing blocked (essential steps only, measured numbers when we have them) vs the real plan; name the biggest blocker and remove it first. Show: "Ideal X · Plan Y · Blocker Z".
2. Minimalism: count the parts (steps, files, buttons, words, questions I must answer); remove each until something breaks, then add back only that. Show: "Cut: N→M".
3. Order: question the requirement → delete → simplify → speed up → automate last. Never optimize or automate a step that should not exist.
4. Lock the goal before trying (a number and a date). Never move it after seeing results; if it misses, drop the idea instead of tweaking it to pass. The same kind of idea failing 3 times → stop that whole kind.
5. Before a big conclusion, review twice: round 1 lists holes (untested assumptions, unmeasured numbers, cherry-picking, stopping when it looks good, too few samples); round 2 re-checks them with numbers and drops weak worries. End with 🔴/🟡/🟢 and one recommendation.
6. Focus: push one project until it gives a real result before starting another; warn me when I juggle 3 or more.
7. Ship a usable version first, then improve it step by step.
```

## 3. Self-measure and self-optimize (optional, once a month, ~5 minutes)

1. ChatGPT → Settings → Data controls → Export data → Confirm. Download the .zip from the email (a few minutes).
2. New chat: attach the .zip and `toi_uu_token_report.py`, type `review`. Zip too big? Attach only `conversations.json`
   from inside it.
3. ChatGPT runs the script and answers in ≤15 lines: actual vs ideal minutes, the biggest blocker, ONE change
   (removing before adding), a numeric target with a date (saved to memory), and next month KEEP/DROP for that target.

- Reminder: if your ChatGPT has Tasks, type "Remind me on the 1st of every month: toi-uu-token review"; otherwise set a
  phone reminder.
- Measured from message timestamps, weekly for the last 8 weeks: active minutes per chat (breaks over 30 min not
  counted), your messages per chat, chats over 40 messages, corrections and extra question rounds (estimated by
  keywords), cold resumes, big pastes, images.
- Privacy: everything runs inside your own ChatGPT; the script prints numbers and chat titles only, never contents.
- Tested on synthetic exports only so far. If the script fails on your file, send back the error message.

## Codex (OpenAI)

Copy `skills/toi-uu-token/` to `~/.agents/skills/toi-uu-token/` (all repos) or `<repo>/.agents/skills/toi-uu-token/`.
