"""Network acceptance using pre-seeded legacy milestones; real commands for new progress."""
from session_combat import SessionClient, ROOT
import socket, subprocess, time, tempfile

def run(port):
    def event(c,cmd,expected):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+expected in c.lines[n:])
    def entry(s,i): return s['achievements']['entries'][i-1]
    for race in range(3):
        c=SessionClient(port,f'HELLO2|Title{race}|{race}'); observer=None
        try:
            c.wait(lambda s:s.get('map')==16+race and len(s.get('drops',[]))>=7 and s.get('achievements',{}).get('fame',0)>=50)
            observer=SessionClient(port,f'HELLO2|Observe{race}|{race}')
            observer.wait(lambda s:len(s.get('players',[]))==2)
            event(c,'TITLE|18','TITLE_LOCKED');event(c,'TITLE|999','TITLE_INVALID')
            gold,tn=c.state['gold'],c.state['potential']
            event(c,'TITLE|2','TITLE_SELECTED');c.wait(lambda s:s['achievements']['titleId']==2)
            title=c.state['achievements']['title'];pid=c.state['id']
            observer.wait(lambda s:any(p[0]==pid and p[10]==title for p in s['players']))
            event(c,'TITLE|2','TITLE_UNCHANGED');assert c.state['gold']==gold and c.state['potential']==tn
            day=c.state['fieldContract']['day'];event(c,f'FIELD_CONTRACT|ACCEPT|{day}|3','CONTRACT_ACCEPTED')
            for drop in [d for d in c.state['drops'] if d[2]==pid]:
                event(c,f'PICKUP|{drop[0]}','ITEM_PICKED');c.wait(lambda s:all(d[0]!=drop[0] for d in s['drops']))
            ticket=c.state['materials']['ticket'];event(c,'CRAFT|STONE|'+ticket,'CRAFT_OK');c.wait(lambda s:entry(s,12)['progress']==1)
            event(c,'CRAFT|STONE|'+ticket,'CRAFT_STALE')
            event(c,f'FIELD_CONTRACT|CLAIM|{day}|3','CONTRACT_REWARDED');c.wait(lambda s:entry(s,17)['progress']==1)
            event(c,f'FIELD_CONTRACT|CLAIM|{day}|3','CONTRACT_DONE')
            token=c.token();c.close();time.sleep(.25);c=SessionClient(port,'RESUME|'+token)
            c.wait(lambda s:s.get('achievements',{}).get('titleId')==2 and entry(s,12)['progress']==1 and entry(s,17)['progress']==1)
            event(c,'TITLE|0','TITLE_SELECTED');c.wait(lambda s:s['achievements']['titleId']==0)
            observer.wait(lambda s:any(p[0]==pid and p[10]=='' for p in s['players']))
            print(f'PASS TCP race {race}: legacy, locked/invalid, public title, replay, live craft/contract, resume, hide',flush=True)
        finally:
            c.close()
            if observer:observer.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryTrialsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryTrialsHarness',port):run(port)
