"""Three races, shared Boss and quest credit through genuine TCP commands."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c);c.wait(lambda s:s.get('map')==12+race);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def stage(s):return s.get('frontierQuest',{}).get('boss',{}).get('stage',-1)
    def boss(s):return next(m for m in s['mobs'] if m[0]==6)
    try:
        a,b,c=[join('Expedition'+str(r),r) for r in range(3)]
        for x in clients:
            event(x,'FRONTIER_BOSS|ACCEPT|0','FRONTIER_BOSS_ACCEPTED');x.wait(lambda s:stage(s)==1)
            event(x,'FRONTIER_BOSS|TRAVEL|1','FRONTIER_BOSS_TRAVEL');x.wait(lambda s:s.get('map')==9 and s.get('zone')==2)
        event(b,'ZONE|1','FRONTIER_BOSS_ZONE')
        a.wait(lambda s:len(s['players'])==3)
        print('PASS TCP three races enter shared boss zone; visitor cannot switch zones',flush=True)
        # Only a and b contribute. c is a nearby observer.
        for x in clients:x.move(215)
        for x in (a,b,a,b,a):
            if x.state['hp']<70:x.send('BEAN');x.wait(lambda s:s['hp']>=70)
            old=boss(x.state)[2];x.send('ATTACK|6|0');x.wait(lambda s:boss(s)[2]<old);time.sleep(.7)
        a.wait(lambda s:stage(s)==2);b.wait(lambda s:stage(s)==2);assert stage(c.state)==1
        token=b.token();b.close();clients.remove(b);time.sleep(.3)
        r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:stage(s)==2 and s['map']==9)
        r.move(40);r.wait(lambda s:s['frontierQuest']['boss']['returnNear']);event(r,'FRONTIER_BOSS|RETURN|2','FRONTIER_BOSS_TRAVEL');r.wait(lambda s:s['map']==13)
        before=r.state['gold'];event(r,'FRONTIER_BOSS|CLAIM|2','FRONTIER_BOSS_REWARDED');r.wait(lambda s:stage(s)==3 and s['gold']==before+40)
        event(r,'FRONTIER_BOSS|CLAIM|2','FRONTIER_QUEST_STALE')
        print('PASS TCP shared credit, observer excluded, resume, correct return and one-time reward',flush=True)
    finally:
        for x in clients:
            try:x.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FrontierBossHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'FrontierBossHarness',port):run(port)
