#!/usr/bin/python3 -I
"""Shared local workflow for Codex, Cursor, Claude Code and Git. Worktree creation and dependency setup are separate steps."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess as sp
import sys

KEY = re.compile(r'\b[A-Z][A-Z0-9_]+-[1-9]\d*\b')
SUBJECT = re.compile(r'^[a-z][a-z0-9-]*(?:\([^()\n]+\))?!?: \S')
TOKEN = re.compile(rb'(?:-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|'
                   rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[\w]{50,}|'
                   rb'sk-(?:proj-|svcacct-)?[\w-]{32,}|xox[baprs]-[\w-]{20,}|'
                   rb'(?:AKIA|ASIA)[A-Z0-9]{16}|sk_live_[A-Za-z0-9]{20,})\b)')
GIT = ['/usr/bin/git', '-c', 'core.fsmonitor=false', '-c', 'core.pager=cat']
DIFF = ['diff','--no-ext-diff','--no-textconv','--no-color','--ignore-submodules=all']
SETUP_GUIDANCE = (
    'For implementation in a fresh trusted worktree, inspect project instructions and installation scripts '
    'at the verified revision before installing dependencies. Use project setup if provided. '
    'Otherwise run ~/.config/ai/workflow.py setup from the new worktree. '
    'Keep secrets and ports isolated.'
)

def git(cwd,*args,optional=False):
    result = sp.run(GIT+list(args),cwd=cwd,stdout=sp.PIPE,stderr=sp.DEVNULL,timeout=6)
    if result.returncode and not optional:
        raise ValueError('Git check failed. Inspect the repository and index.')
    return result.stdout if not result.returncode else b''

def root(cwd):
    name = git(cwd,'rev-parse','--show-toplevel',optional=True).rstrip(b'\n')
    return Path(os.fsdecode(name)).resolve() if name else None

def linked(d):
    return (d/'.git').is_file() and git(d,'rev-parse','--absolute-git-dir').strip() != git(d,'rev-parse','--path-format=absolute','--git-common-dir').strip()

def branch(d):
    return git(d,'symbolic-ref','--short','-q','HEAD',optional=True).decode(errors='replace').strip()

def check_message(name,msg):
    if not SUBJECT.match(msg) or re.search(r'(?im)^\s*co-authored-by\s*:',msg):
        raise ValueError('Use an English Conventional Commit without Co-Authored-By.')
    ticket = KEY.search(name)
    if ticket and ticket[0] not in KEY.findall(msg):
        raise ValueError('Include the Jira key from the branch in the commit message.')

def staged_paths(d):
    # Include deletions, both sides of renames, intent-to-add entries and gitlinks.
    paths = git(d, *DIFF, '--cached', '--no-relative', '--no-renames', '--name-only',
                '--ignore-submodules=dirty', '--ita-visible-in-index', '-z', '--')
    return {os.fsdecode(p) for p in paths.split(b'\0') if p}

def check_scope(d, paths):
    actual = staged_paths(d)
    if actual and not paths:
        raise ValueError('Pass --paths with all intended repository-relative paths, including both sides of renames.')
    expected = {str(Path(p)) for p in paths}
    if actual != expected:
        raise ValueError('Staged paths differ from --paths. Review git diff --cached --no-renames and preserve unrelated staging.')

def inspect_index(d):
    name=branch(d)
    if name in ('main','master'):
        raise ValueError('Create a dedicated branch before committing to main or master.')
    paths=git(d,*DIFF,'--cached','--name-only','--no-renames','--diff-filter=ACMT','-z').split(b'\0')
    for raw in paths:
        base=os.path.basename(raw).lower()
        if (base==b'.env' or base.startswith(b'.env.')) and not base.endswith((b'.example',b'.sample',b'.template',b'.dist')):
            raise ValueError('Sensitive .env file staged. Review the index before committing.')
        if base in (b'id_rsa',b'id_ed25519',b'credentials.json',b'auth.json') or base.endswith((b'.p12',b'.pfx')):
            raise ValueError('Potential credential file staged. Review the index.')
    patch=git(d,*DIFF,'--cached','--no-renames','-U0')
    if any(TOKEN.search(line) for line in patch.splitlines() if line.startswith(b'+') and not line.startswith(b'+++ ')):
        raise ValueError('Possible token or private key in staged additions. Inspect locally without printing secrets.')
    git(d,*DIFF,'--cached','--check')
    return name

def check_commit_file(d, filename):
    # Use the message Git actually supplies, after any project-specific hook.
    raw = Path(filename).read_bytes()
    clean = sp.run(GIT + ['stripspace', '--strip-comments'], cwd=d, input=raw,
                   stdout=sp.PIPE, check=True, timeout=6).stdout.decode(errors='replace')
    if clean.startswith('Merge ') and git(d, 'rev-parse', '--verify', '-q', 'MERGE_HEAD', optional=True):
        # A Git-generated merge subject has no user-selected type or ticket.
        if re.search(r'(?im)^\s*co-authored-by\s*:', clean):
            raise ValueError('Remove the Co-Authored-By trailer.')
        return
    check_message(branch(d), clean)

def command_check(cwd,cmd):
    if 'commit' not in cmd or 'git' not in cmd:
        return
    lexer=shlex.shlex(cmd,posix=True,punctuation_chars=';&|')
    lexer.whitespace_split=True
    parts=[[]]
    try:
        for t in lexer:
            if t and not t.strip(';&|'):
                parts.append([])
            else:
                parts[-1].append(t)
    except ValueError:
        return
    for tokens in parts:
        if not tokens: continue
        if tokens[0]=='cd': continue
        while tokens and (tokens[0] in ('env','command') or re.match(r'^\w+=',tokens[0])):
            tokens.pop(0)
        if not tokens or os.path.basename(tokens.pop(0))!='git': continue
        target=cwd
        while tokens and tokens[0].startswith('-'):
            flag=tokens.pop(0)
            if flag in ('-C','-c') and tokens:
                value=tokens.pop(0)
                if flag=='-C': target=target/Path(value).expanduser()
        if not tokens or tokens.pop(0)!='commit' or '--dry-run' in tokens or '--help' in tokens:
            continue
        if len([t for t in parts if t])>1:
            raise ValueError('Run git commit as a separate command after staging. Use git -C for a different directory.')
        d=root(target)
        if not d: raise ValueError('Cannot verify the target repository.')
        name=inspect_index(d)
        messages=[]
        while tokens:
            opt=tokens.pop(0)
            if opt in ('-m','--message') and tokens: messages.append(tokens.pop(0))
            elif opt.startswith('--message='): messages.append(opt.partition('=')[2])
            elif opt.startswith('-m') and len(opt)>2: messages.append(opt[2:])
            elif opt not in ('--amend','--allow-empty','--signoff','-s','-S','--gpg-sign','--no-gpg-sign','-q','--quiet','-v','--verbose','--no-edit'):
                raise ValueError('Commit the reviewed index separately with git commit -m. Avoid pathspecs, -a or bypassing checks.')
        if not messages and '--amend' in cmd and '--no-edit' in cmd:
            messages=[git(d,'log','-1','--format=%B').decode(errors='replace')]
        check_message(name,'\n\n'.join(messages))

def hook(data):
    event=data['hook_event_name']
    cwd=Path(data.get('cwd') or os.getcwd())
    if event=='PreToolUse':
        args=data.get('tool_input') or {}
        try:
            command_check(cwd/(args.get('workdir') or '.'),args.get('command') or args.get('cmd') or '')
        except (ValueError,OSError,sp.TimeoutExpired) as ex:
            return {'hookSpecificOutput':{'hookEventName':event,'permissionDecision':'deny',
                'permissionDecisionReason':str(ex) if isinstance(ex,ValueError) else 'Cannot verify Git commit.'}}
        return {}
    d=root(cwd)
    if not d: return {}
    if event=='SessionStart' and linked(d):
        return {'hookSpecificOutput':{'hookEventName':event,'additionalContext':
            'Linked worktree. ' + SETUP_GUIDANCE}}
    if event=='PostToolUse':
        return {'hookSpecificOutput':{'hookEventName':event,'additionalContext':
            'Before delivery, format only your own edited files using project tools and run relevant checks once. Protect unrelated edits.'}}
    if event=='Stop':
        for args in [[],['--cached']]:
            if sp.run(GIT+DIFF+args+['--check'],cwd=d,stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=5).returncode:
                return {'systemMessage':'Git diff --check failed. Check staged and unstaged edits for whitespace or conflict markers.'}
    return {}

def package(d):
    if not (d/'package.json').is_file(): return None,{}
    data=json.loads((d/'package.json').read_text())
    managers=[m for m,f in [('pnpm','pnpm-lock.yaml'),('npm','package-lock.json'),('yarn','yarn.lock')] if (d/f).is_file()]
    pin=data.get('packageManager','').split('@')[0]
    manager=pin if pin in managers else managers[0] if len(managers)==1 else None
    return manager,data

def exec_project(d,args,dry):
    print(shlex.join(args),flush=True)
    if not dry: sp.run(args,cwd=d,env=dict(os.environ,CI='1',HUSKY='0'),check=True)

def setup(d,dry):
    if not linked(d): raise ValueError('Setup only runs in a linked Git worktree.')
    pm,data=package(d)
    if data and not pm: print('No unambiguous supported JS lockfile. Use project instructions.')
    if pm and not os.path.lexists(d/'node_modules'):
        if pm=='npm': command=['npm','ci','--no-fund','--no-audit']
        elif pm=='pnpm': command=['pnpm','install','--frozen-lockfile']
        else:
            modern=(d/'.yarnrc.yml').exists() or re.match(r'yarn@[2-9]',data.get('packageManager',''))
            command=['yarn','install','--immutable' if modern else '--frozen-lockfile']
        exec_project(d,command,dry)
    if (d/'composer.lock').is_file() and (d/'composer.json').is_file() and not os.path.lexists(d/'vendor'):
        exec_project(d,['composer','install','--no-interaction','--prefer-dist'],dry)
    if any((d/f).is_file() for f in ('compose.yaml','docker-compose.yaml','compose.yml','docker-compose.yml')):
        suffix=hashlib.sha256(os.fsencode(d)).hexdigest()[:10]
        print('Use COMPOSE_PROJECT_NAME=codex-'+suffix+' for this checkout. Check host port availability before starting services.')
        if (d/'compose.yaml').is_file() and '$'+'{DATABASE_PORT' in (d/'compose.yaml').read_text():
            print('Suggested DATABASE_PORT='+str(20000+int(suffix,16)%20000)+' for both the app and Compose. Verify it is free.')

def quality(d,files,dry,format_only):
    pm,data=package(d)
    if format_only:
        prettier=d/'node_modules/.bin/prettier'
        if not files or not prettier.is_file(): raise ValueError('Pass specific files and install project Prettier first.')
        names=[]
        for file in files:
            p=Path(file)
            if p.is_symlink() or not p.is_file(): raise ValueError('Expected a regular file.')
            rel=p.resolve().relative_to(d)
            if git(d,*DIFF,'--cached','--name-only','--',str(rel)): raise ValueError('Format before staging.')
            names.append('./'+str(rel))
        exec_project(d,[str(prettier),'--write','--ignore-unknown','--']+names,dry)
        return
    git(d,*DIFF,'--check')
    git(d,*DIFF,'--cached','--check')
    scripts=data.get('scripts',{})
    checks=['verify:local'] if 'verify:local' in scripts else [k for k in ('format:check','lint','typecheck','test') if k in scripts and 'no test specified' not in scripts[k] and '--fix' not in scripts[k] and '--write' not in scripts[k]]
    if pm and checks:
        for key in checks: exec_project(d,[pm,'run',key],dry)
    else: print('Git checks only. Run the relevant project checks separately.')


def new_tree(d,items,dry):
    if len(items)!=3: raise ValueError('Usage: new <KEY-123-short-slug|short-slug> <absolute-path> <verified-base-ref>')
    slug,folder,base=items
    if not re.fullmatch(r'(?:[A-Z][A-Z0-9_]+-[1-9]\d*-)?[a-z0-9]+(?:-[a-z0-9]+)*',slug):
        raise ValueError('Use an optional uppercase Jira key and a lowercase slug.')
    target=Path(folder).expanduser()
    if not target.is_absolute() or os.path.lexists(target) or d in target.resolve().parents:
        raise ValueError('Choose an unused absolute path outside this checkout.')
    sha=git(d,'rev-parse','--verify','--end-of-options',base+'^{commit}').decode().strip()
    cmd=['git','worktree','add','-b','codex/'+slug,str(target),sha]
    print(shlex.join(cmd),flush=True)
    if dry: return
    sp.run(cmd,cwd=d,check=True)
    print('Worktree created without dependency setup. ' + SETUP_GUIDANCE)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['hook','new','setup','format','verify','before-stage','check',
                                          'pre-commit','commit-msg'])
    parser.add_argument('files',nargs='*')
    parser.add_argument('--paths', nargs='+', default=[], help='Exact repository-relative paths expected by check')
    parser.add_argument('--dry-run',action='store_true')
    a=parser.parse_args()
    if a.paths and a.action != 'check':
        parser.error('--paths is only valid for check')
    if a.action=='hook':
        print(json.dumps(hook(json.load(sys.stdin))))
        return
    d=root(Path.cwd())
    if not d: raise ValueError('Run inside a Git checkout.')
    if a.action=='pre-commit':
        inspect_index(d)
    elif a.action=='commit-msg':
        if len(a.files) != 1:
            parser.error('commit-msg requires the Git message file')
        check_commit_file(d, a.files[0])
    elif a.action=='new': new_tree(d,a.files,a.dry_run)
    elif a.action=='setup': setup(d,a.dry_run)
    elif a.action=='before-stage':
        if staged_paths(d):
            raise ValueError('Index already contains changes. Preserve them and isolate your work unless their inclusion is explicitly authorized.')
        print('No staged changes.')
    elif a.action=='check':
        name=inspect_index(d)
        check_scope(d, a.paths)
        if a.files: check_message(name,'\n'.join(a.files))
        print('Index checks passed.')
    else: quality(d,a.files,a.dry_run,a.action=='format')

if __name__=='__main__':
    try: main()
    except (ValueError,OSError,sp.SubprocessError) as e:
        sys.exit(str(e))
