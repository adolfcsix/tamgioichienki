"""TCP integration with test-only unlocked maps, attack level, and reduced mob HP."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(name):
        c=SessionClient(port,'HELLO2|'+name+'|0');clients.append(c);c.wait(lambda s:s.get('map')==12);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def kill(c,id):
        for _ in range(6):
            m=c.state['mobs'][id-1]
            if m[2]==0:return
            c.move(m[1]);c.send(f'ATTACK|{id}|0');time.sleep(.75)
        assert c.state['mobs'][id-1][2]==0,'kill failed'
    try:
        a=join('SampleHero');b=join('SampleOther');b.wait(lambda s:s.get('zone')==2)
        a.wait(lambda s:s['frontierQuest']['stage']==2)
        event(a,'FRONTIER_SIDE|ACCEPT|0','FRONTIER_SIDE_ACCEPTED');a.wait(lambda s:s['frontierQuest']['side']['stage']==1)
        event(b,'FRONTIER_SIDE|ACCEPT|0','FRONTIER_SIDE_ACCEPTED');b.wait(lambda s:s['frontierQuest']['side']['stage']==1)
        event(a,'FRONTIER_SIDE|CLAIM|1','FRONTIER_QUEST_INCOMPLETE')
        kill(a,2);a.wait(lambda s:s['frontierQuest']['side']['samples']==1)
        assert b.state['frontierQuest']['side']['samples']==0 and a.state['frontierQuest']['stage']==2
        event(a,'FRONTIER_SIDE|CLAIM|1','FRONTIER_QUEST_FAR')
        print('PASS TCP sample credit, zone isolation and remote claim rejection',flush=True)
        token=a.token();a.close();clients.remove(a);time.sleep(.35)
        r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:s.get('frontierQuest',{}).get('side',{}).get('samples')==1)
        assert r.state['frontierQuest']['side']['stage']==1
        r.move(160);r.wait(lambda s:s['frontierEcology']['guide']['near'])
        event(r,'FRONTIER_SIDE|CLAIM|1','FRONTIER_QUEST_INCOMPLETE')
        event(r,'FRONTIER_SIDE|ACCEPT|0','FRONTIER_QUEST_STALE')
        print('PASS TCP resume preserves samples, incomplete claim and stale replay rejected',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FrontierSamplesHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'FrontierSamplesHarness',port):run(port)
