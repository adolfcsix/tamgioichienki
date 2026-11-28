"""Disposable PostgreSQL: SIGKILL after acknowledged reward, then graceful checkpoint."""
import argparse, os, secrets, socket, subprocess, tempfile, time
from pathlib import Path
from session_combat import SessionClient
from integration import wait_for_listening
ROOT=Path(__file__).resolve().parents[1]

def run(build,jar):
    with tempfile.TemporaryDirectory(prefix="pg-shutdown-") as logs:
        run_with_logs(build,jar,logs)

def run_with_logs(build,jar,logs):
    name='Crash'+secrets.token_hex(5); password=secrets.token_urlsafe(24)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    processes=[];clients=[]
    def start():
        log=Path(logs)/f"server-{len(processes)}.log"
        with log.open('w',encoding='utf-8') as out:
            p=subprocess.Popen(['java','-cp',os.pathsep.join((build,jar)),'Main',str(port)],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
        processes.append(p)
        wait_for_listening(p,log,port,timeout=30)
        return p,log
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    try:
        p,logfile=start();a=connect(f'REGISTER|{name}|{password}|0');a.wait(bool,10);old=a.token()
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==1)
        a.send('SIDE_QUEST|ACCEPT');a.wait(lambda s:s['extraQuests']['sideStage']==1)
        a.move(120);a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6)
        a.move(210);a.send('SIDE_QUEST|CLAIM');a.wait(lambda s:s['gold']==8 and s['potential']==4 and s['extraQuests']['sideStage']==2)
        p.kill();p.wait(timeout=10);log=logfile.read_text();assert 'SHUTDOWN_BEGIN' not in log
        p,logfile=start();bad=connect('RESUME|'+old);bad.wait(lambda _: 'E|RESUME_INVALID' in bad.lines);bad.close()
        a=connect(f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert (a.state['gold'],a.state['potential'],a.state['beans'],a.state['extraQuests']['sideStage'])==(8,4,6,2),a.state
        a.move(210);a.send('SIDE_QUEST|CLAIM');a.wait(lambda _: 'E|EXTRA_DONE' in a.lines);assert a.state['gold']==8
        print('PASS real PostgreSQL acknowledged reward survives SIGKILL, replay denied, old token revoked',flush=True)
        a.move(500);time.sleep(.4);position=a.x();token=a.token()
        p.terminate();p.wait(timeout=30);log=logfile.read_text();assert log.count('SHUTDOWN_COMPLETE checkpoint=OK')==1,log
        p,logfile=start();bad=connect('RESUME|'+token);bad.wait(lambda _: 'E|RESUME_INVALID' in bad.lines);bad.close()
        a=connect(f'LOGIN|{name}|{password}');a.wait(bool,10);assert a.x()==position,(a.x(),position)
        assert a.state['gold']==8 and a.state['beans']==6
        print('PASS SIGTERM final position checkpoint survives PostgreSQL restart',flush=True)
    finally:
        for p in processes:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=30)
                except subprocess.TimeoutExpired:p.kill();p.wait()
        for c in clients:
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--isolated-db',action='store_true',required=True);ap.parse_args()
    keys=('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')
    if not all(os.getenv(k) for k in keys):raise SystemExit('NOT RUN: isolated PostgreSQL credentials and JDBC jar required')
    jar=Path(os.environ['MMORPG_JDBC_JAR']).resolve()
    if not jar.is_file():raise SystemExit('NOT RUN: JDBC jar missing')
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True);run(build,str(jar))
