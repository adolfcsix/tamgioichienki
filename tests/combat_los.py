"""TCP test with fixture placement on an existing solid; attacks/movement are real."""
from integration import ROOT
from session_combat import SessionClient
import socket, subprocess, tempfile, time

def run(port):
    a=SessionClient(port,'HELLO|RayTest|0');b=SessionClient(port,'HELLO|RayWatch|0')
    try:
        a.wait(lambda s:s.get('map')==1 and a.y()==120);b.wait(lambda s:s.get('map')==1)
        a.wait(lambda s:len(s['mobs'])==4)
        before=a.state.copy();a.send('ATTACK|3|1');a.wait(lambda _: 'E|ATTACK_BLOCKED' in a.lines)
        time.sleep(.25)
        assert a.state['ki']==before['ki'] and a.state['skillReadyMs']==0
        assert a.state['mobs'][2][2]==45 and a.state['gold']==before['gold']
        assert not any(l.startswith(('FX|','HIT|')) for l in a.lines+b.lines)
        print('PASS TCP blocked in-range bolt consumes no KI or cooldown, no damage/reward/FX',flush=True)
        # Walk over the edge, land below the solid, then immediately use same skill.
        a.move(850);a.wait(lambda s:a.y()==280)
        a.send('ATTACK|3|1');a.wait(lambda s:s['mobs'][2][2]==22)
        b.wait(lambda _:any(l.startswith('FX|') for l in b.lines))
        assert a.state['ki']==88
        print('PASS TCP unobstructed bolt after landing, damage, KI and shared FX unchanged',flush=True)
    finally:
        for c in (a,b):
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/LineOfSightHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'LineOfSightHarness',port):run(port)
