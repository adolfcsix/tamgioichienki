"""Real socket integration tests; requires Java 21 and Python 3."""
import json,socket,subprocess,tempfile,time,threading,os
from contextlib import contextmanager
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def wait_for_listening(proc, log, port, timeout=15):
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  text=log.read_text(encoding='utf-8',errors='replace')
  if proc.poll() is not None:raise RuntimeError('server exited before ready: '+text)
  if f'Game server listening on localhost:{port}' in text.splitlines():return
  time.sleep(.05)
 raise RuntimeError('server readiness timeout: '+log.read_text(encoding='utf-8',errors='replace'))

@contextmanager
def guest_server(build, main_class, port, jvm_args=()):
 # Warmup prints before bind; wait for the actual listening marker, with a bounded deadline.
 env={k:v for k,v in os.environ.items() if not k.startswith('MMORPG_DB_') and k not in ('MMORPG_JDBC_JAR','MMORPG_HEALTH_FILE')}
 with tempfile.TemporaryDirectory(prefix='guest-server-') as tmp:
  log=Path(tmp)/'server.log'
  with log.open('w',encoding='utf-8') as out:
   proc=subprocess.Popen(['java',*jvm_args,'-cp',str(build),main_class,str(port)],cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT)
   try:
    wait_for_listening(proc,log,port)
    yield proc,log
   finally:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    print(log.read_text(encoding='utf-8',errors='replace').strip(),flush=True)

class Client:
 def __init__(self,port,name,race):
  self.s=socket.create_connection(('127.0.0.1',port));self.state={};self.lines=[]
  threading.Thread(target=self.read,daemon=True).start();self.send(f'HELLO|{name}|{race}')
 def read(self):
  try:
   with self.s.makefile('r',encoding='utf-8') as f:
    for line in f:
     if line.startswith('S|'):self.state=json.loads(line[2:])
     else:self.lines.append(line.strip())
  except OSError:pass
 def send(self,line):self.s.sendall((line+'\n').encode())
 def wait(self,fn,timeout=3):
  end=time.monotonic()+timeout
  while time.monotonic()<end:
   if fn(self.state):return self.state
   time.sleep(.025)
  raise AssertionError((self.state,self.lines))
 def x(self):return next(p[3] for p in self.state['players'] if p[0]==self.state['id'])
 def move(self,goal):
  end=time.monotonic()+12
  while abs(self.x()-goal)>20 and time.monotonic()<end:
   self.send(f'INPUT|{1 if goal>self.x() else -1}|0');time.sleep(.05)
  self.send('INPUT|0|0');assert abs(self.x()-goal)<=30,(self.x(),goal)
 def close(self):self.s.shutdown(socket.SHUT_RDWR);self.s.close()
def run(port):
 a=Client(port,'Alpha',0);a.wait(lambda s:bool(s));b=Client(port,'Beta',0);c=Client(port,'Gamma',1);d=Client(port,'Alpha',0)
 try:
  a.wait(lambda s:len(s.get('players',[]))==2);b.wait(lambda s:len(s.get('players',[]))==2);c.wait(lambda s:len(s.get('players',[]))==1)
  d.wait(lambda s:'E|NAME_TAKEN' in d.lines)
  print('PASS login validation, race isolation, shared map',flush=True)
  b.send('ZONE|2');a.wait(lambda s:len(s.get('players',[]))==1);b.wait(lambda s:s.get('zone')==2);b.send('ZONE|1');a.wait(lambda s:len(s.get('players',[]))==2)
  print('PASS zone isolation',flush=True)
  a.send('PORTAL');a.wait(lambda s:'E|NEAR_PORTAL' in a.lines);a.send('QUEST');a.wait(lambda s:'E|NEAR_NPC' in a.lines)
  a.move(210);a.send('QUEST');a.wait(lambda s:s.get('quest')==1)
  # Refresh held input until the server actually reports a flight KI tick.
  end=time.monotonic()+3
  while a.state.get('ki',100)==100 and time.monotonic()<end:
   a.send('INPUT|0|-1');time.sleep(.12)
  a.send('INPUT|0|0');a.wait(lambda s:s.get('ki',100)<100);a.send('BEAN');a.wait(lambda s:s.get('beans')==2 and s.get('ki')==100)
  print('PASS NPC range, quest, flight, recovery',flush=True)
  a.move(1380);a.send('PORTAL');a.wait(lambda s:s.get('map')==1 and len(s.get('mobs',[]))==4)
  a.send('ATTACK|4|1');a.wait(lambda s:'E|OUT_OF_RANGE' in a.lines)
  a.move(340);a.send('ATTACK|1|1');a.wait(lambda s:s.get('mobs',[[0,0,45]])[0][2]==22)
  a.send('ATTACK|1|1');time.sleep(.25);assert a.state['mobs'][0][2]==22
  time.sleep(.45);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==10);time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:s.get('kills')==1 and s.get('power')==10 and s.get('gold')==3)
  a.wait(lambda s:s['mobs'][0][2]==45,timeout=6)
  print('PASS portal, range, damage, cooldown, reward, monster respawn',flush=True)
  a.send('INPUT|0|0');x=a.x();a.send('INPUT|99999|0');time.sleep(.25);assert a.x()-x<=64
  a.send('INPUT|0|0');print('PASS movement bounds',flush=True)
 finally:
  for obj in (a,b,c,d):obj.close()
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as tmp:
  subprocess.run(['javac','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  with guest_server(tmp,'Main',port):run(port)
