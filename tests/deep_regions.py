"""Real TCP map access, room isolation, resume and return. Fixture seeds prerequisites only."""
from session_combat import SessionClient, ROOT
import subprocess, socket, tempfile, time

def run(port):
    clients=[]
    def join(message):
        c=SessionClient(port,message);clients.append(c);return c
    try:
        locked=join('HELLO2|DeepLock|0');locked.wait(lambda s:s.get('map')==12)
        locked.send('PORTAL');locked.wait(lambda _:'E|DEEP_LOCKED' in locked.lines)
        assert locked.state['map']==12
        print('PASS TCP locked power gate',flush=True)
        for race in range(3):
            a=join(f'HELLO2|DeepHero{race}|{race}');a.wait(lambda s:s.get('map')==12+race)
            a.send(f'PORTAL|{16+(race+1)%3}');a.send('PING');a.wait(lambda _:'PONG' in a.lines);assert a.state['map']==12+race
            a.send('PORTAL');a.wait(lambda s:s.get('map')==16+race)
            assert a.state['zone']==2 and len(a.state['mobs'])==6 and len(a.state['platforms'])==3 and len(a.state['solids'])==2
            assert 'guide' not in a.state['frontierEcology'] and len(a.state['frontierEcology']['species'])==5
            token=a.token();a.close();time.sleep(.3);b=join('RESUME|'+token);b.wait(lambda s:s.get('map')==16+race)
            b.send('ZONE|1');b.wait(lambda s:s.get('zone')==1);assert len(b.state['mobs'])==5
            b.move(40);b.send('PORTAL');b.wait(lambda s:s.get('map')==12+race);assert b.state['zone']==1
            print(f'PASS TCP race {race}: gate, target injection rejection, terrain, resume, zone change and return',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DeepRegionsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DeepRegionsHarness',port):run(port)
