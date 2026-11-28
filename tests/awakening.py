"""TCP awakening activation, authoritative damage, zone cancellation and guest resume."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    for race,(cost,attack,guard) in enumerate([(45,12,0),(40,9,3),(50,14,0)]):
        clients=[]
        def join(msg):
            c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
        def event(c,cmd,name):
            msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
        try:
            a=join(f'HELLO2|Awaken{race}|{race}');a.wait(lambda s:s.get('forms',{}).get('awakenUnlocked',False))
            before=a.state['signatureDamage'];base_def=a.state['defense'];aid=a.state['id']
            event(a,'TRANSFORM|3','TRANSFORM_INVALID');event(a,'TRANSFORM|2','AWAKEN_OK')
            a.wait(lambda s:s['forms']['tier']==2 and s['ki']==100-cost)
            assert a.state['signatureDamage']==before+attack and a.state['defense']==base_def+guard
            event(a,'TRANSFORM','TRANSFORM_ACTIVE');event(a,'TRANSFORM|2','TRANSFORM_ACTIVE')
            assert a.state['ki']==100-cost
            a.send('ATTACK|1|0');a.wait(lambda _:any(x.startswith(f'FX|{aid}|1|0|{12+attack}|') for x in a.lines))
            if race==0:
                a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['forms']['tier']==0)
            token=a.token();a.close();time.sleep(.25);r=join('RESUME|'+token);r.wait(lambda s:s['forms']['tier']==0 and s['transformReadyMs']>0)
            assert r.state['ki']==100-cost and r.state['defense']==base_def and r.state['signatureDamage']==before
            event(r,'TRANSFORM|2','TRANSFORM_COOLDOWN');event(r,'TRANSFORM','TRANSFORM_COOLDOWN')
            print(f'PASS TCP race {race}: awakening, {attack} attack, {guard} defense snapshot, KI, damage, cancellation and cooldown',flush=True)
        finally:
            for c in clients:
                try:c.close()
                except OSError:pass
    a=SessionClient(port,'HELLO2|AwakenGuard|1')
    try:
        a.wait(lambda s:s.get('forms',{}).get('awakenUnlocked',False));event(a,'TRANSFORM|2','AWAKEN_OK');a.wait(lambda s:s['forms']['tier']==2)
        # Starter Lục mob has 7 raw damage, awakening removes 3.
        a.wait(lambda s:s['hp']<100,timeout=4)
        assert a.state['hp']==96,a.state['hp']
        print('PASS TCP actual mob hit mitigated by Lục awakening: 7 to 4',flush=True)
    finally:a.close()
    a=SessionClient(port,'HELLO2|AwakenLock|0')
    try:
        a.wait(lambda s:s.get('power')==239);event(a,'TRANSFORM|2','AWAKEN_LOCKED');assert a.state['ki']==100
        print('PASS TCP power requirement and invalid form rejection',flush=True)
    finally:a.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/AwakeningHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'AwakeningHarness',port):run(port)
