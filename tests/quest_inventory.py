"""Real TCP: linked tutorial, tree, skill, owned drop, sale/discard and resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        expected='E|'+name;count=c.lines.count(expected);c.send(cmd);c.wait(lambda _:c.lines.count(expected)>count)
    try:
        a=join('HELLO2|QuestHero|0');b=join('HELLO|QuestOther|0')
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==1)
        a.send('TRAIN_SKILL');a.wait(lambda s:s['signatureRank']==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        for ident,x in [(1,340),(2,560),(3,820),(4,1080)]:
            a.move(x);a.wait(lambda s:s['skillReadyMs']==0,timeout=5)
            a.send(f'ATTACK|{ident}|2');a.wait(lambda s:s['mobs'][ident-1][2]==11)
            time.sleep(.72);a.send(f'ATTACK|{ident}|0');a.wait(lambda s:s['mobs'][ident-1][2]==0)
            if ident in (1,3,4):
                d=next(d for d in a.state['drops'] if d[1]=={1:2,3:3,4:6}[ident]);a.move(d[3]);event(a,'PICKUP|'+str(d[0]),'ITEM_PICKED')
        a.wait(lambda s:len(s['gear'])==2 and s['quest']==2)
        shirt=next(g[0] for g in a.state['gear'] if g[1]==3);radar=next(g[0] for g in a.state['gear'] if g[1]==6)
        event(b,'DISCARD_GEAR|'+shirt,'GEAR_DISPOSE_UNAVAILABLE')
        event(a,'SELL_GEAR|'+shirt,'NEAR_NPC')
        a.send('WEAR|'+radar);a.wait(lambda s:s['questGearReady'])
        event(a,'DISCARD_GEAR|'+radar,'GEAR_DISPOSE_UNAVAILABLE')
        a.send('REMOVE_GEAR|'+radar);a.wait(lambda s:not s['questGearReady'])
        gold=a.state['gold'];event(a,'DISCARD_GEAR|'+radar,'GEAR_DISCARDED');a.wait(lambda s:len(s['gear'])==1)
        event(a,'DISCARD_GEAR|'+radar,'GEAR_DISPOSE_UNAVAILABLE');assert a.state['gold']==gold
        print('PASS TCP owned gear, foreign/worn/remote rejection and repeat discard',flush=True)
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0)
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==3)
        event(a,'QUEST','QUEST_TRAINING_REQUIRED');assert a.state['quest']==3
        gold=a.state['gold'];event(a,'SELL_GEAR|'+shirt,'GEAR_SOLD');a.wait(lambda s:not s['gear'] and s['gold']==gold+6)
        event(a,'SELL_GEAR|'+shirt,'GEAR_DISPOSE_UNAVAILABLE');assert a.state['gold']==gold+6
        a.move(120);a.send('TREE_UPGRADE');a.wait(lambda s:s['tree']['level']==2)
        a.move(210);gold=a.state['gold'];potential=a.state['potential'];a.send('QUEST');a.wait(lambda s:s['quest']==4 and s['gold']==gold+15 and s['potential']==potential+10)
        event(a,'QUEST','QUEST_GEAR_REQUIRED');a.send('EQUIP|2');a.wait(lambda s:s['questGearReady'])
        gold=a.state['gold'];potential=a.state['potential'];a.send('QUEST');a.wait(lambda s:s['quest']==5 and s['gold']==gold+20 and s['potential']==potential+15)
        event(a,'QUEST','QUEST_DONE');assert a.state['gold']==gold+20
        print('PASS TCP merchant sale, actual tree upgrade and linked main quest rewards exactly once',flush=True)
        token=a.token();a.close();time.sleep(.35);a=join('RESUME|'+token)
        assert a.state['quest']==5 and a.state['gold']==gold+20 and a.state['potential']==potential+15 and not a.state['gear']
        assert b.state['quest']==0 and b.state['gold']==0
        print('PASS TCP resume preserves quest completion, disposal and separate player state',flush=True)
        # Fresh character, no seeded quest, currency or gear. Continue into campaign.
        assert a.state['story']['chapter']==0 and a.state['story']['ready']
        event(a,'STORY|CLAIM|0','STORY_REWARDED')
        a.wait(lambda s:s['story']['chapter']==1)
        event(a,'STORY|CLAIM|0','STORY_STALE')
        event(a,'STORY|CLAIM|1','STORY_INCOMPLETE')
        event(a,'TITLE|1','TITLE_SELECTED')
        a.wait(lambda s:s['achievements']['titleId']==1)
        a.move(650);event(a,'PET|RECRUIT','PET_RECRUITED')
        a.wait(lambda s:s['petMode']==1 and s['petStats']['level']==1)
        assert a.state['gold']==gold+20 and a.state['potential']==potential+15
        print('PASS unseeded tutorial to campaign chapter II, cosmetic title and companion recruitment',flush=True)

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
