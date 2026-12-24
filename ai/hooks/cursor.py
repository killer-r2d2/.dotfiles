#!/usr/bin/python3 -I
"""Translate Cursor lifecycle and shell events without recording shell input."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base))
from workflow import hook


def cursor(event):
    name = event['hook_event_name']
    roots = event.get('workspace_roots') or []
    cwd = event.get('cwd') or (roots[0] if len(roots) == 1 else None)
    if name == 'sessionStart':
        context = (base / 'AGENTS.md').read_text(encoding='utf-8')
        if cwd:
            result = hook({'hook_event_name': 'SessionStart', 'cwd': cwd})
            note = result.get('hookSpecificOutput', {}).get('additionalContext')
            if note:
                context += '\n' + note
        return {'additional_context': context}
    if name == 'beforeShellExecution':
        if not isinstance(event.get('command'), str):
            return {'permission': 'deny', 'user_message': 'Missing shell command.'}
        result = hook({'hook_event_name': 'PreToolUse', 'cwd': cwd,
                       'tool_input': {'command': event['command']}})
        reason = result.get('hookSpecificOutput', {}).get('permissionDecisionReason')
        if reason:
            return {'permission': 'deny', 'user_message': reason, 'agent_message': reason}
        return {'permission': 'allow'}
    if name == 'postToolUse' and cwd and event.get('tool_name') in ('Write', 'Edit', 'ApplyPatch'):
        result = hook({'hook_event_name': 'PostToolUse', 'cwd': cwd})
        return {'additional_context': result.get('hookSpecificOutput', {}).get('additionalContext', '')}
    return {}


print(json.dumps(cursor(json.load(sys.stdin))))
