"""Actual TCP combat for all three new encounters; fixture supplies only starting progress."""
from session_combat import SessionClient,ROOT
from concurrent.futures import ThreadPoolExecutor
import socket,subprocess,tempfile,time

def run_race(port,race):
    a=SessionClient(port,f'HELLO2|DeepHero{race}|{race}');w=SessionClient(port,f'HELLO2|Watch{race}|{race}')
    def boss(s):return next(m for m in s['mobs'] if m[0]==6)
    def current(s):return s.get('map')==16+race and s.get('zone')==2 and len(s.get('mobs',[]))==6
    try:
        a.wait(current);w.wait(lambda s:s.get('map')==16+race and s.get('zone')==1)
        hp=[420,500,400][race];reward=[40,45,45][race];power=[90,100,95][race]
        assert boss(a.state)[6]==hp and len(boss(a.state))==25 and boss(a.state)[13]==hp//10
        assert len(w.state['mobs'])==5 and all(m[0]!=6 for m in w.state['mobs'])
        phases=set()
        for _ in range(18):
            m=boss(a.state)
            if m[2]==0:break
            phases.add(m[8]);assert a.state['map']==16+race
            if a.state['hp']<90:a.send('BEAN')
            a.send('ATTACK|6|0');time.sleep(.72)
        a.wait(lambda s:current(s) and boss(s)[2]==0 and s['gold']==reward)
        assert phases=={1,2,3},phases
        assert a.state['power']==240+power and a.state['frontierQuest']['boss']['stage']==1
        assert a.state['storyTrials']['stage']==6 and w.state['storyTrials']['stage']==5 and w.state['gold']==0
        core=31+race*4;d=next(d for d in a.state['drops'] if d[1]==core and d[2]==a.state['id'])
        a.send('PICKUP|'+str(d[0]));a.wait(lambda s:next(x['count'] for x in s['materials']['items'] if x['id']==core)==1)
        a.send('PICKUP|'+str(d[0]));a.wait(lambda _:'E|DROP_MISSING' in a.lines)
        a.send('ATTACK|6|0');time.sleep(.2);assert a.state['gold']==reward
        token=a.token();a.close();time.sleep(.25);a=SessionClient(port,'RESUME|'+token);a.wait(lambda s:current(s) and s['gold']==reward)
        assert boss(a.state)[2]==0 and next(x['count'] for x in a.state['materials']['items'] if x['id']==core)==1
        print(f'PASS TCP race {race}: three phases, actual kill, isolated zone, exact payout, core pickup, no replay, resume',flush=True)
    finally:a.close();w.close()

def run(port):
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(lambda r:run_race(port,r),range(3)))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryMasteryHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryMasteryHarness',port):run(port)
