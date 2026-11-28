"""Real TCP owner/companion kills and joint contract/achievement progress; fixture targets have 1 HP."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    def event(c, cmd, expected):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+expected in c.lines[n:])
    def entry(s,i):return s['achievements']['entries'][i-1]['progress']
    def kill(c,mid,pet=False):
        c.send(f'PET_ATTACK|{mid}' if pet else f'ATTACK|{mid}|0')
        c.wait(lambda s:any(m[0]==mid and m[2]==0 for m in s['mobs']))
        time.sleep(.7)
    for race in range(3):
        for kind in (1,4):
            c=SessionClient(port,f'HELLO2|Field{race}{kind}|{race}')
            try:
                c.wait(lambda s:s.get('map')==16+race and s.get('fieldContract',{}).get('near') and s.get('petMode')==1)
                day=c.state['fieldContract']['day'];event(c,f'FIELD_CONTRACT|ACCEPT|{day}|{kind}','CONTRACT_ACCEPTED')
                c.wait(lambda s:s['fieldContract']['kind']==kind)
                kill(c,1);assert c.state['fieldContract']['progress']==0 and entry(c.state,9)==1 and entry(c.state,11)==0
                kill(c,4,kind==4);c.wait(lambda s:s['fieldContract']['progress']==1)
                token=c.token();c.close();time.sleep(.25);c=SessionClient(port,'RESUME|'+token)
                c.wait(lambda s:s.get('fieldContract',{}).get('progress')==1)
                c.send('ZONE|2');c.wait(lambda s:s.get('zone')==2)
                if kind==4:c.wait(lambda s:s['petStats']['readyMs']==0)
                kill(c,4,kind==4);c.wait(lambda s:s['fieldContract']['progress']==2)
                assert entry(c.state,9)==3 and entry(c.state,11)==(2 if kind==4 else 0)
                gold,tn=c.state['gold'],c.state['potential']
                event(c,f'FIELD_CONTRACT|CLAIM|{day}|{kind}','CONTRACT_REWARDED')
                c.wait(lambda s:s['fieldContract']['claimed'] and s['gold']==gold+6 and s['potential']==tn+3 and entry(s,17)==1)
                event(c,f'FIELD_CONTRACT|CLAIM|{day}|{kind}','CONTRACT_DONE')
                assert entry(c.state,17)==1 and c.state['gold']==gold+6
                print(f'PASS TCP race {race} kind {kind}: wrong objective excluded, real kills, resume, zone, achievement, exact payout and replay',flush=True)
            finally:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FieldCombatHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'FieldCombatHarness',port):run(port)
