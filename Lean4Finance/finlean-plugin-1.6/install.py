#!/usr/bin/env python3
"""User-scoped installer for a local dual-host FinLean marketplace."""
import argparse,json,os,re,shlex,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path.home()/'.local/share/finlean'
MP=ROOT/'marketplace'
CLI=Path.home()/'.local/bin/finlean'
CFG=Path.home()/'.config/finlean'
NAME='finlean@finlean-local'

def exec_checked(*argv):
    subprocess.run(list(map(str,argv)),check=True)
def configure(ns):
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}',ns.alias):raise ValueError('Use an existing SSH alias')
    for v in [ns.project,ns.env]:
        if not re.fullmatch(r'/[a-zA-Z0-9_/-]+',v):raise ValueError('Use absolute NAS paths')
    CFG.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=CFG,delete=False) as fp:
        json.dump(dict(alias=ns.alias,project=ns.project,env=ns.env),fp)
    os.replace(fp.name,CFG/'config.json')

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['install','configure','doctor','uninstall'],default='install',nargs='?')
    ap.add_argument('--host',choices=['both','codex','claude'],default='claude')
    ap.add_argument('--alias');ap.add_argument('--env');ap.add_argument('--project')
    ns=ap.parse_args()
    if ns.host!='claude':ap.error('Global validation requires Claude Code')
    hosts=['codex','claude'] if ns.host=='both' else [ns.host]
    if ns.action=='configure':
        if not all([ns.alias,ns.env,ns.project]):ap.error('configure requires --alias --project --env')
        configure(ns);return
    if ns.action=='doctor':exec_checked(CLI,'doctor','--json');return
    for host in hosts:
        if not shutil.which(host):raise ValueError(host+' unavailable. Select --host codex or --host claude.')
    if ns.action=='uninstall':
        for host in hosts:
            exec_checked(host,'plugin','remove' if host=='codex' else 'uninstall',NAME)
            exec_checked(host,'plugin','marketplace','remove','finlean-local')
        print('Unregistered requested hosts. Shared CLI, settings and reports retained.')
        return
    if sys.version_info<(3,9):raise ValueError('Python 3.9+ required')
    if CLI.is_symlink() or (CLI.exists() and '# managed-by-finlean' not in CLI.read_text(errors='replace')):
        raise ValueError('Refusing to overwrite an unrelated finlean command')
    if MP.exists() and not (MP/'.finlean-local').is_file():raise ValueError('Marketplace path in use')
    ROOT.mkdir(parents=True,exist_ok=True)
    CLI.parent.mkdir(parents=True,exist_ok=True)
    CFG.mkdir(mode=0o700,parents=True,exist_ok=True)
    cli=HERE.parent/'artifacts/full/cli.py'
    if not cli.is_file():raise ValueError('Missing full audit runtime')
    (CFG/'global.json').write_text(json.dumps(dict(python=sys.executable,cli=str(cli))))
    for sub in ['.agents','.claude-plugin','plugins']:
        shutil.copytree(HERE/sub,MP/sub,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
    (MP/'.finlean-local').write_text('finlean-local\n')
    runner=MP/'plugins/finlean/scripts/finlean_cli.py'
    (runner.parent/'finlean').chmod(0o755)
    CLI.write_text('#!/bin/sh\n# managed-by-finlean\nexec '+shlex.quote(sys.executable)+' -I '+shlex.quote(str(runner))+' "$@"\n')
    CLI.chmod(0o755)
    exec_checked(CLI,'--version')
    for host in hosts:
        if host=='claude':
            exec_checked(host,'plugin','validate',MP/'plugins/finlean')
            exec_checked(host,'plugin','validate',MP/'.claude-plugin/marketplace.json')
        listing=subprocess.check_output([host,'plugin','marketplace','list'],text=True)
        if 'finlean-local' not in listing:
            exec_checked(host,'plugin','marketplace','add',MP)
        elif str(MP) not in listing:
            raise ValueError('Another finlean-local source already exists in '+host)
        if host=='claude':
            installed=json.loads(subprocess.check_output(['claude','plugin','list','--json'],text=True))
            action='update' if any(x.get('id')==NAME and x.get('scope')=='user' for x in installed) else 'install'
            exec_checked(host,'plugin',action,NAME)
        else:
            exec_checked(host,'plugin','add',NAME)
    print('Installed:',CLI)
    if (CFG/'config.json').is_file():
        exec_checked(CLI,'doctor','--json')
        exec_checked(CLI,'library','build')
    else:print('Configure the SSH alias and existing verifier before the first audit. See README.md.')
if __name__=='__main__':
    try:run()
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:sys.exit(str(exc))

