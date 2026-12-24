#!/usr/bin/python3 -I
"""Claude Code uses the same nested permission and context responses as Codex."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workflow import hook

request = json.load(sys.stdin)
if request.get('hook_event_name') == 'PreToolUse' and request.get('tool_name') != 'Bash':
    print('{}')
else:
    print(json.dumps(hook(request)))
