"""TCP actual elite combat and item operations; MaterialHarness seeds tutorial prerequisites only."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(cmd):
        c=SessionClient(port,cmd);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        e='E|'+name;n=c.lines.count(e);c.send(cmd);c.wait(lambda _:c.lines.count(e)>n)
    try:
        a=join('HELLO2|MaterialHero|0');a.wait(lambda s:s.get('map')==9 and len(s.get('gloveItems',[]))==1)
        common=a.state['gloveItems'][0][0];assert a.state['qualities']=={}
        for _ in range(6):
            m=a.state['mobs'][4]
            if m[2]==0:break
            a.move(m[1]);a.send('ATTACK|5|0');time.sleep(.76)
        a.wait(lambda s:s['mobs'][4][2]==0 and any(d[1]==2 and d[5]==1 for d in s['drops']))
        d=next(d for d in a.state['drops'] if d[1]==2);a.move(d[3]);event(a,'PICKUP|'+str(d[0]),'ITEM_PICKED');a.wait(lambda s:len(s['gloveItems'])==2 and len(s['qualities'])==1)
        rare=next(iter(a.state['qualities']));assert rare!=common
        event(a,'PICKUP|'+str(d[0]),'DROP_MISSING');event(a,'WEAR|'+common,'EQUIP_OK');a.wait(lambda s:s['equipmentBonus']==4)
        event(a,'REMOVE_GEAR|'+common,'UNEQUIP_OK');event(a,'WEAR|'+rare,'EQUIP_OK');a.wait(lambda s:s['equipmentBonus']==6)
        print('PASS TCP elite kill and rare pickup, replay rejection, common and rare attack values',flush=True)
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==1);a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(850);event(a,f'FORGE|{rare}|0','FORGE_OK');a.wait(lambda s:s['equipmentBonus']==7 and s['refinements'].get(rare)==1)
        event(a,'REMOVE_GEAR|'+rare,'UNEQUIP_OK');a.move(120);a.send('HOME');a.wait(lambda s:s['warehouseNear']);event(a,'STORE|'+rare,'WAREHOUSE_STORED');a.wait(lambda s:any(i[0]==rare for i in s['warehouse']['gloveItems']) and s['qualities']=={rare:1})
        b=join('HELLO|QualityOther|0');b.send('HOME');b.wait(lambda s:s['warehouseNear']);event(b,'WITHDRAW|'+rare,'WAREHOUSE_UNAVAILABLE');assert not b.state['qualities']
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token);assert a.state['qualities']=={rare:1} and a.state['refinements']=={rare:1}
        event(a,'WITHDRAW|'+rare,'WAREHOUSE_WITHDRAWN');event(a,'WEAR|'+rare,'EQUIP_OK');a.wait(lambda s:s['equipmentBonus']==7);event(a,'REMOVE_GEAR|'+rare,'UNEQUIP_OK');event(a,'DISCARD_GEAR|'+rare,'GEAR_DISCARDED');a.wait(lambda s:not s['qualities'] and not s['refinements'])
        print('PASS TCP quality plus forge, private storage, foreign UUID rejection, resume and cleanup',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/MaterialHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'MaterialHarness',port):run(port)
