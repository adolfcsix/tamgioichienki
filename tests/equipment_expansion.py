"""Real TCP new gear acquisition, per-instance ownership, resume and armor."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time,uuid

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);c.wait(bool);return c
    try:
        a=connect('HELLO2|ArmorOwner|0');b=connect('HELLO|ArmorOther|0')
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        a.move(820);a.send('ATTACK|3|1');a.wait(lambda s:s['mobs'][2][2]==22)
        for hp in (10,0):
            time.sleep(.7);a.send('ATTACK|3|0');a.wait(lambda s:s['mobs'][2][2]==hp)
        a.wait(lambda s:any(d[1]==3 for d in s['drops']));d=next(d for d in a.state['drops'] if d[1]==3)
        a.move(d[3]);a.send('PICKUP|'+str(d[0]));a.wait(lambda s:len(s['gear'])==1)
        gear=a.state['gear'][0];assert gear[1:]==[3,False];uuid.UUID(gear[0])
        b.send('WEAR|'+gear[0]);b.wait(lambda _: 'E|EQUIP_UNAVAILABLE' in b.lines);assert not b.state['gear']
        a.send('WEAR|'+gear[0]);a.wait(lambda s:s['defense']==2 and s['gear'][0][2])
        token=a.token();a.close();time.sleep(.35);a=connect('RESUME|'+token)
        assert a.state['gear']==[[gear[0],3,True]] and a.state['defense']==2
        a.send('REMOVE_GEAR|'+gear[0]);a.wait(lambda s:s['defense']==0 and not s['gear'][0][2]);print('PASS real TCP armor drop, UUID ownership, equip/unequip and resume',flush=True)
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
