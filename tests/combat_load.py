"""64 real guest sockets, shared Boss combat and isolated ordinary mobs; local-only benchmark."""
import asyncio,json,os,socket,subprocess,tempfile,time,statistics,threading
from multiplayer_load import Client,wait,ROOT
class CombatClient(Client):
 def __init__(self,r,w):
  self.rewards=0;self.hits=0;super().__init__(r,w)
 async def read(self):
  while line:=await self.r.readline():
   if line.startswith(b'S|'):self.state=json.loads(line[2:]);self.frames+=1
   elif line==b'PONG\n':self.pongs+=1
   elif line==b'E|BOSS_REWARD\n':self.rewards+=1
   elif line.startswith(b'HIT|6|'):self.hits+=1

def boss(c):return next((m for m in c.state.get('mobs',[]) if m[0]==6),[0,0,-1])
async def run(port):
 cs=[]
 try:
  for i in range(64):
   c=CombatClient(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)));cs.append(c);c.send(f'HELLO2|Raid{i:02}|0')
  await wait(lambda:all(c.state.get('map')==9 and c.state.get('zone')==(2 if i<32 else 1) and len(c.state.get('players',[]))==32 for i,c in enumerate(cs)))
  raid=cs[:32];others=cs[32:];ids={c.state['id'] for c in raid}
  assert all({p[0] for p in c.state['players']}==ids for c in raid) and all(not ({p[0] for p in c.state['players']}&ids) and boss(c)[2]==-1 for c in others)
  print('PASS 64 real guest sockets across two isolated combat zones',flush=True)
  for c in raid[:10]:c.send('ATTACK|6|0')
  await wait(lambda:all(boss(c)[2]==120 for c in raid))
  await wait(lambda:all(boss(c)[10]==1 for c in raid),8)
  before=[c.state['hp'] for c in raid]
  await wait(lambda:all(c.state['hp']<=max(0,h-22) for c,h in zip(raid,before)),4)
  assert all(c.rewards==0 for c in cs)
  print('PASS committed phase-two Boss sweep hits 32 in-range guests before payout',flush=True)
  for c in raid[:10]:c.send('ATTACK|6|0')
  await wait(lambda:all(boss(c)[2]==0 for c in raid) and sum(c.rewards for c in raid)==10)
  assert all(c.rewards==1 and c.hits==2 for c in raid[:10]);assert all(c.rewards==0 for c in cs[10:])
  assert sum(c.state['gold'] for c in raid)==20 and sum(c.state['potential'] for c in raid)==20 and sum(c.state['power'] for c in raid)==40
  print('PASS 20 authoritative Boss hits, ten eligible payouts, exact reward pools; observers and other zone excluded',flush=True)
  start=time.monotonic();frames=[c.frames for c in cs]
  for step in range(30):
   for c in cs:c.send('PING');c.send('INPUT|0|0')
   if step%2==0:
    for c in others:c.send('ATTACK|1|0')
   await asyncio.sleep(.5)
  await wait(lambda:all(c.pongs==30 for c in cs))
  assert all(not c.task.done() for c in cs);assert all(c.rewards<=1 for c in cs)
  deltas=[c.frames-n for c,n in zip(cs,frames)]
  assert min(deltas)>=100
  print('PASS sustained 15-second input/attack traffic, 1920 PONG replies and no duplicate Boss reward',flush=True)
  print(f'METRICS duration_s={time.monotonic()-start:.2f} snapshots_total={sum(deltas)} min={min(deltas)} median={statistics.median(deltas)} max={max(deltas)}',flush=True)
 finally:await asyncio.gather(*(c.close() for c in cs),return_exceptions=True)
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as build:
  subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CombatLoadHarness.java')],check=True)
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  from integration import guest_server
  with guest_server(build,'CombatLoadHarness',port,('-Dmmorpg.loopMetrics=true',)):
   asyncio.run(run(port))
