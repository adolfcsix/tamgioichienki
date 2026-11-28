"""Real TCP: lock, actual tutorial progression, advanced combat and isolated return/resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time, threading

def run(port):
    clients=[]; stop=threading.Event()
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        e='E|'+name;n=c.lines.count(e);c.send(cmd);c.wait(lambda _:c.lines.count(e)>n)
    def keepalive():
        while not stop.wait(5):
            for c in list(clients):
                try:c.send('PING')
                except OSError:pass
    threading.Thread(target=keepalive,daemon=True).start()
    try:
        a=join('HELLO2|RegionHero|0');b=join('HELLO|RegionOther|0')
        a.move(210);event(a,'REGIONAL_QUEST|ACCEPT','REGIONAL_LOCKED');event(a,'QUEST','QUEST_ACCEPTED');event(a,'TRAIN_SKILL','SKILL_LEARNED')
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        a.move(1380);event(a,'PORTAL','ADVANCED_LOCKED');assert a.state['map']==1
        print('PASS TCP advanced gate rejects unfinished tutorial',flush=True)
        for i,x in [(3,820),(2,560),(1,340)]:
            a.move(x);a.wait(lambda s:s['skillReadyMs']==0,timeout=5);a.send(f'ATTACK|{i}|2');a.wait(lambda s:s['mobs'][i-1][2]==11)
            time.sleep(.74);a.send(f'ATTACK|{i}|0');a.wait(lambda s:s['mobs'][i-1][2]==0)
            if i==1:
                d=next(d for d in a.state['drops'] if d[1]==2);a.move(d[3]);event(a,'PICKUP|'+str(d[0]),'ITEM_PICKED');event(a,'EQUIP|2','EQUIP_OK')
            if a.state['hp']<65:a.send('BEAN');time.sleep(.3)
        a.wait(lambda s:s['quest']==2);a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(210);event(a,'QUEST','QUEST_REWARDED')
        a.move(120);event(a,'TREE_UPGRADE','TREE_UPGRADED');a.move(210);event(a,'QUEST','QUEST_TRAINING_REWARDED');event(a,'QUEST','QUEST_GEAR_REWARDED');a.wait(lambda s:s['quest']==5)
        event(a,'REGIONAL_QUEST|ACCEPT','REGIONAL_ACCEPTED');event(a,'REGIONAL_QUEST|CLAIM','REGIONAL_INCOMPLETE')
        a.move(400);event(a,'BUY|1|5','SHOP_BOUGHT')
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1);a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==9 and len(s['mobs'])==5)
        assert all(m[2]==m[6]==75 and not m[7] for m in a.state['mobs'][:4]);assert a.state['mobs'][4][2]==120 and a.state['mobs'][4][7];assert len(a.state['platforms'])==3 and len(a.state['solids'])==2
        b.move(1380);b.send('PORTAL');b.wait(lambda s:s['map']==1);assert len(b.state['players'])==1 and len(a.state['players'])==1
        print('PASS TCP real tutorial unlock, new geometry and map isolation',flush=True)
        a.move(340);a.send('BEAN');time.sleep(.3);a.wait(lambda s:s['skillReadyMs']==0,5)
        gold,power,potential=(a.state[k] for k in ['gold','power','potential'])
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==37)
        for hp in (21,5,0):
            time.sleep(.73);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==hp)
        a.wait(lambda s:s['gold']==gold+5 and s['power']==power+15 and s['potential']==potential+8 and len(s['drops'])>0)
        assert not b.state['drops'] and b.state['mobs'][0][2]==45
        a.wait(lambda s:s['mobs'][0][2]==75,8)
        print('PASS TCP advanced health, reward, loot isolation and full respawn',flush=True)
        a.wait(lambda s:s['regionalQuest']=={'stage':1,'normal':1,'elite':0})
        for _ in range(2):event(a,'TRAIN|ATTACK','TRAIN_OK')
        def kill(id):
            for _ in range(15):
                m=a.state['mobs'][id-1]
                if m[2]==0:return
                if a.state['hp']<65:a.send('BEAN');time.sleep(.3)
                a.move(m[1]);a.send(f'ATTACK|{id}|0');time.sleep(.8)
                assert a.state['map']==9,'died during regional quest'
            raise AssertionError('monster not defeated')
        kill(1);a.wait(lambda s:s['regionalQuest']['normal']==2)
        a.move(1260);gold,power,potential=(a.state[k] for k in ['gold','power','potential'])
        kill(5);a.wait(lambda s:s['regionalQuest']=={'stage':1,'normal':2,'elite':1})
        assert (a.state['gold'],a.state['power'],a.state['potential'])==(gold+9,power+25,potential+12)
        assert b.state['regionalQuest']=={'stage':0,'normal':0,'elite':0}
        event(a,'REGIONAL_QUEST|CLAIM','NEAR_NPC')
        print('PASS TCP regional actual normal and elite kills, reward, isolation and remote claim rejection',flush=True)
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token);assert a.state['map']==9 and a.state['quest']==5 and a.state['regionalQuest']=={'stage':1,'normal':2,'elite':1}
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2);a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==1 and s['zone']==2);assert abs(a.x()-1350)<20
        print('PASS TCP advanced resume, zone isolation and safe return',flush=True)
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(210)
        gold,potential=(a.state[k] for k in ['gold','potential'])
        event(a,'REGIONAL_QUEST|CLAIM','REGIONAL_REWARDED');a.wait(lambda s:s['regionalQuest']['stage']==2 and s['gold']==gold+25 and s['potential']==potential+15)
        event(a,'REGIONAL_QUEST|CLAIM','REGIONAL_DONE');assert a.state['gold']==gold+25
        print('PASS TCP regional quest claim and duplicate rejection',flush=True)
    finally:
        stop.set()
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
