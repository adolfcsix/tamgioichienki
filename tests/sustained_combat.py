"""Active combat TCP soak: real mobs, six rooms, seeded Guest fixture, no database."""
import argparse, asyncio, json, os, socket, subprocess, tempfile, time
from pathlib import Path
from mixed_load import Mixed, percentile
from multiplayer_load import ROOT, wait

class Fighter(Mixed):
    def __init__(self,r,w):
        self.kills=0
        super().__init__(r,w)
    async def read(self):
        while line:=await self.r.readline():
            if line==b'E|KILL_REWARD\n':self.kills+=1
            elif line.startswith(b'S|'):
                now=time.monotonic()
                if self.last_frame:self.max_frame_gap=max(self.max_frame_gap,now-self.last_frame)
                self.last_frame=now;self.state=json.loads(line[2:]);self.frames+=1
            elif line==b'PONG\n':
                if not self.ping_times:raise AssertionError('unsolicited PONG')
                self.pongs+=1;self.rtt.append((time.monotonic()-self.ping_times.popleft())*1000)
            elif line.startswith(b'HIT|'):self.hits+=1
    def fight(self):
        s=self.state
        if s['hp']<=0:return
        me=next(p for p in s['players'] if p[0]==s['id']);x,y=me[3:5]
        if s['map']==s['race']*2:
            self.send('INPUT|1|0' if x<1365 else 'INPUT|0|0')
            if x>=1365:self.send('PORTAL')
            return
        if s['hp']<s['maxHp']-45 and s['beans']:self.send('BEAN')
        live=[m for m in s['mobs'] if m[2]>0]
        if not live:self.send('INPUT|0|0');return
        m=min(live,key=lambda m:abs(x-m[1]));delta=m[1]-x
        self.send(f'INPUT|{0 if abs(delta)<42 else (1 if delta>0 else -1)}|{1 if y<280 else 0}')
        if abs(delta)<=60 and y>=265:self.send(f'ATTACK|{m[0]}|0')

async def run(port,count,seconds):
    cs=[]
    try:
        for i in range(count):
            c=Fighter(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)));cs.append(c);c.send(f'HELLO2|Battle{i:03}|{i%3}')
        await wait(lambda:all(c.state.get('map')==2*(i%3)+1 and c.state.get('zone')==1+(i//3)%2 for i,c in enumerate(cs)),20)
        assert len({c.state['id'] for c in cs})==count
        start=time.monotonic();frames=[c.frames for c in cs];steps=0;last_report=start;last_hits=0;last_kills=0
        for c in cs:c.last_frame=start;c.max_frame_gap=0.0
        print(f'PASS {count} active fighters in six rooms',flush=True)
        while time.monotonic()-start<seconds:
            for c in cs:c.ping_times.append(time.monotonic());c.send('PING');c.fight()
            steps+=1
            await wait(lambda:all(c.pongs==steps for c in cs),10)
            await asyncio.sleep(.25)
            now=time.monotonic()
            assert all(not c.task.done() and now-c.last_frame<5 and c.max_frame_gap<5 for c in cs),'reader/snapshot stalled'
            if now-last_report>=15:
                hits=sum(c.hits for c in cs);kills=sum(c.kills for c in cs)
                assert hits>last_hits and kills>last_kills,'no combat progress in 15-second window'
                print(f'PROGRESS seconds={now-start:.2f} hits={hits} kills={kills} pongs={sum(c.pongs for c in cs)}',flush=True)
                last_report=now;last_hits=hits;last_kills=kills
        for c in cs:c.send('INPUT|0|0')
        await wait(lambda:all((c.state['gold'],c.state['potential'],c.state['power'])==(3*c.kills,5*c.kills,10*c.kills) for c in cs),10)
        hits=sum(c.hits for c in cs);kills=sum(c.kills for c in cs)
        assert hits>=count and kills>=6 and all(any(c.hits for i,c in enumerate(cs) if i%3==r and (i//3)%2==z) for r in range(3) for z in range(2))
        assert all(not c.task.done() for c in cs)
        rtt=[ms for c in cs for ms in c.rtt];assert len(rtt)==steps*count
        end_sample=time.monotonic()
        for c in cs:c.max_frame_gap=max(c.max_frame_gap,end_sample-c.last_frame)
        print(f'PASS PONG={steps*count}/{steps*count} combat_hits={hits} kills={kills} fighters_with_hits={sum(c.hits>0 for c in cs)} exact reward ledger',flush=True)
        print(f'METRICS seconds={time.monotonic()-start:.2f} snapshots={sum(c.frames-frames[i] for i,c in enumerate(cs))} clients={count}',flush=True)
        print(f'LATENCY samples={len(rtt)} p50_ms={percentile(rtt,.50):.3f} p95_ms={percentile(rtt,.95):.3f} p99_ms={percentile(rtt,.99):.3f} max_ms={max(rtt):.3f} max_snapshot_gap_ms={max(c.max_frame_gap for c in cs)*1000:.3f} min_snapshots={min(c.frames-frames[i] for i,c in enumerate(cs))}',flush=True)
    finally:await asyncio.gather(*(c.close() for c in cs),return_exceptions=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--players',type=int,choices=(64,128),default=64);ap.add_argument('--seconds',type=int,default=60);ap.add_argument('--server-log',type=Path,required=True);ap.add_argument('--build',type=Path);a=ap.parse_args()
    if not 15<=a.seconds<=1800:ap.error('seconds must be 15..1800')
    with tempfile.TemporaryDirectory() as tmp:
        build=a.build or Path(tmp)
        if not a.build:subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/SustainedCombatHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_') and k!='MMORPG_HEALTH_FILE'}
        with a.server_log.open('w') as out:
            p=subprocess.Popen(['java','-Xmx512m','-Xlog:gc',f'-Dmmorpg.maxPlayers={a.players}','-Dmmorpg.loopMetrics=true','-cp',str(build),'SustainedCombatHarness',str(port)],stdout=out,stderr=subprocess.STDOUT,env=env)
            try:
                end=time.monotonic()+15
                while 'Game server listening' not in a.server_log.read_text():
                    if p.poll() is not None or time.monotonic()>end:raise RuntimeError('server start failed')
                    time.sleep(.05)
                asyncio.run(run(port,a.players,a.seconds))
            finally:
                p.terminate()
                try:p.wait(timeout=15)
                except subprocess.TimeoutExpired:p.kill();p.wait();raise
        assert not any(x in a.server_log.read_text() for x in ('Exception in thread','OutOfMemoryError','StackOverflowError','\tat ')), 'server exception detected; inspect log'
if __name__=='__main__':main()
