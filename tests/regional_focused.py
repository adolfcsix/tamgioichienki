"""Real socket commands on deliberately seeded prerequisites; not a full tutorial playthrough."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(name):
        c=SessionClient(port,'HELLO2|'+name+'|0');clients.append(c);c.wait(lambda s:s.get('quest')==5);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    try:
        a=join('EliteFixture'); b=join('ClaimFixture'); c=join('AcceptFixture')
        event(c,'REGIONAL_QUEST|ACCEPT','REGIONAL_ACCEPTED');c.wait(lambda s:s['regionalQuest']['stage']==1)
        event(c,'REGIONAL_QUEST|CLAIM','REGIONAL_INCOMPLETE')
        event(b,'REGIONAL_QUEST|CLAIM','REGIONAL_REWARDED');b.wait(lambda s:s['regionalQuest']['stage']==2 and s['gold']==25 and s['potential']==15)
        event(b,'REGIONAL_QUEST|CLAIM','REGIONAL_DONE');assert b.state['gold']==25
        print('PASS TCP accept, premature claim, valid claim, duplicate rejection (seeded prerequisites)',flush=True)
        assert a.state['map']==9 and len(a.state['mobs'])==5 and a.state['mobs'][4][6:]==[120,True]
        event(a,'REGIONAL_QUEST|CLAIM','NEAR_NPC')
        def kill(id):
            for _ in range(8):
                m=a.state['mobs'][id-1]
                if m[2]==0:return
                if a.state['hp']<65:a.send('BEAN');time.sleep(.25)
                a.move(m[1]);a.send(f'ATTACK|{id}|0');time.sleep(.72)
                assert a.state['map']==9
            raise AssertionError('mob not defeated')
        kill(5);a.wait(lambda s:s['regionalQuest']['elite']==1)
        assert a.state['gold']==9 and a.state['power']==25 and a.state['potential']==12
        kill(4);kill(3);a.wait(lambda s:s['regionalQuest']=={'stage':1,'normal':2,'elite':1})
        assert a.state['gold']==19 and a.state['power']==55 and a.state['potential']==28
        assert c.state['regionalQuest']=={'stage':1,'normal':0,'elite':0}
        print('PASS TCP real elite and normal combat, exact rewards, isolated quest state and remote rejection',flush=True)
        token=a.token();a.close();time.sleep(.35)
        r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(bool)
        assert r.state['regionalQuest']=={'stage':1,'normal':2,'elite':1} and r.state['map']==9
        print('PASS TCP regional progress survives resume',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/RegionalQuestHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'RegionalQuestHarness',port):run(port)
