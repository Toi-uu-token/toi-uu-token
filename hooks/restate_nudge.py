#!/usr/bin/env python3
"""toi-uu-token: on a lengthy prompt, ask the model to restate its understanding first (UserPromptSubmit). Never blocks.

Short replies ("ok", "A", "continue"), slash commands and pasted blocks add nothing (0 tokens).
Disable: TOI_UU_TOKEN_OFF=1 or TOI_UU_TOKEN_NO_RESTATE=1. Tune: TOI_UU_TOKEN_RESTATE_CHARS (default 150).
"""
import json, os, re, sys

MIN = int(os.environ.get('TOI_UU_TOKEN_RESTATE_CHARS', 150))
MSG = ("[toi-uu-token] If this message is a new task or a changed request, start your reply with a "
       "'🧭 Tôi hiểu:' block of ≤4 bullets in the user's language (translate the heading too, e.g. English '🧭 My understanding:'): what they want · a concrete example "
       "of the output · what you will NOT do · anything ambiguous + the default you'll use. If ambiguity touches "
       "the goal or a definition, ask one question instead of assuming. Skip this for plain questions or A/B answers.")


def main():
    if os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_RESTATE') == '1':
        return
    try:
        d = json.load(sys.stdin)
    except Exception:
        return
    p = (d.get('prompt') or '').strip()
    if len(p) < MIN or p.startswith(('/', '<', '!')) or '<task-notification' in p[:200]:
        return
    own = re.sub(r'<pasted_content.*?</pasted_content>', '', p, flags=re.S)
    if len(own.strip()) < MIN:
        return
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': MSG}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
