"""Exercise actual Git commits and the adapter protocols without touching user configs."""
import json
from pathlib import Path
import subprocess
import tempfile

source = Path(__file__).resolve().parents[1]

with tempfile.TemporaryDirectory(prefix='ai test ', dir='/private/tmp') as tmp:
    home = Path(tmp)
    live = home / '.config/ai'
    dot = home / '.dotfiles/ai'
    repo = home / 'project'
    repo.mkdir()
    env = dict(HOME=tmp, PATH='/usr/bin:/bin', GIT_CONFIG_NOSYSTEM='1',
               GIT_AUTHOR_NAME='Test', GIT_AUTHOR_EMAIL='test@example.invalid',
               GIT_COMMITTER_NAME='Test', GIT_COMMITTER_EMAIL='test@example.invalid')

    def run(*cmd, cwd=repo, ok=True, data=None):
        p = subprocess.run(cmd, cwd=cwd, env=env, input=data, capture_output=True, text=True)
        assert (p.returncode == 0) == ok, (cmd, p.returncode, p.stdout, p.stderr)
        return p.stdout if ok else p.stderr

    def git(*args, **kwargs):
        return run('/usr/bin/git', *args, **kwargs).strip()

    def install(*args, **kwargs):
        return run(source / 'Installieren.command', *args, cwd=home, **kwargs)

    def event(agent, name, **kwargs):
        data = dict(hook_event_name=name, cwd=str(repo), **kwargs)
        return json.loads(run(live / 'hooks' / (agent + '.py'), data=json.dumps(data)))

    def script(path, body):
        path.write_text('#!/bin/sh\n' + body + '\n')
        path.chmod(0o700)

    files = {
        '.claude/CLAUDE.md': 'Personal preferences\n',
        '.claude/settings.json': '{"permissions":{"allow":["Read"]},"hooks":{"Stop":[{"hooks":[{"type":"command","command":"true"}]}]}}',
        '.cursor/hooks.json': '{"version":1,"hooks":{"afterFileEdit":[{"command":"true"}]}}',
        '.codex/hooks.json': '{"hooks":{"PreToolUse":[{"hooks":[{"type":"command","command":"~/.codex/hooks/workflow.py hook"}]}]}}',
        '.config/git/config': '[init]\n defaultBranch = main\n',
    }
    for rel, content in files.items():
        path = home / rel
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content)
    assert 'Vorschau' in install('--dry-run') and not live.exists()
    assert 'Installiert' in install()
    assert 'aktuell' in install()
    assert 'aktuell' in run(dot / 'install.sh')
    assert (home / '.codex/AGENTS.md').read_bytes() == (live / 'AGENTS.md').read_bytes()
    memory = home / '.claude/CLAUDE.md'
    rules = home / '.claude/rules/ai-workflow.md'
    assert memory.read_text() == files['.claude/CLAUDE.md']
    assert rules.read_text() == '@~/.config/ai/AGENTS.md\n'
    claude = json.loads((home / '.claude/settings.json').read_text())
    assert len(claude['hooks']['Stop']) == 2 and claude['permissions'] == {'allow': ['Read']}
    assert len(json.loads((home / '.codex/hooks.json').read_text())['hooks']['PreToolUse']) == 1
    assert 'afterFileEdit' in json.loads((home / '.cursor/hooks.json').read_text())['hooks']
    print('PASS preview, installation, merged settings, idempotence, legacy Codex registration')

    git('init', '-q', '-b', 'main')
    assert git('config', '--path', '--get', 'core.hooksPath') == str(live / 'git-hooks')
    path = repo / 'test file'
    path.write_text('clean\n')
    git('add', '--', path.name)
    assert 'dedicated branch' in git('commit', '-m', 'fix: on main', ok=False)
    git('switch', '-c', 'codex/ABC-42-check')
    good = 'fix: exercise hooks (ABC-42)'
    for agent in ['codex', 'claude']:
        result = event(agent, 'PreToolUse', tool_name='Bash', tool_input={'command': 'git commit -m bad'})
        assert result['hookSpecificOutput']['permissionDecision'] == 'deny'
        assert event(agent, 'PreToolUse', tool_name='Bash', tool_input={'command': 'git status'}) == {}
        assert 'additionalContext' in event(agent, 'PostToolUse', tool_name='Edit')['hookSpecificOutput']
    assert event('cursor', 'beforeShellExecution', command='git commit -m bad')['permission'] == 'deny'
    assert event('cursor', 'beforeShellExecution', command='git status')['permission'] == 'allow'
    assert event('cursor', 'sessionStart')['additional_context'] == (live / 'AGENTS.md').read_text()
    assert 'additional_context' in event('cursor', 'postToolUse', tool_name='Write')
    print('PASS Codex, Cursor and Claude Code event fixtures')

    hooks = repo / '.git/hooks'
    script(hooks / 'pre-commit', 'echo ran >> "$HOME/log"; exit 1')
    git('commit', '-m', good, ok=False)
    assert (home / 'log').read_text() == 'ran\n'
    script(hooks / 'pre-commit', 'echo ran >> "$HOME/log"')
    script(hooks / 'commit-msg', 'test -f "$1" || exit 1; echo message >> "$HOME/log"')
    script(hooks / 'post-commit', 'echo post >> "$HOME/log"')
    assert 'Conventional' in git('commit', '-m', 'bad', ok=False)
    assert 'Jira key' in git('commit', '-m', 'fix: wrong key (ABC-41)', ok=False)
    assert 'Co-Authored-By' in git('commit', '-m', good, '-m', 'Co-Authored-By: example', ok=False)
    path.write_text('bad whitespace  \n')
    git('add', '--', path.name)
    git('commit', '-m', good, ok=False)
    # Generate the test header at runtime so the repository passes its own scan.
    label = 'PRIVATE KEY'
    path.write_text(f'-----BEGIN {label}-----\n')
    git('add', '--', path.name)
    assert 'private key' in git('commit', '-m', good, ok=False)
    path.write_text('clean\n')
    git('add', '--', path.name)
    git('commit', '-m', good)
    assert (home / 'log').read_text().endswith('ran\nmessage\npost\n')
    assert git('log', '-1', '--format=%s') == good
    wt = home / 'linked'
    git('worktree', 'add', '-b', 'codex/ABC-42-linked', str(wt), 'HEAD')
    git('commit', '--allow-empty', '-m', good, cwd=wt)
    assert (home / 'log').read_text().endswith('ran\nmessage\npost\n')
    git('config', '--local', 'core.hooksPath', '.husky')
    (repo / '.husky').mkdir()
    script(repo / '.husky/pre-commit', 'echo husky >> "$HOME/log"; exit 1')
    git('commit', '--allow-empty', '-m', good, ok=False)
    assert (home / 'log').read_text().endswith('husky\n')
    print('PASS real Git hooks, local veto and forwarding, ticket, secret, whitespace, merge of settings, linked worktree, Husky priority')

    orig = rules.read_bytes()
    rules.write_text('user edits\n')
    assert 'geändert' in install('--rollback', ok=False)
    assert (live / 'workflow.py').exists()
    rules.write_bytes(orig)
    assert 'Rücknahme' in install('--rollback')
    assert not (live / 'workflow.py').exists()
    for name, content in files.items():
        assert (home / name).read_text() == content
    assert not rules.exists()

    target = home / '.dotfiles/CLAUDE.md'
    memory.rename(target)
    memory.symlink_to('../.dotfiles/CLAUDE.md')
    original = target.read_bytes()
    assert 'Vorschau' in install('--dry-run') and not rules.exists()
    assert 'Installiert' in install()
    assert memory.is_symlink() and target.read_bytes() == original
    assert rules.read_bytes() == orig and 'aktuell' in install()
    assert 'PreToolUse' in json.loads((home / '.claude/settings.json').read_text())['hooks']
    install('--rollback')
    assert memory.is_symlink() and target.read_bytes() == original and not rules.exists()
    print('PASS linked CLAUDE.md, separate rule, idempotence and rollback')

    settings = home / '.claude/settings.json'
    linked = home / '.dotfiles/claude-settings.json'
    settings.rename(linked)
    settings.symlink_to(linked)
    assert 'verlinkt' in install()
    fragment = live / 'claude-hooks.json'
    assert set(json.loads(fragment.read_text())) == {'hooks'}
    assert 'PreToolUse' in json.loads(fragment.read_text())['hooks']
    assert settings.is_symlink() and linked.read_text() == files['.claude/settings.json']
    assert 'aktuell' in install()
    install('--rollback')
    assert settings.is_symlink() and not fragment.exists()
    assert linked.read_text() == files['.claude/settings.json']
    rules.symlink_to(target)
    assert 'Symlink' in install(ok=False) and not (live / 'workflow.py').exists()
    assert target.read_bytes() == original
    rules.unlink()
    print('PASS linked settings, safe hook fragment and protected rule destination')

    (home / '.gitconfig').write_text('[core]\n hooksPath = custom-hooks\n')
    assert 'eigener core.hooksPath' in install()
    assert (home / '.config/git/config').read_text() == files['.config/git/config']
    install('--rollback')
    (home / '.codex/AGENTS.md').write_text('custom rules\n')
    assert 'Anpassung' in install(ok=False)
    assert not (live / 'workflow.py').exists()
    print('PASS rollback, overwrite protection, pre-existing global hooks path')
