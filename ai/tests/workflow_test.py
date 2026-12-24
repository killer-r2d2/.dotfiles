import os, subprocess, sys, tempfile, json
from pathlib import Path

workflow = str(Path(sys.argv[1]).resolve())
subject='fix(test): verify changes (TEST-123)'
with tempfile.TemporaryDirectory(dir='/private/tmp') as tmp:
    home=Path(tmp)
    d=home/'project'
    d.mkdir()
    env=dict(PATH=str(home)+':/usr/bin:/bin',HOME=tmp,GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='Test',GIT_AUTHOR_EMAIL='test@example.invalid',GIT_COMMITTER_NAME='Test',GIT_COMMITTER_EMAIL='test@example.invalid')
    def run(*args, cwd=d, ok=True, data=None):
        p=subprocess.run(args,cwd=cwd,env=env,input=data,capture_output=True,text=True)
        assert (p.returncode==0)==ok,(args,p.returncode,p.stdout,p.stderr)
        return p.stdout if ok else p.stderr
    def git(*args):
        return run('git',*args).strip()
    def check(*args,**kwargs):
        return run(workflow,*args,**kwargs)
    def hook(key='command',cmd='',event='PreToolUse',cwd=d):
        payload=dict(hook_event_name=event,cwd=str(cwd),tool_input={key:cmd})
        return json.loads(check('hook',data=json.dumps(payload))).get('hookSpecificOutput',{})
    git('init','-q','-b','codex/TEST-123-test')
    check('before-stage')
    for file,content in [('user','base\n'),('task file','base\n'),('package.json','{"scripts":{"test":"echo test"}}'),('package-lock.json','{}'),('composer.json','{}'),('composer.lock','{}')]:
        (d/file).write_text(content)
    git('add','--','user','task file','package.json','package-lock.json','composer.json','composer.lock')
    check('check',subject,'--paths','user','task file','package.json','package-lock.json','composer.json','composer.lock')
    git('commit','-qm','chore: prepare fixtures (TEST-123)')
    check('before-stage')
    (d/'user').write_text('staged\n')
    git('add','--','user')
    (d/'user').write_text('staged\nunstaged\n')
    prior=git('show',':user'),(d/'user').read_bytes()
    assert 'already contains' in check('before-stage',ok=False)
    (d/'task file').write_text('change\n')
    git('add','--','task file')
    assert 'Pass --paths' in check('check',subject,ok=False)
    assert 'differ' in check('check',subject,'--paths','task file',ok=False)
    assert 'differ' in check('check',subject,'--paths','task file','user','extra',ok=False)
    check('check',subject,'--paths','./task file','user')
    assert prior==(git('show',':user'),(d/'user').read_bytes())
    print('PASS clean, unborn, partial staging, missing/extra paths, explicit inclusion, index preservation')
    git('restore','--staged','--','user')
    check('check',subject,'--paths','task file')
    assert 'Jira key' in check('check','fix: missing ticket','--paths','task file',ok=False)
    assert 'Conventional' in check('check','bad','--paths','task file',ok=False)
    for key in ('command','cmd'):
        assert hook(key,"git commit -m 'bad'")['permissionDecision']=='deny'
        assert hook(key,"git commit -m '"+subject+"'")=={}
        assert hook(key,"git commit -a -m '"+subject+"'")['permissionDecision']=='deny'
    print('PASS ticket, commit subject, both hook input forms, disallowed commit flags')
    git('restore','--staged','--','task file')
    git('mv','--','user','renamed')
    assert 'differ' in check('check',subject,'--paths','renamed',ok=False)
    check('check',subject,'--paths','user','renamed')
    git('restore','--staged','--','user','renamed')
    git('add','--','user')
    assert 'already contains' in check('before-stage',ok=False)
    check('check',subject,'--paths','user')
    git('restore','--staged','--','user')
    git('add','-N','renamed')
    assert 'already contains' in check('before-stage',ok=False)
    git('restore','--staged','--','renamed')
    git('update-index','--add','--cacheinfo','160000,'+git('rev-parse','HEAD')+',submodule')
    assert 'already contains' in check('before-stage',ok=False)
    check('check',subject,'--paths','submodule')
    git('update-index','--force-remove','submodule')
    check('before-stage')
    print('PASS renames, deletion, intent-to-add, submodule')
    for cmd in ['npm','composer']:
        tool=home/cmd
        tool.write_text('#!/bin/sh\necho '+cmd+' "$@" >> "$HOME/installed"\n')
        tool.chmod(0o700)
    target=home/'linked checkout'
    new=('new','TEST-123-parallel',str(target),'HEAD')
    check(*new,'--dry-run')
    assert not target.exists()
    out=check(*new)
    assert 'without dependency setup' in out and target.exists()
    assert not (home/'installed').exists()
    assert run('git','branch','--show-current',cwd=target).strip()=='codex/TEST-123-parallel'
    assert 'inspect project instructions' in hook(event='SessionStart',cwd=target)['additionalContext']
    assert 'linked Git worktree' in check('setup',ok=False)
    preview=check('setup','--dry-run',cwd=target)
    assert 'npm ci' in preview and 'composer install' in preview and not (home/'installed').exists()
    check('setup',cwd=target)
    assert (home/'installed').read_text()==preview
    assert 'npm run test' in check('verify','--dry-run',cwd=target)
    print('PASS new, setup guidance, dry runs, separate setup with stub npm/composer, verify discovery')
