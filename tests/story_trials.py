"""Production TCP pickup, delivery, craft, final claim and resume. Fixtures seed completed campaign and, separately, completed dungeon."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    def event(c,cmd,expected):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+expected in c.lines[n:])
    for race in range(3):
        c=SessionClient(port,f'HELLO2|TrialHero{race}|{race}')
        try:
            c.wait(lambda s:s.get('map')==16+race and len(s.get('drops',[]))==7)
            event(c,'STORY_TRIAL|CLAIM|0','TRIAL_MATERIAL_LOW')
            for d in list(c.state['drops']):
                c.send(f'PICKUP|{d[0]}');c.wait(lambda s:all(a[0]!=d[0] for a in s['drops']))
            assert [i['count'] for i in c.state['materials']['items']]==[4,2,1,0]
            event(c,'STORY_TRIAL|CLAIM|0','TRIAL_DELIVERED');c.wait(lambda s:s['storyTrials']['stage']==1)
            assert [i['count'] for i in c.state['materials']['items']]==[2,1,1,0]
            event(c,'STORY_TRIAL|CLAIM|0','TRIAL_STALE');event(c,'STORY_TRIAL|CLAIM|1','TRIAL_ACTION_REQUIRED')
            t=c.state['materials']['ticket'];event(c,'CRAFT|STONE|'+t,'CRAFT_OK');c.wait(lambda s:s['storyTrials']['stage']==2)
            assert c.state['gold']==18 and c.state['stones']==2 and all(i['count']==0 for i in c.state['materials']['items'])
            event(c,'CRAFT|STONE|'+t,'CRAFT_STALE');event(c,'STORY_TRIAL|CLAIM|2','TRIAL_ACTION_REQUIRED')
            token=c.token();c.close();time.sleep(.2);c=SessionClient(port,'RESUME|'+token);c.wait(lambda s:s.get('storyTrials',{}).get('stage')==2)
            assert c.state['stones']==2 and c.state['gold']==18
            print(f'PASS TCP race {race}: owned pickups, exact turn-in, craft, replay, resume',flush=True)
        finally:c.close()
        c=SessionClient(port,f'HELLO2|ReportHero{race}|{race}')
        try:
            c.wait(lambda s:s.get('storyTrials',{}).get('stage')==3)
            event(c,'STORY_TRIAL|CLAIM|3','TRIAL_REWARDED');c.wait(lambda s:s['storyTrials']['stage']==4)
            event(c,'STORY_TRIAL|CLAIM|3','TRIAL_STALE');event(c,'STORY_TRIAL|CLAIM|4','TRIAL_ACTION_REQUIRED')
            assert c.state['gold']==32 and c.state['potential']==6
            print(f'PASS TCP race {race}: seeded post-dungeon report, exact one-time reward',flush=True)
        finally:c.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryTrialsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryTrialsHarness',port):run(port)
