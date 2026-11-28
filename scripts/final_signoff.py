"""Run full local automated release gates on one source revision. NOT production approval."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from account_load_postgres import isolated_config


def fingerprint(root=ROOT):
    digest = hashlib.sha256()
    paths = sorted(root.glob('compose*.yaml'))
    for folder in ('server', 'client', 'database', 'scripts', 'tests', '.github', 'third_party'):
        paths.extend(p for p in (root / folder).rglob('*') if p.is_file())
    for path in sorted(paths):
        relative = path.relative_to(root)
        if any(part in ('.godot', 'build', '__pycache__', 'runtime-evidence') for part in relative.parts) or path.suffix in ('.class', '.pyc'):
            continue
        digest.update(relative.as_posix().encode() + b'\0')
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def probe(command, env=None):
    try:
        result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
        return result.returncode == 0, (result.stdout + '\n' + result.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return False, ''


def preflight(env, isolated, godot, which=shutil.which):
    java_path, javac_path = which('java'), which('javac')
    java = False
    if java_path and javac_path:
        j_ok, j_text = probe([java_path, '-version'])
        c_ok, c_text = probe([javac_path, '-version'])
        java = j_ok and c_ok and bool(re.search(r'version "21(?:[.\-+]|\")', j_text)) and bool(re.search(r'javac 21(?:[.\-+]|$)', c_text))
    java_reason = '' if java else 'working Java and javac 21 required'
    godot_ok = False
    godot_path = which(godot) if godot else None
    if java and godot_path:
        ok, version = probe([godot_path, '--version'])
        godot_ok = ok and version.startswith('4.')
    db = False
    reason = 'explicit --isolated-db required'
    if isolated and java:
        try:
            isolated_config(env)
            missing = [x for x in ('psql', 'pg_dump', 'pg_restore', 'createdb', 'dropdb') if not which(x)]
            if missing:
                reason = 'missing PostgreSQL tools: ' + ', '.join(missing)
            else:
                port = re.fullmatch(r'jdbc:postgresql://127\.0\.0\.1:(\d+)/mmorpg_test', env['MMORPG_DB_URL']).group(1)
                pg_env = {k:v for k,v in env.items() if not k.startswith('PG')}
                pg_env.update(PGHOST='127.0.0.1', PGPORT=port, PGDATABASE='mmorpg_test', PGUSER='mmorpg_test', PGPASSWORD=env['MMORPG_DB_PASSWORD'], PGCONNECT_TIMEOUT='5', PGSSLMODE='disable', PGOPTIONS='-c default_transaction_read_only=on -c statement_timeout=3000')
                sql = "SELECT current_database(), current_user, current_setting('server_version_num'), (rolcreatedb OR rolsuper) FROM pg_roles WHERE rolname=current_user"
                ok, output = probe([which('psql'), '-X', '-w', '-A', '-t', '-v', 'ON_ERROR_STOP=1', '-c', sql], pg_env)
                match = re.fullmatch(r'mmorpg_test\|mmorpg_test\|(\d+)\|t', output)
                db = bool(ok and match and 160000 <= int(match.group(1)) < 170000)
                reason = '' if db else 'PostgreSQL 16 test connection or CREATEDB privilege unavailable'
        except ValueError as exc:
            reason = str(exc)
    art_ok = probe([sys.executable, '-c', 'import PIL'])[0]
    return {'java': (java, java_reason),
            'godot': (godot_ok, '' if godot_ok else 'working Godot 4 and JDK 21 required'),
            'postgres': (java and db, java_reason or reason),
            'art': (art_ok, '' if art_ok else 'Pillow required for offline art checks'),
            'supervisor': (java and os.name == 'posix', '' if java and os.name == 'posix' else 'POSIX and JDK 21 required')}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--execute', action='store_true', help='actually run all available gates (four 30-minute Guest runs and one 30-minute DB run)')
    ap.add_argument('--isolated-db', action='store_true', help='allow writes only to disposable mmorpg_test DB')
    ap.add_argument('--godot', default=os.getenv('GODOT_BIN') or shutil.which('godot4') or shutil.which('godot'))
    ap.add_argument('--logs', type=Path, required=True, help='new directory outside source trees for evidence')
    args = ap.parse_args(argv)
    logs = args.logs.resolve()
    if logs.exists(): ap.error('--logs must be a new directory (never reuse evidence)')
    if any(logs.is_relative_to(ROOT / folder) for folder in ('server', 'client', 'database', 'scripts', 'tests', '.github', 'third_party')):
        ap.error('--logs must be outside hashed source trees')
    logs.mkdir(parents=True)
    before = fingerprint(); results = {}
    availability = preflight(os.environ, args.isolated_db, args.godot)
    guest_env = {k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_') and k not in ('MMORPG_JDBC_JAR','MMORPG_HEALTH_FILE','PYTHONOPTIMIZE')}
    db_env = {k:v for k,v in os.environ.items() if k not in ('MMORPG_HEALTH_FILE','PYTHONOPTIMIZE')}
    def report(finished=False):
        after = fingerprint()
        complete = finished and bool(results) and all(x['status']=='PASS' for x in results.values()) and before == after
        result = {'source_sha256_before':before,'source_sha256_after':after,'gates':results,'run_complete':finished,'automated_pass':complete,
                  'production_approved':False,'manual_blockers':['TLS/public transport not implemented','manual two-client visual/touch review','target hardware capacity validation']}
        (logs/'signoff.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        return complete
    def run(name, category, commands, env=guest_env):
        ready, reason = availability[category]
        if not ready or not args.execute:
            results[name] = {'status':'BLOCKED' if not ready else 'NOT_RUN','reason':reason if not ready else 'preflight only'}
        else:
            logfile = logs/(name+'.log'); status = 'PASS'
            with logfile.open('w',encoding='utf-8') as out:
                for command in commands:
                    try: code = subprocess.run(command,cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT).returncode
                    except OSError as exc:
                        print(str(exc),file=out);code=1
                    if code:
                        status = 'FAIL'; break
            results[name] = {'status':status,'log':logfile.name}
        print(name+': '+results[name]['status'],flush=True)
        report()
    py=sys.executable
    with tempfile.TemporaryDirectory() as build:
        java_tests=sorted((ROOT/'tests').glob('*Test.java'))
        run('java-regression','java', [['javac','-encoding','UTF-8','-d',build,*map(str,sorted((ROOT/'server/src').glob('*.java'))),*map(str,sorted((ROOT/'tests').glob('*.java')))], *[['java','-cp',build,p.stem] for p in java_tests], [py,'tests/operation_gate_test.py'],[py,'tests/account_load_postgres_test.py'],[py,'tests/final_signoff_test.py'],[py,'tests/release_environment_test.py'],[py,'tests/playtest_local_test.py'],*[['java','-Djdk.virtualThreadScheduler.parallelism=2','-Djdk.virtualThreadScheduler.maxPoolSize=2','-cp',build,n] for n in ('VirtualWriterQueueTest','SimulationLockTest','JdbcLockTest')]])
    run('art-offline','art',[[py,'scripts/verify_art_release.py','--logs',str(logs/'art-offline-details')]])
    run('progression-tcp','java',[[py,f'tests/{n}.py'] for n in ('companion','wearable_appearance','combat_models','session_combat','quest_inventory','story_campaign','story_hunt','story_mastery','field_daily_contracts','field_combat','achievements','fusion','dungeon_difficulty','combat_load')])
    run('recovery','supervisor',[[py,'tests/shutdown_recovery.py'],[py,'tests/supervisor_recovery.py']])
    run('connection-128','java',[[py,'tests/capacity_load.py','--players','128','--server-log',str(logs/'capacity128-server.log')],[py,'tests/connection_soak.py','--players','128','--seconds','90','--server-log',str(logs/'soak128-server.log')]])
    for workload in ('mixed_load','sustained_combat'):
        for players in (64,128):
            name=f'{workload}-{players}-30m'; server=logs/(name+'-server.log'); client=logs/(name+'.log')
            run(name,'java',[[py,f'tests/{workload}.py','--players',str(players),'--seconds','1800','--server-log',str(server)]])
            if results[name]['status']=='PASS':
                # Client log is closed before parsing; gate evidence has a separate log.
                run(name+'-strict','java',[[py,'tests/operation_gate.py',str(server),str(client),'--players',str(players),'--seconds','1800','--workload',workload]])
    run('godot','godot',[[py,'scripts/verify_runtime.py','--godot',args.godot or '']])
    pg = ['boss_contribution_postgres','postgres_integration','frontier_boss_postgres','story_trials_postgres','progression_postgres','database_failure_postgres','shutdown_postgres']
    for i,name in enumerate(pg):
        run(name,'postgres',[[py,f'tests/{name}.py']+(['--isolated-db'] if i>=2 else [])],db_env)
    run('account-64-30m','postgres',[[py,'tests/account_load_postgres.py','--isolated-db','--players','64','--seconds','1800','--logs',str(logs/'account-load')]],db_env)
    run('backup-restore','postgres',[[py,'tests/backup_restore_postgres.py','--isolated-db']],db_env)
    complete=report(finished=True)
    print('AUTOMATED PASS; manual production blockers remain' if complete else 'NOT ACCEPTED: see '+str(logs/'signoff.json'))
    return 0 if complete else 1

if __name__=='__main__':
    raise SystemExit(main())
