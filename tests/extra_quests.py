"""Real TCP: optional quest progression, rewards and resume; no fake world state."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(line):
        c=SessionClient(port,line);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        expected='E|'+name;count=c.lines.count(expected);c.send(cmd);c.wait(lambda _:c.lines.count(expected)>count)
    def extra(c,key,value):return c.wait(lambda s:s.get('extraQuests',{}).get(key)==value)
    try:
        a=join('HELLO2|DailyHero|0');b=join('HELLO|DailyOther|0')
        a.move(210);event(a,'SIDE_QUEST|ACCEPT','EXTRA_LOCKED');event(a,'QUEST','QUEST_ACCEPTED');a.wait(lambda s:s['quest']==1)
        day=a.state['extraQuests']['day'];event(a,f'DAILY_QUEST|ACCEPT|{day-1}','DAILY_STALE')
        event(a,'SIDE_QUEST|ACCEPT','EXTRA_ACCEPTED');extra(a,'sideStage',1)
        event(a,f'DAILY_QUEST|ACCEPT|{day}','EXTRA_ACCEPTED');extra(a,'dailyStage',1)
        event(a,'SIDE_QUEST|CLAIM','EXTRA_INCOMPLETE');event(a,f'DAILY_QUEST|CLAIM|{day}','EXTRA_INCOMPLETE')
        a.move(120);event(a,'SIDE_QUEST|CLAIM','NEAR_NPC');event(a,'TREE_HARVEST','TREE_HARVESTED');extra(a,'harvested',3)
        a.move(210);event(a,'SIDE_QUEST|CLAIM','EXTRA_REWARDED');a.wait(lambda s:s['extraQuests']['sideStage']==2 and s['gold']==8 and s['potential']==4)
        event(a,'SIDE_QUEST|CLAIM','EXTRA_DONE');assert a.state['gold']==8 and a.state['beans']==6
        assert b.state['extraQuests']['sideStage']==0 and b.state['extraQuests']['harvested']==0
        print('PASS TCP side quest actual harvest, locked/range/early/duplicate rewards and independent player',flush=True)
        event(a,'TRAIN_SKILL','SKILL_LEARNED');a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        for index,x in [(1,340),(2,560),(3,820)]:
            a.move(x);a.wait(lambda s:s['skillReadyMs']==0,timeout=5)
            a.send(f'ATTACK|{index}|2');a.wait(lambda s:s['mobs'][index-1][2]==11)
            time.sleep(.72);a.send(f'ATTACK|{index}|0');a.wait(lambda s:s['mobs'][index-1][2]==0 and s['extraQuests']['kills']==index)
            if a.state['hp']<60:a.send('BEAN');time.sleep(.2)
        assert a.state['quest']==2 and a.state['gold']==17
        event(a,f'DAILY_QUEST|CLAIM|{day}','NEAR_NPC')
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(210)
        event(a,f'DAILY_QUEST|CLAIM|{day}','EXTRA_REWARDED');a.wait(lambda s:s['extraQuests']['dailyStage']==2 and s['gold']==29 and s['potential']==25)
        event(a,f'DAILY_QUEST|CLAIM|{day}','EXTRA_DONE');assert a.state['quest']==2 and a.state['gold']==29
        print('PASS TCP daily actual kills, main quest unchanged, remote/duplicate claim rejected',flush=True)
        token=a.token();a.close();time.sleep(.35);a=join('RESUME|'+token)
        assert a.state['extraQuests']['sideStage']==2 and a.state['extraQuests']['dailyStage']==2 and a.state['gold']==29
        event(a,f'DAILY_QUEST|ACCEPT|{day}','EXTRA_DONE');event(a,'SIDE_QUEST|CLAIM','EXTRA_DONE')
        print('PASS TCP resume preserves both claims and rejects replay',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
