"""Real TCP: item ownership, equipment damage and resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time, uuid

def run(port):
    clients=[]
    def connect(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    try:
        a=connect('HELLO2|ItemOwner|0');b=connect('HELLO|Other|0')
        for c in (a,b):
            c.move(1380);c.send('PORTAL');c.wait(lambda s:s['map']==1)
        a.move(340);a.send('ATTACK|1|1');a.wait(lambda s:s['mobs'][0][2]==22)
        time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==10)
        time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:len(s['drops'])==1)
        d=a.state['drops'][0];assert d[1:3]==[2,a.state['id']]
        b.wait(lambda s:len(s['drops'])==1);b.move(d[3]);b.send(f'PICKUP|{d[0]}');b.wait(lambda _: 'E|DROP_OWNER' in b.lines)
        b.send('ZONE|2');b.wait(lambda s:s['zone']==2 and not s['drops']);b.send(f'PICKUP|{d[0]}');b.wait(lambda _: 'E|DROP_MISSING' in b.lines)
        a.move(210);a.send(f'PICKUP|{d[0]}');a.wait(lambda _: 'E|DROP_FAR' in a.lines)
        a.move(d[3]);a.send(f'PICKUP|{d[0]}');a.wait(lambda s:s['inventory'][1][1]==1 and not s['drops'])
        a.send(f'PICKUP|{d[0]}');a.wait(lambda _: 'E|DROP_MISSING' in a.lines);assert a.state['inventory'][1][1]==1
        gid=a.state["gloveItems"][0][0];uuid.UUID(gid);assert a.state["gloveItems"]==[[gid,2,False]]
        print('PASS real kill drop, ownership, zone isolation, range and replay rejection',flush=True)
        a.send('EQUIP|2');a.wait(lambda s:s['gloveEquipped'] and s['inventory'][1][1]==0 and s['equipmentBonus']==4)
        a.send('EQUIP|2');a.wait(lambda _: 'E|EQUIP_UNAVAILABLE' in a.lines)
        a.move(560);a.send('ATTACK|2|0');a.wait(lambda s:s['mobs'][1][2]==29)
        token=a.token();a.close();time.sleep(.35);a=connect('RESUME|'+token)
        assert a.state['gloveEquipped'] and a.state['equipmentBonus']==4 and a.state["gloveItems"]==[[gid,2,True]]
        a.send('UNEQUIP|2');a.wait(lambda s:not s['gloveEquipped'] and s['inventory'][1][1]==1 and s['equipmentBonus']==0)
        assert a.state['gloveItems']==[[gid,2,False]]
        print('PASS equip/unequip exact transfer, authoritative +4 damage and resume',flush=True)
        def reject(c,cmd,event):
            n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+event in c.lines[n:])
        a.send('WEAR|'+gid);a.wait(lambda s:s['gloveItems']==[[gid,2,True]])
        reject(a,'DISCARD_GEAR|'+gid,'GEAR_DISPOSE_UNAVAILABLE')
        a.send('REMOVE_GEAR|'+gid);a.wait(lambda s:s['gloveItems']==[[gid,2,False]])
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(120);a.send('HOME');a.wait(lambda s:s['warehouseNear'])
        a.send('STORE|'+gid);a.wait(lambda s:not s['gloveItems'] and s['warehouse']['gloveItems']==[[gid,2,False]])
        reject(a,'WEAR|'+gid,'EQUIP_UNAVAILABLE');reject(a,'STORE|'+gid,'WAREHOUSE_UNAVAILABLE')
        b=connect('HELLO|GloveOther|0');b.send('HOME');b.wait(lambda s:s['warehouseNear']);reject(b,'WITHDRAW|'+gid,'WAREHOUSE_UNAVAILABLE')
        token=a.token();a.close();time.sleep(.35);a=connect('RESUME|'+token)
        assert a.state['warehouse']['gloveItems']==[[gid,2,False]]
        a.send('WITHDRAW|'+gid);a.wait(lambda s:s['gloveItems']==[[gid,2,False]] and not s['warehouse']['gloveItems'])
        reject(a,'WITHDRAW|'+gid,'WAREHOUSE_UNAVAILABLE');a.send('DISCARD_GEAR|'+gid);a.wait(lambda s:not s['gloveItems']);reject(a,'DISCARD_GEAR|'+gid,'GEAR_DISPOSE_UNAVAILABLE')
        print('PASS exact glove UUID drop, wear, private warehouse, ownership, resume, withdrawal and discard',flush=True)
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
