"""Exercise the account workload's TCP actions on Guest across three races.
Does NOT exercise account authentication, JDBC, or persistence/restart.
"""
import asyncio
import os
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
import account_load_postgres as gate


async def guest_connect(port,accounts,register,opened):
    assert register
    for name,_,race in accounts:
        c=gate.AccountClient(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)))
        opened.append(c);c.send(f'HELLO2|{name}|{race}')
    await gate.wait(lambda:all(c.state for c in opened),10)
    return opened[:]


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--build',type=Path);parser.add_argument('--server-log',type=Path,required=True);a=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        build=a.build or Path(tmp)
        if not a.build:subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(gate.ROOT/'server/src').glob('*.java'))],check=True,cwd=gate.ROOT)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_') and k!='MMORPG_HEALTH_FILE'}
        with a.server_log.open('w') as log:
            p=subprocess.Popen(['java','-Dmmorpg.loopMetrics=true','-cp',str(build),'Main',str(port)],stdout=log,stderr=subprocess.STDOUT,env=env,cwd=gate.ROOT)
            try:
                end=time.monotonic()+15
                while 'Game server listening' not in a.server_log.read_text():
                    if p.poll() is not None or time.monotonic()>end:raise RuntimeError('Guest startup failed')
                    time.sleep(.05)
                with patch.object(gate,'connect_all',guest_connect):
                    expected=asyncio.run(gate.workload(port,[(f'GuestFlow{i}',None,i%3) for i in range(6)],3,lambda:None))
                assert len(expected)==6
                print('PASS Guest-only TCP action smoke for account workload; PostgreSQL NOT RUN',flush=True)
            finally:
                if p.poll() is None:p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:p.kill();p.wait();raise
        assert 'SHUTDOWN_COMPLETE checkpoint=OK' in a.server_log.read_text()
if __name__=='__main__':main()
