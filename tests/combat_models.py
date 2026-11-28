"""TCP regression for actual advanced rooms whose client model changed."""
from session_combat import SessionClient, ROOT, guest_server
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO|{name}|{race}');clients.append(c);c.wait(lambda s:s.get('map')==9+race);return c
    try:
        a=join('FrogHunter',1);b=join('WatcherFrog',1);c=join('SlimeHunter',2);d=join('WatcherSlime',2)
        for p in clients:
            assert len(p.state['mobs'])==5
            assert all(m[2]==75 and not m[7] for m in p.state['mobs'][:4])
            assert p.state['mobs'][4][2]==120 and p.state['mobs'][4][7]
        a.wait(lambda s:len(s['players'])==2);c.wait(lambda s:len(s['players'])==2)
        print('PASS both combat-model regions preserve normal/elite identities, HP and room isolation',flush=True)
        for p in (a,c):p.wait(lambda s:s['mobs'][0][3]==2 and s['mobs'][0][5]==1)
        for p in (a,c):p.send('ATTACK|1|0')
        for p in clients:p.wait(lambda s:s['mobs'][0][2]==23)
        assert all(p.state['mobs'][4][2]==120 for p in clients)
        time.sleep(.7)
        for p in (a,c):p.send('ATTACK|1|0')
        for p in (a,c):p.wait(lambda s:s['mobs'][0][2]==0 and s['power']==15 and s['gold']==5 and s['potential']==8)
        for p in (b,d):p.wait(lambda s:s['mobs'][0][2]==0);assert p.state['power']==0 and p.state['gold']==0
        print('PASS both regions telegraph, real damage, defeat and one-owner rewards',flush=True)
        for p in clients:p.wait(lambda s:s['mobs'][0][2]==75,timeout=8)
        print('PASS both regions respawn using unchanged combat identity',flush=True)
    finally:
        for p in clients:
            try:p.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CombatModelHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with guest_server(build,'CombatModelHarness',port):run(port)
