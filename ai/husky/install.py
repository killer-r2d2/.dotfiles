#!/usr/bin/python3 -I
"""Install just the Husky integration. Never open a customer repository."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

HOME = Path.home().resolve()
SOURCE = Path(__file__).resolve().parent
DOT = HOME / '.dotfiles/ai/husky'
LIVE = HOME / '.config/ai/husky'
XDG = Path(os.environ.get('XDG_CONFIG_HOME') or HOME / '.config')
STATE = HOME / '.local/state/ai-workflow/husky'
INIT = XDG / 'husky/init.sh'
CONFIG = XDG / 'git/config'
FORWARDS = {root.parent / 'git-hooks/forward' for root in (DOT, LIVE)}
OLD_FORWARD = '408b50a5dc1b233559a6cb23e86a898542fa1b4a6ef877fdd13e5861591648b5'
FILES = ('install.py', 'after.sh', 'missing.sh', 'test.py', 'README.md')
BLOCKS = {
    INIT: b'''# >>> ai-workflow Husky
if [ -r "$HOME/.config/ai/husky/after.sh" ]; then
    . "$HOME/.config/ai/husky/after.sh"
fi
# <<< ai-workflow Husky
''',
    CONFIG: b'''# >>> ai-workflow Husky
[hook "ai-husky-index"]
    event = pre-commit
    command = ~/.config/ai/husky/missing.sh pre-commit
[hook "ai-husky-message"]
    event = commit-msg
    command = ~/.config/ai/husky/missing.sh commit-msg
# <<< ai-workflow Husky
''',
}


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def read(path):
    if not path.is_absolute() or path.is_symlink() or not path.parent.resolve().is_relative_to(HOME):
        raise ValueError(f'Zielpfad prüfen: {path}')
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
        raise ValueError(f'Keine eigene reguläre Datei: {path}')
    return path.read_bytes()


def write(path, before, after):
    # Append to existing user files without replacing their mode or metadata.
    path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    if read(path) != before:
        raise ValueError(f'Zwischenzeitlich geändert: {path}')
    if after is None:
        path.unlink()
        return
    if path in FORWARDS and before is not None:
        with tempfile.TemporaryDirectory(dir=path.parent) as directory:
            replacement = Path(directory) / 'forward'
            replacement.write_bytes(after)
            replacement.chmod(stat.S_IMODE(path.stat().st_mode))
            os.replace(replacement, path)
        return
    if before is None:
        with path.open('xb') as f:
            f.write(after)
        if path.name in ('missing.sh', 'install.py', 'test.py'):
            path.chmod(0o700)
        return
    with path.open('r+b') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        if f.read() != before:
            raise ValueError(f'Zwischenzeitlich geändert: {path}')
        if after.startswith(before):
            f.write(after[len(before):])
        elif before.startswith(after):
            f.truncate(len(after))
        else:
            raise ValueError(f'Unbekannter Inhalt: {path}')
        f.flush()
        os.fsync(f.fileno())


def prepare():
    if not os.access(LIVE.parent / 'workflow.py', os.X_OK):
        raise ValueError('Zuerst den gemeinsamen Workflow installieren.')
    changes = {}
    # Upgrade only the known original dispatcher, preserving any custom hooks.
    forward = (SOURCE.parent / 'git-hooks/forward').read_bytes()
    for path in sorted(FORWARDS):
        before = read(path)
        if before != forward and digest(before) == OLD_FORWARD:
            changes[path] = (before, forward)
    for name in FILES:
        src = SOURCE / name
        if src.is_symlink() or not src.is_file():
            raise ValueError(f'Paketdatei fehlt: {name}')
        data = src.read_bytes()
        for target in [DOT / name] + ([LIVE / name] if name.endswith('.sh') else []):
            before = read(target)
            if before is None:
                changes[target] = (None, data)
            elif before != data:
                raise ValueError(f'Abweichende Datei geschützt: {target}')
    for path, block in BLOCKS.items():
        before = read(path)
        raw = before or b''
        if raw.count(block) == 1:
            continue
        if b'ai-workflow Husky' in raw or b'ai-husky-' in raw or b'/ai/husky/' in raw:
            raise ValueError(f'Vorhandene Integration prüfen: {path}')
        changes[path] = (before, raw + (b'\n' if raw else b'') + block)
    return changes


def backup(changes):
    if STATE.is_symlink() or not STATE.resolve().is_relative_to(HOME):
        raise ValueError('Unsicherer Sicherungspfad.')
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='backup-', dir=STATE))
    entries = {}
    for number, (path, (before, after)) in enumerate(changes.items()):
        if before is not None:
            (folder / str(number)).write_bytes(before)
        entries[str(path)] = [digest(before), digest(after)]
    (folder / 'manifest.json').write_text(json.dumps(entries))
    print('Sicherung:', folder)
    return folder


def undo(folder):
    if folder.resolve().parent != STATE or folder.is_symlink():
        raise ValueError('Unbekannter Sicherungsordner.')
    allowed = FORWARDS | set(BLOCKS) | {root / name for root in (DOT, LIVE) for name in FILES}
    entries = json.loads((folder / 'manifest.json').read_bytes())
    changes = {}
    for number, (name, (old, new)) in enumerate(entries.items()):
        path = Path(name)
        if path not in allowed:
            raise ValueError(f'Unbekanntes Ziel: {path}')
        data = read(path)
        original = (folder / str(number)).read_bytes() if old else None
        if digest(data) != new or digest(original) != old:
            raise ValueError(f'Änderungen geschützt: {path}')
        changes[path] = (data, original)
    return dict(reversed(list(changes.items())))


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--rollback', type=Path)
    args = parser.parse_args()
    changes = undo(args.rollback) if args.rollback else prepare()
    if not changes:
        print('Husky-Integration bereits eingerichtet.')
        return
    for path in changes:
        print(path)
    if args.dry_run:
        return
    if not args.rollback:
        backup(changes)
    done = []
    try:
        for path, (before, after) in changes.items():
            write(path, before, after)
            done.append(path)
            if read(path) != after:
                raise ValueError(f'Prüfung fehlgeschlagen: {path}')
    except BaseException:
        for path in reversed(done):
            before, after = changes[path]
            if read(path) == after:
                write(path, after, before)
        raise
    print('Rücknahme abgeschlossen.' if args.rollback else 'Husky-Integration eingerichtet.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
