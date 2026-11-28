"""Server-owned route guide; test harness seeds prerequisites."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c)
        c.wait(lambda s:s.get('map')==9+race and 'worldNavigation' in s);return c
    try:
        locked=join('FrontierLock',0)
        nav=locked.state['worldNavigation'];assert nav['access'][12]==1 and nav['right']=={'map':12,'locked':True,'near':True}
        locked.send('PORTAL');locked.wait(lambda _:'E|FRONTIER_LOCKED' in locked.lines)
        print('PASS TCP locked route matches authoritative rejection',flush=True)
        for race in range(3):
            c=join('NavRace'+str(race),race);nav=c.state['worldNavigation']
            assert len(nav['access'])==19 and nav['race']==race and nav['home']==6+race
            assert nav['access'][12+race]==2 and nav['access'][12+(race+1)%3]==0 and nav['right']=={'map':12+race,'locked':False,'near':True}
            c.send('PORTAL|'+str(12+(race+1)%3));c.send('PING');c.wait(lambda _:'PONG' in c.lines);assert c.state['map']==9+race
            c.send('PORTAL');c.wait(lambda s:s.get('map')==12+race)
            assert c.state['worldNavigation']['left']=={'map':9+race,'locked':False,'near':False} and c.state['worldNavigation']['right']=={'map':16+race,'locked':True,'near':False}
            c.move(40);c.wait(lambda s:s['worldNavigation']['left']['near']);c.send('PORTAL');c.wait(lambda s:s.get('map')==9+race)
        print('PASS TCP all three routes, foreign target injection rejected, guidance updates on return',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FrontierHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'FrontierHarness',port):run(port)
