"""Real TCP boss phase 2: multiple victims, dodge, isolated rooms, no duplicate damage."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    try:
        for name in ('SweepActor','SweepWatch','SweepSafe','SweepOther'):
            c=SessionClient(port,'HELLO2|'+name+'|0');clients.append(c);c.wait(lambda s:s.get('map')==9)
        a,b,c,d=clients
        def boss(s):return next(m for m in s['mobs'] if m[0]==6)
        a.wait(lambda s:boss(s)[3]==2 and boss(s)[10]==0)
        initial=boss(a.state);assert len(initial)==23 and initial[14]>0 and initial[17]==1 and initial[19]==1
        assert 0<=initial[18]<=700 and initial[15]==initial[1]
        for expected in (188,136,84):
            a.send('ATTACK|6|0');a.wait(lambda s:boss(s)[2]==expected);time.sleep(.63)
        a.wait(lambda s:boss(s)[10]==1,timeout=4)
        assert boss(a.state)[9]==76 and 0<=boss(a.state)[11]<=550
        cast=boss(a.state);assert cast[14]>initial[14] and cast[17]==1 and cast[19]==2
        b.wait(lambda s:boss(s)[14]==cast[14] and boss(s)[17]==1)
        assert boss(b.state)[15:17]==cast[15:17]
        print('PASS real TCP cast identity and locked origin shared across clients',flush=True)
        hp_a=a.state['hp'];hp_b=b.state['hp'];assert hp_b==100
        a.wait(lambda s:s['hp']==hp_a-22);b.wait(lambda s:s['hp']==hp_b-22)
        assert boss(a.state)[14]==cast[14] and boss(a.state)[17]==2 and boss(a.state)[15:17]==cast[15:17]
        assert c.state['hp']==100 and d.state['hp']==100 and all(m[0]!=6 for m in d.state['mobs'])
        time.sleep(.2);assert a.state['hp']==hp_a-22 and b.state['hp']==78
        print('PASS real phase-two sweep damages two clients exactly once; safe distance and other zone unaffected',flush=True)
        a.wait(lambda s:boss(s)[10]==1,timeout=4)
        a.move(278);hp_a=a.state['hp'];b.wait(lambda s:s['hp']==56)
        assert a.state['hp']==hp_a and c.state['hp']==100
        print('PASS original target dodges committed sweep; remaining victim takes damage',flush=True)
    finally:
        for v in clients:
            try:v.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/BossSweepHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'BossSweepHarness',port):run(port)
