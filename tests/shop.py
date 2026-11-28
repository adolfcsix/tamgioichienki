"""TCP checks for separate merchant, fixed prices, real gear purchases and persistence in resume."""
from session_combat import SessionClient, ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(cmd):
        c=SessionClient(port,cmd);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        n=c.lines.count('E|'+name);c.send(cmd);c.wait(lambda _:c.lines.count('E|'+name)>n)
    try:
        a=join('HELLO2|ShopHero|0');b=join('HELLO|ShopOther|0')
        event(a,'BUY|1|1','SHOP_FAR');a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6)
        a.move(440);a.wait(lambda s:s['shopNear']);assert not a.state['mentorNear'] and a.state['shopBuyPrices'][:8]==[0,3,12,14,10,10,13,8]
        event(a,'QUEST','NEAR_NPC');event(a,'BUY|1|1','SHOP_GOLD_LOW');event(a,'SELL_STACK|1|-1','SHOP_INVALID')
        event(a,'SELL_STACK|1|6','SHOP_SOLD');a.wait(lambda s:s['beans']==0 and s['gold']==6)
        event(a,'SELL_STACK|1|1','SHOP_STOCK_LOW');event(a,'BUY|1|2','SHOP_BOUGHT');a.wait(lambda s:s['gold']==0 and s['beans']==2)
        assert b.state['beans']==3 and b.state['gold']==0
        print('PASS TCP shop proximity, separate quest NPC, stack prices/quantity/insufficient gold and isolation',flush=True)
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==1);a.send('TRAIN_SKILL');a.wait(lambda s:s['signatureRank']==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        for ident,x in [(1,340),(2,560),(3,820)]:
            a.move(x);a.wait(lambda s:s['skillReadyMs']==0,timeout=5);a.send(f'ATTACK|{ident}|2');a.wait(lambda s:s['mobs'][ident-1][2]==11)
            time.sleep(.72);a.send(f'ATTACK|{ident}|0');a.wait(lambda s:s['mobs'][ident-1][2]==0)
        a.wait(lambda s:s['quest']==2);a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0)
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==3);a.move(440);a.wait(lambda s:s['shopNear'])
        gold=a.state['gold'];event(a,'BUY|3|1','SHOP_BOUGHT');a.wait(lambda s:len(s['gear'])==1 and s['gold']==gold-14)
        gid=a.state['gear'][0][0];a.send('WEAR|'+gid);a.wait(lambda s:s['defense']==2);event(a,'SELL_GEAR|'+gid,'GEAR_DISPOSE_UNAVAILABLE');a.send('REMOVE_GEAR|'+gid);a.wait(lambda s:s['defense']==0)
        b=join('HELLO|ShopObserver|0');b.move(440);event(b,'SELL_GEAR|'+gid,'GEAR_DISPOSE_UNAVAILABLE');event(a,'SELL_GEAR|'+gid,'GEAR_SOLD');a.wait(lambda s:not s['gear'] and s['gold']==gold-8);event(a,'SELL_GEAR|'+gid,'GEAR_DISPOSE_UNAVAILABLE')
        event(a,'BUY|6|1','SHOP_BOUGHT');a.wait(lambda s:len(s['gear'])==1 and s['gold']==gold-21);gid=a.state['gear'][0][0]
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token);assert a.state['gear']==[[gid,6,False]] and a.state['gold']==gold-21 and a.state['quest']==3
        print('PASS TCP actual quest rewards fund gear purchases, worn/foreign/replay sale rejection and resume',flush=True)
        gold=a.state['gold'];event(a,'BUY|2|2','SHOP_BOUGHT');a.wait(lambda s:len(s['gloveItems'])==2 and s['gold']==gold-24)
        ids=[g[0] for g in a.state['gloveItems']];assert len(set(ids))==2
        a.send('WEAR|'+ids[1]);a.wait(lambda s:s['gloveEquipped'] and [ids[1],2,True] in s['gloveItems'])
        event(a,'SELL_GEAR|'+ids[1],'GEAR_DISPOSE_UNAVAILABLE');event(b,'SELL_GEAR|'+ids[0],'GEAR_DISPOSE_UNAVAILABLE')
        event(a,'SELL_STACK|2|1','SHOP_SOLD');a.wait(lambda s:s['gloveItems']==[[ids[1],2,True]] and s['gold']==gold-19)
        a.send('REMOVE_GEAR|'+ids[1]);a.wait(lambda s:s['gloveItems']==[[ids[1],2,False]])
        event(a,'SELL_GEAR|'+ids[1],'GEAR_SOLD');a.wait(lambda s:not s['gloveItems'] and s['gold']==gold-14)
        event(a,'SELL_GEAR|'+ids[1],'GEAR_DISPOSE_UNAVAILABLE')
        print('PASS TCP individual purchased glove UUID, legacy stack sale preserves worn identity, exact sale replay rejection',flush=True)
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
