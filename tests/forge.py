"""Actual TCP forge: earned item, funds, stale request, attack stat, resume and disposal."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(cmd):
        c=SessionClient(port,cmd);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        n=c.lines.count('E|'+name);c.send(cmd);c.wait(lambda _:c.lines.count('E|'+name)>n)
    try:
        a=join('HELLO2|ForgeHero|0');a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==1);a.send('TRAIN_SKILL');a.wait(lambda s:s['signatureRank']==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1);a.move(340);a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==11);time.sleep(.75);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==0 and s['gold']==3)
        d=a.state['drops'][0];a.move(d[3]);a.send('PICKUP|'+str(d[0]));a.wait(lambda s:len(s['gloveItems'])==1);gid=a.state['gloveItems'][0][0]
        event(a,'FORGE|'+gid+'|0','FORGE_FAR');a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(850);a.wait(lambda s:s['forgeNear'])
        event(a,'FORGE|'+gid+'|0','FORGE_GOLD_LOW');a.move(120);a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6);a.move(440);a.send('SELL_STACK|1|6');a.wait(lambda s:s['gold']==9)
        a.move(850);event(a,'FORGE|'+gid+'|0','FORGE_OK');a.wait(lambda s:s['refinements'].get(gid)==1 and s['gold']==4)
        event(a,'FORGE|'+gid+'|0','FORGE_STALE');event(a,'FORGE|'+gid+'|1','FORGE_GOLD_LOW');a.send('WEAR|'+gid);a.wait(lambda s:s['equipmentBonus']==5 and s['signatureDamage']==39)
        b=join('HELLO|ForgeOther|0');b.move(850);event(b,'FORGE|'+gid+'|1','FORGE_UNAVAILABLE');assert not b.state['refinements']
        print('PASS TCP earned glove, forge proximity, funds, ownership, stale request and attack bonus',flush=True)
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token);assert a.state['refinements']=={gid:1} and a.state['equipmentBonus']==5 and a.state['gold']==4
        a.send('REMOVE_GEAR|'+gid);a.wait(lambda s:s['equipmentBonus']==0);a.move(440);event(a,'SELL_STACK|2|1','SHOP_SOLD');a.wait(lambda s:not s['refinements'] and not s['gloveItems'] and s['gold']==9)
        print('PASS TCP resume retains upgrade, unequip removes bonus and stack sale cleans metadata',flush=True)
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
