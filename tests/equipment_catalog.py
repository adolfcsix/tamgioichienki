from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|TierHero{race}|{race}');b=None
        try:
            a.wait(lambda s:s.get('shopNear') and s.get('gold')==500)
            assert a.state['race']==race and len(a.state['gearCatalog'])==20
            assert a.state['shopBuyPrices'][:8]==[0,3,12,14,10,10,13,8]
            own=12+race*4;foreign=12+((race+1)%3)*4
            a.send(f'BUY|{foreign}|1');a.wait(lambda _:'E|GEAR_REQUIREMENT' in a.lines)
            a.send('BUY|8|1');a.wait(lambda s:len(s['gear'])==1 and s['gold']==465)
            first=a.state['gear'][0][0];a.send('WEAR|'+first);a.wait(lambda s:s['defense']==4)
            a.send(f'BUY|{own}|1');a.wait(lambda s:len(s['gear'])==2 and s['gold']==385)
            second=a.state['gear'][1][0];a.send('WEAR|'+second);a.wait(lambda _:'E|EQUIP_UNAVAILABLE' in a.lines)
            assert a.state['gear'][0][2] and not a.state['gear'][1][2]
            a.send('REMOVE_GEAR|'+first);a.wait(lambda s:s['defense']==0)
            a.send('WEAR|'+second);a.wait(lambda s:s['defense']==(7 if race==1 else 6))
            a.send('SELL_GEAR|'+first);a.wait(lambda s:len(s['gear'])==1 and s['gold']==396)
            token=a.token();a.close();time.sleep(.25);b=SessionClient(port,'RESUME|'+token);b.wait(lambda s:s.get('gold')==396)
            assert b.state['gear']==[[second,own,True]] and b.state['defense']==(7 if race==1 else 6)
            print(f'PASS TCP race {race}: purchase, race gate, slot conflict, replacement, resale and resume',flush=True)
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
