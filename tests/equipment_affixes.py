"""Guest TCP regression of equipped secondary attributes (not a database restart)."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|TierHeroAffix{race}|{race}'); b=None
        try:
            a.wait(lambda s:s.get('shopNear') and s.get('gold')==500)
            base=12+race*4
            for index,typ in enumerate((base,base+1,base+3)):
                a.send(f'BUY|{typ}|1');a.wait(lambda s:len(s['gear'])==index+1)
                a.send('WEAR|'+a.state['gear'][-1][0]);a.wait(lambda s:sum(g[2] for g in s['gear'])==index+1)
            a.wait(lambda s:s.get('equipmentAffixes')=={'hp':24,'ki':20,'critical':4})
            assert (a.state['hp'],a.state['ki'],a.state['maxHp'],a.state['maxKi'])==(100,100,124,120)
            a.send('BEAN');a.wait(lambda s:s.get('hp')==124 and s.get('ki')==120)
            token=a.token();a.close();time.sleep(.25);b=SessionClient(port,'RESUME|'+token)
            b.wait(lambda s:s.get('hp')==124 and s.get('ki')==120)
            shirt,trousers,radar=[g[0] for g in b.state['gear']]
            for uid,key in [(shirt,'hp'),(trousers,'ki'),(radar,'critical')]:
                b.send('REMOVE_GEAR|'+uid);b.wait(lambda s:s['equipmentAffixes'][key]==0)
            assert b.state['hp']==100 and b.state['ki']==100 and b.state['statTraining']['criticalChance']==0
            b.send('WEAR|'+shirt);b.wait(lambda s:s.get('maxHp')==124);assert b.state['hp']==100
            print(f'PASS TCP race {race}: purchase, equip, heal, resume, clamp, no re-equip healing',flush=True)
        finally:
            for c in (a,b):
                if c:
                    try:c.close()
                    except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/EquipmentCatalogHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'EquipmentCatalogHarness',port):run(port)
