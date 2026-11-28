"""Real TCP candidate test with server-only seeded progress, not full quest progression."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c);c.wait(lambda s:s.get('map')==9+race);return c
    try:
        locked=join('FrontierLock',0);a=join('FrontierA',0);b=join('FrontierB',1);c=join('FrontierC',2);z=join('FrontierZone',0)
        locked.send('PORTAL');locked.wait(lambda _: 'E|FRONTIER_LOCKED' in locked.lines)
        a.send('PORTAL|14');a.send('PING');a.wait(lambda _: 'PONG' in a.lines);assert a.state['map']==9
        print('PASS TCP locked gate and client-specified destination rejection',flush=True)
        for cl,r in [(a,0),(b,1),(c,2),(z,0)]:
            cl.send('PORTAL');cl.wait(lambda s:s.get('map')==12+r)
            assert len(cl.state['mobs'])==5 and len(cl.state['platforms'])==3 and len(cl.state['solids'])==2
            assert len(cl.state['players'])==1 and all(len(m)==8 for m in cl.state['mobs'])
            ecology=cl.state['frontierEcology'];assert ecology['guide']['x']==160 and not ecology['guide']['near']
            assert [ecology['species'][str(i)]['role'] for i in range(1,6)]==[0,1,0,2,3]
            assert [m[6] for m in cl.state['mobs']]==[75,85,75,105,120]
            cl.move(160);cl.wait(lambda s:s['frontierEcology']['guide']['near'])
            cl.move(90);cl.wait(lambda s:not s['frontierEcology']['guide']['near'])
        assert a.state['zone']==1 and z.state['zone']==2 and locked.state['map']==9
        assert locked.state['frontierEcology']=={}
        assert len({cl.state['frontierEcology']['guide']['name'] for cl in (a,b,c)})==3
        print('PASS TCP regional guide proximity and distinct authoritative profiles',flush=True)
        print('PASS TCP three public destinations, geometry, combat rooms, race and zone isolation',flush=True)
        token=a.token();a.close();clients.remove(a)
        resumed=SessionClient(port,'RESUME|'+token);clients.append(resumed);resumed.wait(lambda s:s.get('map')==12)
        assert resumed.state['zone']==1 and resumed.state['regionalQuest']['stage']==2
        resumed.move(45);resumed.send('PORTAL');resumed.wait(lambda s:s.get('map')==9)
        assert resumed.state['zone']==1
        print('PASS TCP resume in new region and return portal preserve progression',flush=True)
    finally:
        for cl in clients:
            try:cl.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FrontierHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'FrontierHarness',port):
            run(port)
