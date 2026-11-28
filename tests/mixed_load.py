"""Mixed guest traffic, real TCP; no DB, initial state seeded by test harness."""
import argparse, asyncio, os, socket, subprocess, tempfile, time, json, math
from collections import deque
from pathlib import Path
from multiplayer_load import Client, wait, ROOT
class Mixed(Client):
    def __init__(self,r,w):
        self.buys=self.sells=self.hits=0;self.ping_times=deque();self.rtt=[];self.last_frame=0.0;self.max_frame_gap=0.0;super().__init__(r,w)
    async def read(self):
        while line:=await self.r.readline():
            if line.startswith(b'S|'):
                now=time.monotonic()
                if self.last_frame:self.max_frame_gap=max(self.max_frame_gap,now-self.last_frame)
                self.last_frame=now;self.state=json.loads(line[2:]);self.frames+=1
            elif line==b'PONG\n':
                self.pongs+=1
                if not self.ping_times:raise AssertionError('unsolicited PONG')
                self.rtt.append((time.monotonic()-self.ping_times.popleft())*1000)
            elif line==b'E|SHOP_BOUGHT\n':self.buys+=1
            elif line==b'E|SHOP_SOLD\n':self.sells+=1
            elif line.startswith(b'HIT|'):self.hits+=1
def percentile(values,p):
    if not values:raise AssertionError("no latency samples")
    return sorted(values)[max(0,math.ceil(len(values)*p)-1)]

async def run(port,count,seconds):
    clients=[]
    try:
        for i in range(count):
            c=Mixed(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)));clients.append(c);c.send(f'HELLO2|Mixed{i:03}|0')
        shops=clients[::2];fighters=clients[1::2]
        await wait(lambda:all(c.state.get('gold')==2000 and c.state.get('map')==i%2 for i,c in enumerate(clients)),20)
        assert len({c.state['id'] for c in clients})==count
        print(f'PASS {count} mixed clients in two maps',flush=True)
        start=time.monotonic();steps=0;trades=0;frames=[c.frames for c in clients];moved=False;next_report=30
        for c in clients:c.last_frame=start;c.max_frame_gap=0.0
        initial_x={c.state['id']:next(p[3] for p in c.state['players'] if p[0]==c.state['id']) for c in fighters}
        while time.monotonic()-start<seconds:
            for c in clients:c.ping_times.append(time.monotonic());c.send('PING')
            for c in fighters:
                c.send('ATTACK|1|0');c.send(f'INPUT|{1 if steps%2==0 else -1}|0')
            if steps%5==0:
                for c in shops:c.send('BUY|1|1');c.send('SELL_STACK|1|1')
                trades+=1
            if steps%10==0:
                zone=1+(steps//10)%2
                for c in clients:c.send(f'ZONE|{zone}')
                await wait(lambda:all(c.state.get('zone')==zone for c in shops),10)
            steps+=1
            await wait(lambda:all(c.pongs==steps for c in clients),10)
            await asyncio.sleep(.5)
            now=time.monotonic()
            assert all(not c.task.done() for c in clients), 'reader exited'
            assert all(now-c.last_frame<5 and c.max_frame_gap<5 for c in clients), 'snapshot stalled for at least 5 seconds'
            if now-start>=next_report:
                print(f'PROGRESS seconds={now-start:.2f} pongs={sum(c.pongs for c in clients)} min_frames={min(c.frames-frames[i] for i,c in enumerate(clients))}',flush=True)
                next_report+=30
            moved |= any(any(p[0]==c.state['id'] and p[3]!=initial_x[c.state['id']] for p in c.state['players']) for c in fighters)
        await wait(lambda:all(c.buys==trades and c.sells==trades and c.state.get('gold')==2000-2*trades and c.state.get('beans')==3 for c in shops),10)
        assert all(not c.task.done() for c in clients);assert sum(c.hits for c in fighters)>0;assert moved
        assert all(c.frames>frames[i] for i,c in enumerate(clients))
        end_sample=time.monotonic()
        for c in clients:c.max_frame_gap=max(c.max_frame_gap,end_sample-c.last_frame)
        print(f'PASS PONG={count*steps}/{count*steps} buy={len(shops)*trades} sell={len(shops)*trades} exact balances; combat_hits={sum(c.hits for c in fighters)}',flush=True)
        print(f'METRICS seconds={time.monotonic()-start:.2f} snapshots={sum(c.frames-frames[i] for i,c in enumerate(clients))} clients={count}',flush=True)
        rtt=[ms for c in clients for ms in c.rtt];assert len(rtt)==count*steps
        print(f'LATENCY samples={len(rtt)} p50_ms={percentile(rtt,.50):.3f} p95_ms={percentile(rtt,.95):.3f} p99_ms={percentile(rtt,.99):.3f} max_ms={max(rtt):.3f} max_snapshot_gap_ms={max(c.max_frame_gap for c in clients)*1000:.3f} min_snapshots={min(c.frames-frames[i] for i,c in enumerate(clients))}',flush=True)
    finally:await asyncio.gather(*(c.close() for c in clients),return_exceptions=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--players',type=int,choices=[64,128],default=128);ap.add_argument('--seconds',type=int,default=300);ap.add_argument('--server-log',type=Path,required=True);ap.add_argument('--build',type=Path);a=ap.parse_args()
    if not 10<=a.seconds<=1800:ap.error('seconds must be 10..1800')
    with tempfile.TemporaryDirectory() as tmp:
        build=a.build or Path(tmp)
        if not a.build:subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/MixedLoadHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_') and k!='MMORPG_HEALTH_FILE'}
        with a.server_log.open('w') as out:
            p=subprocess.Popen(['java','-Xmx512m','-Xlog:gc',f'-Dmmorpg.maxPlayers={a.players}','-Dmmorpg.loopMetrics=true','-cp',str(build),'MixedLoadHarness',str(port)],stdout=out,stderr=subprocess.STDOUT,env=env)
            try:
                end=time.monotonic()+10
                while 'Game server listening' not in a.server_log.read_text():
                    if p.poll() is not None or time.monotonic()>end:raise RuntimeError('server start failed')
                    time.sleep(.05)
                asyncio.run(run(port,a.players,a.seconds))
            finally:
                p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:p.kill();p.wait();raise
        log=a.server_log.read_text()
        assert not any(x in log for x in ('Exception in thread','OutOfMemoryError','StackOverflowError','\tat ')), 'server exception detected; inspect log'
