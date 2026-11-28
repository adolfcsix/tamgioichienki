from session_combat import SessionClient,ROOT
import subprocess,socket,tempfile,time

def run(port):
    for race in range(3):
        c=SessionClient(port,f'HELLO2|CraftHero{race}|{race}')
        try:
            c.wait(lambda s:s.get('map')==16+race and len(s.get('drops',[]))==7)
            for d in list(c.state['drops']):
                c.send(f'PICKUP|{d[0]}');c.wait(lambda s:all(a[0]!=d[0] for a in s['drops']))
            assert [i['count'] for i in c.state['materials']['items']]==[4,1,1,1]
            t=c.state['materials']['ticket'];c.send('CRAFT|STONE|'+t);c.wait(lambda s:s.get('stones')==2)
            assert c.state['gold']==18
            c.send('CRAFT|STONE|'+t);c.wait(lambda _:'E|CRAFT_STALE' in c.lines)
            assert c.state['stones']==2
            t2=c.state['materials']['ticket'];c.send('CRAFT|BEAN|'+t2);c.wait(lambda s:s.get('beans')==6)
            assert all(i['count']==0 for i in c.state['materials']['items'])
            session=c.token();c.close();time.sleep(.2);c=SessionClient(port,'RESUME|'+session);c.wait(lambda s:s.get('stones')==2)
            assert c.state['beans']==6 and c.state['gold']==18 and all(i['count']==0 for i in c.state['materials']['items'])
            c.send('CRAFT|BEAN|'+t2);c.wait(lambda _:'E|CRAFT_STALE' in c.lines)
            print(f'PASS TCP race {race}: seven owned pickups, both recipes, replay and resume',flush=True)
        finally:c.close()
if __name__=='__main__':
    import sys
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DeepMaterialsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DeepMaterialsHarness',port):run(port)
