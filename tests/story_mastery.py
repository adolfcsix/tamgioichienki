"""TCP fresh forge and final report. Independent seeded stages, no client credit."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    def event(c,cmd,expected):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+expected in c.lines[n:])
    for race in range(3):
        c=SessionClient(port,f'HELLO2|ForgeHero{race}|{race}')
        try:
            c.wait(lambda s:s.get('storyTrials',{}).get('stage')==4 and s.get('forgeNear'))
            uid=c.state['gloveItems'][0][0]
            event(c,f'FORGE|{uid}|0','FORGE_OK');c.wait(lambda s:s['refinements'].get(uid)==1);assert c.state['storyTrials']['stage']==4
            event(c,f'FORGE|{uid}|0','FORGE_STALE')
            event(c,f'FORGE|{uid}|1','FORGE_OK');c.wait(lambda s:s['storyTrials']['stage']==5);assert c.state['gold']==5 and c.state['stones']==1
            token=c.token();c.close();time.sleep(.3);c=SessionClient(port,'RESUME|'+token);c.wait(lambda s:s.get('storyTrials',{}).get('stage')==5);assert c.state['refinements'][uid]==2
            print(f'PASS TCP race {race}: worn +2, stale request, costs, resume',flush=True)
        finally:c.close()
        c=SessionClient(port,f'HELLO2|ReportMaster{race}|{race}')
        try:
            c.wait(lambda s:s.get('storyTrials',{}).get('stage')==6 and s['storyTrials']['near'])
            event(c,'STORY_TRIAL|CLAIM|6','TRIAL_MASTER_REWARDED');c.wait(lambda s:s['storyTrials']['stage']==7)
            event(c,'STORY_TRIAL|CLAIM|6','TRIAL_STALE');event(c,'STORY_TRIAL|CLAIM|7','TRIAL_DONE');assert c.state['gold']==8 and c.state['potential']==4
            print(f'PASS TCP race {race}: final report and replay guard',flush=True)
        finally:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryMasteryHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryMasteryHarness',port):run(port)
