#!/usr/bin/env python3
"""Claude UserPromptSubmit reminder installed by scripts/build-mode.py."""
import json
import sys

REMINDER = "powerball: Match new asks to Triggers. Continue work already in scope."
SKIP = ("<task-notification", "This session is being continued", "<command-")

try:
    prompt = json.load(sys.stdin).get("prompt", "")
except Exception:
    sys.exit(0)
if not prompt.strip() or prompt.lstrip().startswith(SKIP):
    sys.exit(0)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                         "additionalContext": REMINDER}}))
