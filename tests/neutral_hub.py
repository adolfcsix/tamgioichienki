"""TCP acceptance for the shared safe room, using test-only seeded prerequisites."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);return c
    try:
        locked=join('HELLO2|HubLocked|0');locked.wait(lambda s:s.get('zone')==2)
        locked.send('PORTAL');locked.wait(lambda _:'E|HUB_LOCKED' in locked.lines)
        group=[]
        for race in range(3):
            c=join(f'HELLO2|HubRace{race}|{race}');c.wait(lambda s:s.get('quest')==5 and s.get('zone')==2)
            c.send('PORTAL|15');c.send('PING');c.wait(lambda _:'PONG' in c.lines);assert c.state['map']==race*2
            c.send('PORTAL');c.wait(lambda s:s.get('map')==15);group.append(c)
            assert c.state['zone']==1 and c.state['neutralHub']['safe'] and not c.state['mobs'] and not c.state['drops']
        for c in group:c.wait(lambda s:len(s['players'])==3)
        assert len(locked.state['players'])==1
        print('PASS TCP locked entry, arbitrary target rejection, three races share one safe room',flush=True)
        c=group[0];before=(c.state['hp'],c.state['ki'],c.state['gold'])
        for cmd,event in [('ATTACK|1|1','HUB_SAFE'),('PET_ATTACK|1','HUB_SAFE'),('ZONE|2','HUB_ZONE'),('HUB_INFO','HUB_FAR')]:
            c.send(cmd);c.wait(lambda _:f'E|{event}' in c.lines)
        assert (c.state['hp'],c.state['ki'],c.state['gold'])==before
        c.move(720);c.wait(lambda s:s['neutralHub']['guideNear']);c.send('HUB_INFO');c.wait(lambda _:'E|HUB_WELCOME' in c.lines)
        token=c.token();c.close();group[1].wait(lambda s:len(s['players'])==2)
        c=join('RESUME|'+token);c.wait(lambda s:s.get('map')==15 and s.get('zone')==1);group[0]=c
        for race,c in enumerate(group):
            c.move(1380);c.wait(lambda s:s['worldNavigation']['right']['near']);c.send('PORTAL');c.wait(lambda s:s.get('map')==race*2 and s.get('zone')==2)
        print('PASS TCP combat and zone guards, guide, resume and return to original village/zone',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/NeutralHubHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'NeutralHubHarness',port):run(port)
