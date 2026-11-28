"""TCP: actual drop acquisition, stack and UUID transfers, location, isolation, resume."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(line):
        c=SessionClient(port,line);clients.append(c);c.wait(bool);return c
    def reject(c,cmd,event):
        n=len(c.lines);c.send(cmd);c.wait(lambda _: 'E|'+event in c.lines[n:])
    try:
        a=join('HELLO2|StoreOwner|0');b=join('HELLO|StoreOther|0')
        reject(a,'STORE|1|1','WAREHOUSE_FAR')
        a.send('HOME');a.wait(lambda s:s['warehouseNear']);b.send('HOME');b.wait(lambda s:s['warehouseNear'])
        a.send('STORE|1|2');a.wait(lambda s:s['beans']==1 and s['warehouse']['beans']==2)
        assert b.state['warehouse']['beans']==0 and b.state['beans']==3
        reject(b,'WITHDRAW|1|1','WAREHOUSE_UNAVAILABLE');reject(a,'STORE|1|-1','WAREHOUSE_UNAVAILABLE')
        reject(a,'STORE|1|2','WAREHOUSE_UNAVAILABLE')
        a.move(310);reject(a,'WITHDRAW|1|1','WAREHOUSE_FAR');a.move(120)
        a.send('WITHDRAW|1|2');a.wait(lambda s:s['beans']==3 and s['warehouse']['beans']==0)
        print('PASS TCP private stack storage, bounds, conservation, range, independent players',flush=True)
        a.send('HOME');a.wait(lambda s:s['map']==0);a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        a.move(820);a.send('ATTACK|3|1');a.wait(lambda s:s['mobs'][2][2]==22)
        for hp in (10,0):
            time.sleep(.7);a.send('ATTACK|3|0');a.wait(lambda s:s['mobs'][2][2]==hp)
        a.wait(lambda s:any(d[1]==3 for d in s['drops']));d=next(d for d in a.state['drops'] if d[1]==3)
        a.move(d[3]);a.send('PICKUP|'+str(d[0]));a.wait(lambda s:len(s['gear'])==1)
        gid=a.state['gear'][0][0];a.send('WEAR|'+gid);a.wait(lambda s:s['defense']==2)
        # Keep idle observer alive during the long real movement/kill scenario.
        b.send('PING');b.wait(lambda _: 'PONG' in b.lines)
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0);a.move(120);a.send('HOME');a.wait(lambda s:s['warehouseNear'])
        reject(a,'STORE|'+gid,'WAREHOUSE_UNAVAILABLE');a.send('REMOVE_GEAR|'+gid);a.wait(lambda s:s['defense']==0)
        a.send('STORE|'+gid);a.wait(lambda s:not s['gear'] and s['warehouse']['gear']==[[gid,3,False]])
        reject(a,'STORE|'+gid,'WAREHOUSE_UNAVAILABLE');reject(b,'WITHDRAW|'+gid,'WAREHOUSE_UNAVAILABLE');reject(a,'WEAR|'+gid,'EQUIP_UNAVAILABLE')
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token)
        assert a.state['warehouse']['gear']==[[gid,3,False]] and a.state['warehouseNear']
        a.send('WITHDRAW|'+gid);a.wait(lambda s:s['gear']==[[gid,3,False]] and not s['warehouse']['gear'])
        reject(a,'WITHDRAW|'+gid,'WAREHOUSE_UNAVAILABLE');a.send('WEAR|'+gid);a.wait(lambda s:s['defense']==2)
        print('PASS TCP real gear drop, worn rejection, UUID isolation, replay, resume and re-equip',flush=True)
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
