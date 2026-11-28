"""64 simultaneous guests over loopback, not a production capacity benchmark."""
import asyncio,json,os,socket,statistics,subprocess,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Client:
 def __init__(self,r,w):
  self.r,self.w=r,w;self.state={};self.frames=0;self.pongs=0;self.task=asyncio.create_task(self.read())
 async def read(self):
  while line:=await self.r.readline():
   if line.startswith(b'S|'):self.state=json.loads(line[2:]);self.frames+=1
   elif line==b'PONG\n':self.pongs+=1
 def send(self,s):self.w.write((s+'\n').encode())
 async def close(self):
  self.w.close();await self.w.wait_closed();self.task.cancel();await asyncio.gather(self.task,return_exceptions=True)
async def wait(fn,seconds=10):
 end=time.monotonic()+seconds
 while not fn():
  if time.monotonic()>end:raise AssertionError('condition timed out')
  await asyncio.sleep(.025)
async def run(port):
 cs=[]
 try:
  for i in range(64):
   c=Client(*(await asyncio.open_connection('127.0.0.1',port,limit=262144)));cs.append(c);c.send(f'HELLO|Load{i:02}|0')
  await wait(lambda:all(len(c.state.get('players',[]))==64 for c in cs))
  assert len({c.state['id'] for c in cs})==64
  print('PASS 64 simultaneous guests with consistent room membership',flush=True)
  r,w=await asyncio.open_connection('127.0.0.1',port)
  try:
   w.write(b'HELLO|Overflow|0\n');await w.drain();assert await asyncio.wait_for(r.readline(),3)==b'E|SERVER_FULL\n'
  finally:w.close();await w.wait_closed()
  print('PASS 65th login rejected',flush=True)
  initial=[c.frames for c in cs];start=time.monotonic()
  for step in range(25):
   for c in cs:
    c.send(f'INPUT|{1 if step%2==0 else -1}|0')
    if step%5==0:c.send('PING')
   await asyncio.sleep(.2)
  await wait(lambda:all(c.pongs==5 for c in cs))
  deltas=[c.frames-n for c,n in zip(cs,initial)]
  assert all(not c.task.done() and len(c.state['players'])==64 and d>=20 for c,d in zip(cs,deltas))
  print('PASS concurrent movement and 320 ping replies',flush=True)
  print(f'METRICS duration_s={time.monotonic()-start:.2f} snapshots_total={sum(deltas)} min={min(deltas)} median={statistics.median(deltas)} max={max(deltas)}',flush=True)
  for c in cs[:32]:c.send('ZONE|2')
  await wait(lambda:all(c.state.get('zone')==(2 if i<32 else 1) and len(c.state.get('players',[]))==32 for i,c in enumerate(cs)))
  ids={c.state['id'] for c in cs[:32]}
  assert all({p[0] for p in c.state['players']}==ids for c in cs[:32]);assert all(not ({p[0] for p in c.state['players']}&ids) for c in cs[32:])
  print('PASS concurrent zone changes remain isolated',flush=True)
 finally:await asyncio.gather(*(c.close() for c in cs),return_exceptions=True)
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as build:
  subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  from integration import guest_server
  with guest_server(build,'Main',port):asyncio.run(run(port))
