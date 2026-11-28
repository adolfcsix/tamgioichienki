"""TCP with unlocked character and owned drops seeded by existing harness."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    def event(c,cmd,expected):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+expected in c.lines[n:])
    for race in range(3):
        for kind in (2,3):
            c=SessionClient(port,f'HELLO2|Contract{race}{kind}|{race}')
            try:
                c.wait(lambda s:s.get('map')==16+race and len(s.get('drops',[]))>=7 and s.get('fieldContract',{}).get('near'))
                day=c.state['fieldContract']['day']
                event(c,f'FIELD_CONTRACT|ACCEPT|{day-1}|{kind}','CONTRACT_STALE')
                event(c,f'FIELD_CONTRACT|ACCEPT|{day}|4','CONTRACT_PET_REQUIRED')
                event(c,f'FIELD_CONTRACT|ACCEPT|{day}|{kind}','CONTRACT_ACCEPTED')
                c.wait(lambda s:s['fieldContract']['kind']==kind)
                event(c,f'FIELD_CONTRACT|ACCEPT|{day}|1','CONTRACT_ACTIVE')
                event(c,f'FIELD_CONTRACT|CLAIM|{day}|{kind}','CONTRACT_INCOMPLETE')
                for d in list(c.state['drops']):
                    event(c,f'PICKUP|{d[0]}','ITEM_PICKED');c.wait(lambda s:all(a[0]!=d[0] for a in s['drops']))
                if kind==3:
                    assert c.state['fieldContract']['progress']==0
                    t=c.state['materials']['ticket'];event(c,'CRAFT|STONE|'+t,'CRAFT_OK');c.wait(lambda s:s['fieldContract']['progress']==1)
                    event(c,'CRAFT|STONE|'+t,'CRAFT_STALE')
                else:assert c.state['fieldContract']['progress']==3
                gold=c.state['gold'];potential=c.state['potential']
                event(c,f'FIELD_CONTRACT|CLAIM|{day}|{kind}','CONTRACT_REWARDED')
                c.wait(lambda s:s['fieldContract']['claimed'] and s['gold']==gold+6 and s['potential']==potential+3)
                token=c.token();c.close();time.sleep(.25);c=SessionClient(port,'RESUME|'+token)
                c.wait(lambda s:s.get('fieldContract',{}).get('claimed'))
                event(c,f'FIELD_CONTRACT|CLAIM|{day}|{kind}','CONTRACT_DONE')
                assert c.state['gold']==gold+6 and c.state['potential']==potential+3
                print(f'PASS TCP race {race} kind {kind}: real pickups/craft, stale, one contract, exact payout, resume',flush=True)
            finally:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryTrialsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryTrialsHarness',port):run(port)
