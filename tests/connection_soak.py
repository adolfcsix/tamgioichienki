"""Local guest soak; real slow-reader TCP backpressure, reconnect churn, expired tokens."""
import argparse, asyncio, json, os, socket, subprocess, tempfile, time
from pathlib import Path
from multiplayer_load import Client, wait, ROOT
class Session(Client):
    def __init__(self,r,w):
        self.token=None;self.events=[];super().__init__(r,w)
    async def read(self):
        while line:=await self.r.readline():
            if line.startswith(b'S|'):self.state=json.loads(line[2:]);self.frames+=1
            elif line==b'PONG\n':self.pongs+=1
            elif line.startswith(b'SESSION|'):self.token=line.decode().strip().split('|')[1]
            elif line.startswith(b'E|'):self.events.append(line.decode().strip())
async def run(port, seconds, log, count):
    cs=[];slow_w=None;expire=None
    async def connect(command):
        c=Session(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)));c.send(command);return c
    try:
        for i in range(count-2):cs.append(await connect(f'HELLO2|Soak{i:02}|0'))
        expire=await connect('HELLO2|ExpireMe|0')
        sock=socket.socket();sock.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,4096);sock.setblocking(False)
        await asyncio.get_running_loop().sock_connect(sock,('127.0.0.1',port))
        slow_r,slow_w=await asyncio.open_connection(sock=sock,limit=4096)
        slow_w.write(b'HELLO2|SlowRead|0\n');await slow_w.drain()
        welcome=await asyncio.wait_for(slow_r.readline(),3);session=await asyncio.wait_for(slow_r.readline(),3)
        assert welcome.startswith(b'WELCOME|') and session.startswith(b'SESSION|')
        slow_id=int(welcome.split(b'|')[1]);slow_token=session.decode().strip().split('|')[1]
        slow_w.transport.pause_reading()
        await wait(lambda:all(c.token and len(c.state.get('players',[]))==count for c in cs) and expire.token and expire.state)
        print(f'PASS {count} guest sessions, one paused TCP reader',flush=True)
        expired_token=expire.token;expired_id=expire.state['id'];await expire.close();expire=None
        await wait(lambda:all(expired_id not in {p[0] for p in c.state['players']} for c in cs))
        start=time.monotonic();next_churn=10;churn=0;ping_sent=0;ping_received=0;slow_recovered=False
        while time.monotonic()-start<seconds:
            expected=[(c,c.pongs+1) for c in cs]
            for c in cs:c.send('PING');c.send('INPUT|0|0')
            ping_sent+=len(cs)
            await wait(lambda:all(c.pongs>=n for c,n in expected))
            if not slow_recovered:
                if slow_w is not None:
                    try:slow_w.write(b'PING\n');await slow_w.drain()
                    except (OSError,ConnectionError):pass
                if all(slow_id not in {p[0] for p in c.state['players']} for c in cs):
                    assert 'PEER_WRITE_TIMEOUT' in log.read_text(),'slow reader did not hit write watchdog'
                    slow_w.close();slow_w=None
                    resumed=await connect('RESUME|'+slow_token);cs.append(resumed)
                    await wait(lambda:resumed.token and resumed.state.get('id')==slow_id)
                    assert resumed.token!=slow_token;slow_recovered=True
                    print(f'PASS blocked TCP write disconnected and resumed same identity after {time.monotonic()-start:.2f}s',flush=True)
            if time.monotonic()-start>=next_churn:
                i=churn%(count-2);c=cs[i];token=c.token;pid=c.state['id'];before=c.state.copy();ping_received+=c.pongs;await c.close()
                observer=cs[(i+1)%(count-2)];await wait(lambda:pid not in {p[0] for p in observer.state['players']})
                replacement=await connect('RESUME|'+token);cs[i]=replacement
                await wait(lambda:replacement.token and replacement.state.get('id')==pid)
                assert replacement.token!=token and all(replacement.state[k]==before[k] for k in ('gold','power','quest','map','zone'))
                replay=await connect('RESUME|'+token)
                try:await wait(lambda:'E|RESUME_INVALID' in replay.events)
                finally:await replay.close()
                churn+=1;next_churn+=10
            await asyncio.sleep(1)
        assert slow_recovered and churn>=5
        ping_received+=sum(c.pongs for c in cs);assert ping_received==ping_sent,(ping_received,ping_sent)
        assert all(not c.task.done() for c in cs)
        print(f'PASS {churn} reconnects with rotated tokens and replay rejection; {ping_received}/{ping_sent} PONGs',flush=True)
        late=await connect('RESUME|'+expired_token)
        try:await wait(lambda:'E|RESUME_INVALID' in late.events)
        finally:await late.close()
        fresh=await connect('HELLO2|ExpireMe|0');cs.append(fresh)
        await wait(lambda:fresh.token and fresh.state and fresh.state.get('id')!=expired_id)
        print('PASS expired resume token rejected and old name released',flush=True)
        print(f'METRICS duration_s={time.monotonic()-start:.2f} reconnects={churn} live={len(cs)}',flush=True)
    finally:
        if slow_w:slow_w.close()
        if expire:await expire.close()
        await asyncio.gather(*(c.close() for c in cs),return_exceptions=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seconds',type=int,default=65);ap.add_argument('--players',type=int,choices=[64,128],default=64);ap.add_argument('--server-log',type=Path,required=True);a=ap.parse_args()
    if a.seconds<65:ap.error('at least 65 seconds needed for resume expiry')
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/SlowReaderHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_')}
        with a.server_log.open('w') as output:
            p=subprocess.Popen(['java','-Xmx512m','-Xlog:gc',f'-Dmmorpg.maxPlayers={a.players}','-Dmmorpg.loopMetrics=true','-cp',build,'SlowReaderHarness',str(port)],stdout=output,stderr=subprocess.STDOUT,env=env)
            try:
                end=time.monotonic()+10
                while 'Game server listening' not in a.server_log.read_text():
                    if p.poll() is not None or time.monotonic()>end:raise RuntimeError('server failed to start')
                    time.sleep(.05)
                asyncio.run(run(port,a.seconds,a.server_log,a.players))
            finally:p.terminate();p.wait(timeout=5)
