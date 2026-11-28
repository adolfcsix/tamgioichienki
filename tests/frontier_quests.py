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
        a=join('FrontierQuest');b=join('FrontierOther')
        event(a,'FRONTIER_QUEST|ACCEPT|0','FRONTIER_QUEST_ACCEPTED');a.wait(lambda s:s['frontierQuest']['stage']==1)
        event(a,'FRONTIER_QUEST|CLAIM|1','FRONTIER_QUEST_INCOMPLETE')
        kill(a,1);a.wait(lambda s:s['frontierQuest']['first']==1)
        kill(a,3);a.wait(lambda s:s['frontierQuest']['first']==2)
        kill(a,2);a.wait(lambda s:s['frontierQuest']['ready'])
        assert b.state['frontierQuest']['stage']==0 and b.state['frontierQuest']['first']==0
        event(a,'FRONTIER_QUEST|CLAIM|1','FRONTIER_QUEST_FAR')
        print('PASS TCP real kills, objective isolation and remote claim rejection',flush=True)
        a.move(160);a.wait(lambda s:s['frontierEcology']['guide']['near']);gold=a.state['gold'];potential=a.state['potential']
        event(a,'FRONTIER_QUEST|CLAIM|1','FRONTIER_QUEST_REWARDED');a.wait(lambda s:s['frontierQuest']['stage']==2)
        event(a,'FRONTIER_QUEST|CLAIM|1','FRONTIER_QUEST_STALE');assert a.state['gold']==gold+20 and a.state['potential']==potential+12
        event(a,'FRONTIER_QUEST|ACCEPT|2','FRONTIER_QUEST_ACCEPTED');a.wait(lambda s:s['frontierQuest']['stage']==3)
        print('PASS TCP claim once, stale replay rejection and chapter unlock',flush=True)
        token=a.token();a.close();clients.remove(a);time.sleep(.35)
        r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:s.get('frontierQuest',{}).get('stage')==3)
        assert r.state['gold']==gold+20 and r.state['map']==12
        print('PASS TCP resume preserves chapter and reward',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FrontierQuestHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'FrontierQuestHarness',port):run(port)
