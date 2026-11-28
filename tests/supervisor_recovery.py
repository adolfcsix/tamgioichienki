"""Guest JVM crash/restart and watchdog fault tests (POSIX)."""
import concurrent.futures, os, queue, re, signal, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Supervisor:
    def __init__(self, command, retries=1, health=3, grace=3):
        env=os.environ.copy()
        for key in ('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD'):env.pop(key,None)
        self.p=subprocess.Popen([sys.executable,str(ROOT/'scripts/supervise_server.py'),'--max-restarts',str(retries),'--startup-timeout','10','--health-timeout',str(health),'--shutdown-timeout',str(grace),'--backoff','.1','--',*command],env=env,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        self.q=queue.Queue();self.lines=[];self.pids=[]
        def read():
            for line in self.p.stdout:
                self.lines.append(line.strip());m=re.match(r'SUPERVISOR START pid=(\d+)',line)
                if m:self.pids.append(int(m[1]))
                self.q.put(line.strip())
        self.reader=threading.Thread(target=read,daemon=True);self.reader.start()
    def wait(self,needle,timeout=20):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            try:line=self.q.get(timeout=max(.01,end-time.monotonic()))
            except queue.Empty:break
            if needle in line:return line
        raise AssertionError((needle,self.lines))
    def stop(self):
        if self.p.poll() is None:self.p.terminate()
        self.p.wait(timeout=15);self.reader.join(timeout=2)

def actual(build):
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    sup=Supervisor(['java','-cp',build,'Main',str(port)],health=10,grace=10)
    barrier=threading.Barrier(64,timeout=12)
    def login(i,hold=False):
        with socket.create_connection(('127.0.0.1',port),timeout=10) as s:
            with s.makefile('rb') as f:
                s.sendall(f'HELLO2|Watch{i:02d}|{i%3}\n'.encode());welcome=f.readline();assert welcome.startswith(b'WELCOME|'),(i,welcome);token=f.readline().strip().split(b'|')[1]
                s.sendall(b'PING\n')
                while True:
                    line=f.readline();assert line
                    if line.strip()==b'PONG':break
                if hold:barrier.wait()
                return token
    try:
        sup.wait('SUPERVISOR READY');old=login(0);os.kill(sup.pids[0],signal.SIGKILL)
        sup.wait('FAILURE reason=EXIT');sup.wait('SUPERVISOR READY')
        with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:tokens=list(pool.map(lambda i:login(i,True),range(64)))
        assert len(set(tokens))==64 and old not in tokens
        with socket.create_connection(('127.0.0.1',port),timeout=5) as s:
            with s.makefile('rb') as f:s.sendall(b'RESUME|'+old+b'\n');assert f.readline().strip()==b'E|RESUME_INVALID'
        sup.stop();assert sup.p.returncode==0 and len(sup.pids)==2 and 'SHUTDOWN_COMPLETE checkpoint=OK' in sup.lines
        print('PASS JVM SIGKILL, supervised restart, old token rejected, 64 concurrent Guest logins/PONG, intentional stop without restart',flush=True)
    finally:sup.stop()

def stalled():
    code="import os,signal,time,pathlib; signal.signal(signal.SIGTERM,signal.SIG_IGN); pathlib.Path(os.environ['MMORPG_HEALTH_FILE']).write_text('1 READY\\n'); time.sleep(60)"
    sup=Supervisor([sys.executable,'-c',code],health=1,grace=.5)
    try:
        sup.wait('SUPERVISOR READY');sup.wait('FAILURE reason=HEARTBEAT_STALE');sup.wait('SUPERVISOR READY');sup.wait('RESTART_BUDGET_EXHAUSTED');sup.p.wait(timeout=5)
        assert sup.p.returncode==1 and len(sup.pids)==2
        assert sum('SHUTDOWN_DEADLINE_EXCEEDED' in line for line in sup.lines)==2
        print('PASS stale heartbeat, bounded shutdown escalation, fresh readiness, restart budget exhausted',flush=True)
    finally:sup.stop()

def fenced():
    code="import os,time,pathlib; pathlib.Path(os.environ['MMORPG_HEALTH_FILE']).write_text('1 DB_FENCED\\n'); time.sleep(60)"
    sup=Supervisor([sys.executable,'-c',code],retries=0)
    try:
        sup.wait('FAILURE reason=DB_FENCED');sup.wait('RESTART_BUDGET_EXHAUSTED');sup.p.wait(timeout=5)
        assert sup.p.returncode==1 and len(sup.pids)==1 and 'SUPERVISOR READY' not in sup.lines
        print('PASS fenced DB status never reported ready; supervisor stops at configured budget',flush=True)
    finally:sup.stop()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        actual(build);stalled();fenced()
