"""Guest TCP gloves and deterministic test-fixture loot; not a DB restart or live boss kill."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|LootHero{race}|{race}'); b=None
        try:
            a.wait(lambda s:s.get('shopNear') and s.get('gold')==500 and s.get('drops'))
            assert len(a.state['gearCatalog'])==20
            a.send('BUY|2|1');a.wait(lambda s:s.get('gloveItems'))
            a.send('EQUIP|2');a.wait(lambda s:s.get('gloveEquipped'))
            a.send('BUY|24|1');a.wait(lambda s:len(s['gear'])==1)
            uid=a.state['gear'][0][0];a.send('WEAR|'+uid);a.wait(lambda _:'E|EQUIP_UNAVAILABLE' in a.lines)
            assert a.state['equipmentBonus']==4
            a.send('UNEQUIP|2');a.wait(lambda s:not s['gloveEquipped'])
            a.send('WEAR|'+uid);a.wait(lambda s:s['equipmentBonus']==7)
            a.send('EQUIP|2');time.sleep(.2);assert not a.state['gloveEquipped']
            d=next(d for d in a.state['drops'] if d[1]==25+race)
            a.send('PICKUP|'+str(d[0]));a.wait(lambda s:len(s['gear'])==2)
            rare=a.state['gear'][-1][0];assert a.state['qualities'][rare]==2
            a.send('PICKUP|'+str(d[0]));a.wait(lambda _:'E|DROP_MISSING' in a.lines)
            a.send('REMOVE_GEAR|'+uid);a.wait(lambda s:s['equipmentBonus']==0)
            a.send('WEAR|'+rare);expected=14 if race==2 else 13;a.wait(lambda s:s['equipmentBonus']==expected)
            token=a.token();a.close();time.sleep(.3);b=SessionClient(port,'RESUME|'+token);b.wait(lambda s:s.get('equipmentBonus')==expected)
            assert b.state['gear'][-1]==[rare,25+race,True] and b.state['qualities'][rare]==2
            print(f'PASS TCP race {race}: glove slot, fixture loot, replay, quality and resume',flush=True)
        finally:
            for c in (a,b):
                if c:
                    try:c.close()
                    except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/EquipmentLootHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'EquipmentLootHarness',port):run(port)
