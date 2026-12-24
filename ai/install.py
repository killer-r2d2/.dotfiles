"""Install the shared local workflow without evaluating project configuration."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent
HOME = Path.home().resolve()
DOT = HOME / '.dotfiles/ai'
LIVE = HOME / '.config/ai'
STATE = HOME / '.local/state/ai-workflow'
LEGACY = {
    'AGENTS.md': {'b1a8e943a144f2fe11b8a17a6ae592ee2a182f20bf1d0df322fabc66cde828da',
                  '276c501f337d17e363191bd5de00550f0b1cbb666f31d78270f9c82843e9ab76'},
    'workflow.py': {'1226fce993a4802f926cf422c634b4af4250872f13f81530b2fd08781e4d6f1b',
                    '08be34e46765bff96e278bdbbae7cd8528175e8441329952f745137cbbc94bc0'},
}
RUNTIME = ['AGENTS.md', 'workflow.py', 'hooks/codex.py', 'hooks/claude.py', 'hooks/cursor.py',
           'git-hooks/pre-commit', 'git-hooks/commit-msg', 'git-hooks/forward', 'git-hooks/passthrough']
PACKAGE = RUNTIME + ['install.py', 'install.sh', 'Installieren.command', 'README.md',
                     'tests/workflow_test.py', 'tests/integration.py']
# Local core.hooksPath settings such as Husky take precedence over the global path.
FORWARD = ('applypatch-msg pre-applypatch post-applypatch pre-merge-commit prepare-commit-msg '
           'post-commit pre-rebase post-checkout post-merge pre-push pre-auto-gc post-rewrite '
           'sendemail-validate post-index-change reference-transaction pre-receive update '
           'post-receive post-update p4-changelist p4-prepare-changelist p4-post-changelist '
           'p4-pre-submit pre-auto-maintenance').split()
changes = {}


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def current(path):
    if not path.is_absolute() or path.is_symlink() or not path.parent.resolve().is_relative_to(HOME):
        raise ValueError(f'Unsicherer Zielpfad oder Symlink: {path}')
    try:
        info = path.stat()
    except FileNotFoundError:
        return None, None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
        raise ValueError(f'Ungeeignete Zieldatei: {path}')
    return path.read_bytes(), stat.S_IMODE(info.st_mode)


def plan(path, data, mode=0o600, *, managed=False):
    old, perm = current(path)
    if managed and old is not None and old != data:
        if digest(old) != installed.get(str(path)):
            raise ValueError(f'Eigene Änderungen geschützt: {path}')
    if old != data or (managed and perm != mode):
        changes[path] = (old, perm, data, mode if managed or perm is None else perm)


def read_text(path):
    return (current(path)[0] or b'').decode('utf-8')


def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('Doppelte JSON-Schlüssel. Bestehende Datei bleibt unverändert.')
    return dict(pairs)


def configure_agent(agent, path, inline='', *, fragment=False):
    raw = '' if fragment else read_text(path)
    settings = json.loads(raw or '{}', object_pairs_hook=unique_keys)
    original = json.dumps(settings)
    hooks = settings.setdefault('hooks', {})
    command = shlex.quote(str(LIVE / 'hooks' / (agent + '.py')))
    if agent == 'cursor':
        if settings.setdefault('version', 1) != 1:
            raise ValueError('Unbekanntes Cursor-Hook-Format.')
        for event in ('sessionStart', 'beforeShellExecution', 'postToolUse'):
            entries = hooks.setdefault(event, [])
            if not any(item.get('command') == command for item in entries):
                entry = {'command': command}
                if event == 'postToolUse':
                    entry['matcher'] = '^(Write|Edit|ApplyPatch)$'
                entries.append(entry)
    else:
        if agent == 'claude' and not fragment:
            settings.setdefault('attribution', {}).setdefault('commit', '')
        for event, matcher in [('SessionStart', ''), ('PreToolUse', '^Bash$'),
                               ('PostToolUse', '^(Edit|Write|apply_patch)$'), ('Stop', '')]:
            # Keep legacy registrations and their trust decisions intact.
            if agent == 'codex' and re.search(
                    r'(?ms)^\s*\[+hooks\.' + event + r'(?:\.hooks)?\]+[^\[]*workflow\.py[\s"\x27]+hook\b', inline):
                continue
            groups = hooks.setdefault(event, [])
            commands = [h.get('command', '') for group in groups for h in group.get('hooks', [])]
            if command in commands or (agent == 'codex' and any(
                    re.search(r'\.codex/hooks/workflow\.py[\s"\x27]+hook\b', c) for c in commands)):
                continue
            group = {'hooks': [{'type': 'command', 'command': command}]}
            if matcher:
                group['matcher'] = matcher
            groups.append(group)
    if json.dumps(settings) != original:
        plan(path, (json.dumps(settings, indent=2, ensure_ascii=False) + '\n').encode(), managed=fragment)


def configure_claude(claude):
    # Keep the existing memory file and its link target out of the write plan.
    # Older successful installs already added the import to CLAUDE.md.
    legacy = claude / 'CLAUDE.md'
    rule = claude / 'rules/ai-workflow.md'
    if str(legacy) not in installed or legacy.is_symlink() or not legacy.exists():
        plan(rule, b'@~/.config/ai/AGENTS.md\n', managed=True)

    settings = claude / 'settings.json'
    if settings.is_symlink():
        fragment = LIVE / 'claude-hooks.json'
        configure_agent('claude', fragment, fragment=True)
        print(f'{settings} ist verlinkt und bleibt unverändert. '
              f'Claude-Hooks bitte aus {fragment} in die bestehenden Hooks übernehmen.')
    else:
        configure_agent('claude', settings)


def configure_git():
    if os.environ.get('GIT_CONFIG_GLOBAL'):
        print('Eigene GIT_CONFIG_GLOBAL aktiv. Globale Git-Einstellungen bleiben erhalten.')
        return
    proc = subprocess.run(['/usr/bin/git', 'config', '--path', '--get', 'core.hooksPath'],
                          cwd=HOME, stdout=subprocess.PIPE, text=True)
    if proc.returncode == 0:
        if Path(proc.stdout.rstrip('\n')) != LIVE / 'git-hooks':
            print('Ein eigener core.hooksPath bleibt aktiv. Die zentralen Git-Hooks werden dort nicht eingebunden.')
        return
    if proc.returncode != 1:
        raise ValueError('Git-Konfiguration konnte nicht geprüft werden.')
    config = Path(os.environ.get('XDG_CONFIG_HOME') or HOME / '.config') / 'git/config'
    raw = read_text(config)
    plan(config, (raw + ('\n' if raw else '') +
                  '# Local AI workflow\n[core]\n\thooksPath = ~/.config/ai/git-hooks\n').encode())


def prepare():
    for rel in PACKAGE:
        src = SOURCE / rel
        if src.is_symlink() or not src.is_file():
            raise ValueError(f'Unvollständiges Paket: {rel}')
        data = src.read_bytes()
        mode = 0o700 if rel.endswith(('.sh', '.command')) or (rel in RUNTIME and rel != 'AGENTS.md') else 0o600
        if DOT != SOURCE:
            plan(DOT / rel, data, mode, managed=True)
        if rel in RUNTIME:
            plan(LIVE / rel, data, mode, managed=True)
    for name in FORWARD:
        plan(LIVE / 'git-hooks' / name, (SOURCE / 'git-hooks/passthrough').read_bytes(), 0o700, managed=True)
    codex = Path(os.environ.get('CODEX_HOME') or HOME / '.codex')
    if not codex.is_absolute():
        raise ValueError('CODEX_HOME muss absolut sein.')
    for name, dest in [('AGENTS.md', codex / 'AGENTS.md'), ('workflow.py', codex / 'hooks/workflow.py')]:
        old = current(dest)[0]
        content = (SOURCE / name).read_bytes() if name == 'AGENTS.md' else (
            b'#!/usr/bin/python3 -I\nimport os, sys\n'
            b'helper = os.path.expanduser("~/.config/ai/workflow.py")\n'
            b'os.execv(helper, [helper, *sys.argv[1:]])\n')
        if old is not None and old != content and digest(old) not in LEGACY[name] | {installed.get(str(dest))}:
            raise ValueError(f'Unbekannte lokale Anpassung. Keine Änderung an {dest}')
        plan(dest, content, 0o700 if name.endswith('.py') else 0o600)
    configure_agent('codex', codex / 'hooks.json', read_text(codex / 'config.toml'))
    configure_claude(Path(os.environ.get('CLAUDE_CONFIG_DIR') or HOME / '.claude'))
    configure_agent('cursor', HOME / '.cursor/hooks.json')
    configure_git()


def write(path, data, mode):
    if data is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        temp = Path(folder) / 'new'
        temp.write_bytes(data)
        temp.chmod(mode)
        os.replace(temp, path)


def apply():
    done = []
    try:
        for path, (old, perm, data, mode) in changes.items():
            if current(path) != (old, perm):
                raise ValueError(f'Zwischenzeitlich geändert: {path}')
            write(path, data, mode)
            done.append(path)
            if current(path) != (data, mode):
                raise ValueError(f'Schreibprüfung fehlgeschlagen: {path}')
    except BaseException:
        for path in reversed(done):
            old, perm, data, mode = changes[path]
            if current(path) == (data, mode):
                write(path, old, perm)
        raise


def save():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='backup-', dir=STATE))
    entries = {}
    for i, (path, (old, perm, data, mode)) in enumerate(changes.items()):
        if old is not None:
            (folder / str(i)).write_bytes(old)
        entries[str(path)] = [str(i), digest(old), perm, digest(data), mode]
    (folder / 'manifest.json').write_text(json.dumps(entries))
    print('Sicherung:', folder)
    return folder


def rollback(folder):
    entries = json.loads((folder / 'manifest.json').read_text())
    for name, (index, before, perm, after, mode) in entries.items():
        path = Path(name)
        data, actual = current(path)
        if digest(data) != after or actual != mode:
            raise ValueError(f'Seit der Installation geändert: {path}. Rücknahme abgebrochen.')
        old = (folder / index).read_bytes() if before else None
        if digest(old) != before:
            raise ValueError(f'Sicherung beschädigt: {path}')
        changes[path] = (data, actual, old, perm)


def main():
    global installed
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--rollback', action='store_true')
    args = parser.parse_args()
    status = STATE / 'state.json'
    state = json.loads(read_text(status) or '{"history": [], "installed": {}}')
    installed = state['installed']
    if args.rollback:
        if not state['history']:
            raise ValueError('Keine Installation zum Zurücknehmen vorhanden.')
        last = state['history'].pop()
        rollback(STATE / last['backup'])
        state['installed'] = last['previous']
    else:
        prepare()
    if not changes:
        print('Alle verwalteten Dateien sind aktuell.')
        return
    for path in changes:
        print('  ', path)
    if args.dry_run:
        print('Vorschau. Keine Änderungen.')
        return
    if not args.rollback:
        folder = save()
        state['history'].append({'backup': folder.name, 'previous': installed.copy()})
        installed.update({str(p): digest(item[2]) for p, item in changes.items()})
    plan(status, json.dumps(state).encode())
    apply()
    print('Rücknahme abgeschlossen.' if args.rollback else
          'Installiert und geprüft. In Codex unter Einstellungen → Hooks neue Hooks prüfen und freigeben.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, AttributeError, TypeError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f'Installation abgebrochen. {error}')
