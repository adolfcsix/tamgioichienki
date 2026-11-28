"""Loopback guest capacity gate, configurable cap; not a DB or WAN capacity claim."""
import argparse, asyncio, os, socket, subprocess, tempfile, time
from pathlib import Path
from multiplayer_load import Client, wait, ROOT

async def run(port, count):
    clients=[]; pending=[]
    async def connect(name):
        c=Client(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)))
        clients.append(c);c.send(f'HELLO2|{name}|0');return c
    async def close_raw(w):
        w.close();await w.wait_closed()
    try:
        # Batch admissions to keep the test separate from pending connection saturation.
        for i in range(0,count,8):
            batch=[await connect(f'Capacity{j:03}') for j in range(i,min(i+8,count))]
            await wait(lambda:all(c.state.get('id') for c in batch),20)
        await wait(lambda:all(len(c.state.get('players',[]))==count for c in clients),20)
        assert len({c.state['id'] for c in clients})==count
        print(f'PASS {count} players in one room, consistent membership',flush=True)
        r,w=await asyncio.open_connection('127.0.0.1',port)
        w.write(b'HELLO|Overflow|0\n');await w.drain()
        assert await asyncio.wait_for(r.readline(),5)==b'E|SERVER_FULL\n';await close_raw(w)
        print('PASS player cap rejects additional login',flush=True)
        # Leave idle sockets and trickle incomplete commands; both must expire by absolute deadline.
        for _ in range(8):pending.append(await asyncio.open_connection('127.0.0.1',port))
        for _,w in pending[4:]:w.write(b'H');await w.drain()
        start=time.monotonic();rounds=0;initial=[c.frames for c in clients]
        while time.monotonic()-start<18:
            for c in clients:c.send('PING');c.send(f'INPUT|{1 if rounds%2==0 else -1}|0')
            rounds+=1
            if rounds==3:
                for c in clients[:count//2]:c.send('ZONE|2')
                await wait(lambda:all(c.state.get('zone')==(2 if i<count//2 else 1) and len(c.state.get('players',[]))==count//2 for i,c in enumerate(clients)),20)
                ids={c.state['id'] for c in clients[:count//2]}
                assert all({p[0] for p in c.state['players']}==ids for c in clients[:count//2])
                assert all(not(ids & {p[0] for p in c.state['players']}) for c in clients[count//2:])
                print('PASS split zones isolated under load',flush=True)
            if rounds<10:
                for _,w in pending[4:]:w.write(b'H');await w.drain()
            await wait(lambda:all(c.pongs>=rounds for c in clients),10)
            await asyncio.sleep(1)
        for r,w in pending:assert await asyncio.wait_for(r.read(1),3)==b'';await close_raw(w)
        pending.clear()
        assert all(not c.task.done() and c.pongs==rounds for c in clients)
        deltas=[c.frames-n for c,n in zip(clients,initial)];assert min(deltas)>=20
        print('PASS 8 pending connections expired, including incomplete-line senders; active sessions survived',flush=True)
        print(f'METRICS duration_s={time.monotonic()-start:.2f} players={count} pongs={rounds*count} snapshots={sum(deltas)} min_snapshots={min(deltas)}',flush=True)
        await clients[-1].close();clients.pop()
        await wait(lambda:len(clients[-1].state.get('players',[]))==count//2-1)
        replacement=await connect('Replacement')
        await wait(lambda:replacement.state.get('id'))
        print('PASS capacity slot reclaimed after disconnect',flush=True)
    finally:
        await asyncio.gather(*(c.close() for c in clients),*(close_raw(w) for _,w in pending),return_exceptions=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--players',type=int,choices=[64,128],default=128);p.add_argument('--server-log',type=Path,required=True);p.add_argument('--build',type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        build=a.build or Path(tmp)
        if not a.build:subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_')}
        with a.server_log.open('w') as output:
            server=subprocess.Popen(['java','-Xmx512m',f'-Dmmorpg.maxPlayers={a.players}','-Dmmorpg.loopMetrics=true','-cp',str(build),'Main',str(port)],stdout=output,stderr=subprocess.STDOUT,env=env)
            try:
                deadline=time.monotonic()+10
                while 'Game server listening' not in a.server_log.read_text():
                    if server.poll() is not None or time.monotonic()>deadline:raise RuntimeError('startup failed')
                    time.sleep(.05)
                asyncio.run(run(port,a.players))
                assert server.poll() is None
            finally:server.terminate();server.wait(timeout=5)
