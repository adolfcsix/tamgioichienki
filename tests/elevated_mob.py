"""Real TCP with fixture platform placement; movement and attacks are real."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def y(s):return s.get('mobElevations',{}).get('1',280)
def run(port):
    a=SessionClient(port,'HELLO2|Raised|0');b=SessionClient(port,'HELLO|Watcher|0');c=SessionClient(port,'HELLO|Other|0')
    try:
        a.wait(lambda s:s.get('map')==9 and a.y()==220);b.wait(lambda s:s.get('map')==9);c.wait(lambda s:s.get('map')==9 and s['zone']==2)
        a.wait(lambda s:y(s)<280);a.wait(lambda s:y(s)==220 and s['mobs'][0][3]==2,timeout=8)
        b.wait(lambda s:y(s)==220);assert y(c.state)==280
        a.wait(lambda s:s['hp']==90,timeout=3);assert b.state['hp']==100 and c.state['hp']==100
        print('PASS TCP elevated chase, shared height, telegraph and single victim, zone isolation',flush=True)
        a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==63)
        prefix=f"FX|{a.state['id']}|1|0|12|"
        b.wait(lambda _:any(l.startswith(prefix) and l.endswith('|220') for l in b.lines))
        assert not any(l.startswith(prefix) for l in c.lines)
        print('PASS TCP actual-height melee and elevated FX to same room only',flush=True)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2)
        b.wait(lambda s:y(s)==280 and s['mobs'][0][3]==0,timeout=8)
        assert abs(b.state['mobs'][0][1]-360)<=12
        print('PASS TCP zone exit cancels pursuit, descent and bounded return',flush=True)
    finally:
        for client in (a,b,c):
            try:client.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/ElevatedMobHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'ElevatedMobHarness',port):run(port)
