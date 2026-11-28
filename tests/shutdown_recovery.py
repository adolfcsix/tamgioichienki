"""Local Guest TCP SIGTERM with active sessions, restart and stale token rejection."""
import socket, subprocess, tempfile, concurrent.futures
from integration import guest_server
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def run(build):
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    def connect(i):
        s=socket.create_connection(('127.0.0.1',port),timeout=10);f=s.makefile('rb');s.sendall(f'HELLO2|Shutdown{i:02d}|{i%3}\n'.encode())
        welcome=f.readline();session=f.readline();assert welcome.startswith(b'WELCOME|') and session.startswith(b'SESSION|'),(welcome,session)
        return s,f,session.strip().split(b'|')[1]
    clients=[];pending=[]
    try:
        with guest_server(build,'Main',port) as (p,logfile):
            with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:clients=list(pool.map(connect,range(64)))
            # Keep eight pending sockets while active clients flood small commands.
            pending=[socket.create_connection(('127.0.0.1',port),timeout=5) for _ in range(8)]
            for s,f,t in clients:s.sendall(b'INPUT|1|0\n')
            token=clients[0][2]
            p.terminate();p.wait(timeout=10);log=logfile.read_text()
            assert log.count('SHUTDOWN_BEGIN')==1 and log.count('SHUTDOWN_COMPLETE checkpoint=OK')==1,log
            print('PASS SIGTERM with 64 active and 8 pending sockets; one clean shutdown',flush=True)
            for s,f,t in clients:
                while f.readline():pass
                f.close();s.close()
            for s in pending:s.settimeout(5);assert s.recv(1)==b'';s.close()
            print('PASS all active and pending sockets reached EOF',flush=True)
        with guest_server(build,'Main',port):
            with socket.create_connection(('127.0.0.1',port),timeout=5) as s:
                with s.makefile('rb') as f:
                    s.sendall(b'RESUME|'+token+b'\n');assert f.readline().strip()==b'E|RESUME_INVALID'
                    s.sendall(b'HELLO2|Shutdown00|0\n');assert f.readline().startswith(b'WELCOME|');new=f.readline().strip().split(b'|')[1];assert new!=token
            print('PASS same-port restart, old token rejected, fresh Guest login',flush=True)
    finally:
        for s in pending:s.close()
        for s,f,_ in clients:f.close();s.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        run(build)
