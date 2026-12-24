#!/usr/bin/python3 -I
"""Run real commits with temporary homes. No project scripts are executed."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

src = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--git', type=Path, default=Path(shutil.which('git')))
parser.add_argument('--dispatcher', type=Path, help='Optional trusted copy of Husky 9 dispatcher h')
args = parser.parse_args()
with tempfile.TemporaryDirectory(prefix='husky test ', dir='/private/tmp') as tmp:
    home = Path(tmp)
    repo = home / 'client'
    repo.mkdir()
    env = dict(HOME=tmp, PATH='/usr/bin:/bin', GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='Test',
               GIT_AUTHOR_EMAIL='test@example.invalid', GIT_COMMITTER_NAME='Test',
               GIT_COMMITTER_EMAIL='test@example.invalid')

    def run(*cmd, ok=True, extra=None):
        result = subprocess.run(cmd, cwd=repo, env={**env, **(extra or {})},
                                text=True, capture_output=True, timeout=20)
        if ok is not None:
            assert (result.returncode == 0) == ok, (cmd, result.stderr, result.stdout)
        return result.stdout + result.stderr

    def git(*cmd, **kwargs):
        extra = kwargs.pop('extra', {})
        if 'TEST_GIT_DYLD' in os.environ:
            extra['DYLD_LIBRARY_PATH'] = os.environ['TEST_GIT_DYLD']
        return run(args.git.resolve(), *cmd, extra=extra, **kwargs)

    def install(*cmd, **kwargs):
        return run('/usr/bin/python3', '-I', src / 'install.py', *cmd, **kwargs)

    ai = home / '.config/ai'
    ai.mkdir(parents=True)
    shutil.copy2(src.parent / 'workflow.py', ai / 'workflow.py')
    (ai / 'git-hooks').mkdir()
    shutil.copy2(src.parent / 'git-hooks/forward', ai / 'git-hooks/forward')
    shutil.copy2(src.parent / 'git-hooks/passthrough', ai / 'git-hooks/reference-transaction')
    init = home / '.config/husky/init.sh'
    init.parent.mkdir()
    init.write_text('export PRIOR_INIT=1\n')
    config = home / '.config/git/config'
    config.parent.mkdir()
    config.write_text('[core]\n hooksPath = ~/.config/ai/git-hooks\n')
    original = init.read_bytes(), config.read_bytes()
    install('--dry-run')
    assert (init.read_bytes(), config.read_bytes()) == original
    out = install()
    backup = next(Path(s.split('Sicherung: ')[1]) for s in out.splitlines() if s.startswith('Sicherung: '))
    assert 'bereits eingerichtet' in install()
    assert (ai / 'husky/missing.sh').stat().st_mode & 0o100
    print(git('--version').strip())
    git('init', '-q', '-b', 'master')
    git('config', 'core.hooksPath', '.husky/_')
    husky = repo / '.husky'
    folder = husky / '_'
    folder.mkdir(parents=True)
    if args.dispatcher:
        shutil.copyfile(args.dispatcher, folder / 'h')
    else:
        (folder / 'h').write_text('''s=.husky/${0##*/}
[ -f "$s" ] || exit 0
. "$HOME/.config/husky/init.sh"
[ "${HUSKY-}" != 0 ] || exit 0
sh -e "$s" "$@"
exit "$?"
''')
    for name in ('pre-commit', 'commit-msg'):
        path = folder / name
        path.write_text('#!/bin/sh\n. "$(dirname "$0")/h"\n')
        path.chmod(0o700)
    pre = husky / 'pre-commit'
    msg = husky / 'commit-msg'
    log = home / 'log'
    pre.write_text('test "$PRIOR_INIT" = 1\necho project >> "$HOME/log"\n')
    good = 'fix: check integration (AI-21)'

    def commit(subject=good, ok=True, **kwargs):
        return git('commit', '--allow-empty', '-m', subject, ok=ok, **kwargs)

    assert 'dedicated branch' in commit(ok=False)
    assert log.read_text() == 'project\n'
    git('switch', '-c', 'feature/AI-21-husky')
    named = 'hook list' in git('hook', '-h', ok=None)
    if named:
        assert 'ai-husky-message' in git('hook', 'list', 'commit-msg')
        assert 'Conventional' in commit('invalid', ok=False)
        assert 'Jira key' in commit('fix: wrong ticket (AI-99)', ok=False)
    else:
        assert 'Conventional' in run(ai / 'husky/missing.sh', 'commit-msg', pre, ok=False)
    commit()
    print('PASS project pre-commit and personal checks, native configured hooks:', named)
    msg.write_text('echo message >> "$HOME/log"\nexit 4\n')
    assert 'Conventional' not in commit('invalid', ok=False)
    msg.write_text('echo "bad" > "$1"\n')
    assert 'Conventional' in commit(ok=False)
    msg.write_text('echo message >> "$HOME/log"\n')
    assert 'Jira key' in commit('fix: no key', ok=False)
    commit()
    assert log.read_text().endswith('project\nmessage\n')
    pre.write_text('echo "project veto" >&2\nexit 3\n')
    assert 'project veto' in commit(ok=False)
    # Generate the test header at runtime so the repository passes its own scan.
    label = 'PRIVATE KEY'
    pre.write_text(f'echo "-----BEGIN {label}-----" > sample\ngit add -- sample\n')
    assert 'private key' in commit(ok=False)
    git('restore', '--staged', '--', 'sample')
    if named:
        pre.unlink()
        git('add', '--', 'sample')
        assert 'private key' in commit(ok=False)
        git('restore', '--staged', '--', 'sample')
    pre.write_text('exit 1\n')
    commit('skip', extra={'HUSKY': '0'})
    pre.write_text('exit 0\n')
    before = init.read_bytes()
    init.write_bytes(b"""trap 'echo existing >> "$HOME/traps"' EXIT\n""" + before)
    commit()
    assert (home / 'traps').read_text().splitlines() == ['existing', 'existing']
    init.write_bytes(before)
    git('config', 'core.hooksPath', '.other')
    commit('unrelated')
    print('PASS Git message edits, veto, changed index, HUSKY=0, unrelated hook path')
    previous = init.read_bytes()
    init.write_bytes(previous + b'# local edit\n')
    assert 'geschützt' in install('--rollback', backup, ok=False)
    init.write_bytes(previous)
    install('--rollback', backup)
    assert (init.read_bytes(), config.read_bytes()) == original
    assert not (ai / 'husky/after.sh').exists()
    print('PASS rollback and preservation of local edits')
