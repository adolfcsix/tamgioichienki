from session_combat import SessionClient, ROOT, guest_server
import socket,subprocess,tempfile,time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|WearHero{race}|{race}'); b=None
        try:
            a.wait(lambda s:len(s.get('gear',[]))==1);uid=a.state['gear'][0][0];pid=a.state['id']
            b=SessionClient(port,f'HELLO2|WearWatch{race}|{race}');b.wait(lambda s:any(p[0]==pid for p in s.get('players',[])))
            def row(s):return next((p for p in s.get('players',[]) if p[0]==pid),[])
            assert row(b.state)[11]==0
            a.send('WEAR|'+uid);b.wait(lambda s:len(row(s))>=12 and row(s)[11]==(3|2<<2|6<<4)<<8)
            assert row(b.state)[7]==2 and uid not in str(row(b.state))
            a.send('REMOVE_GEAR|'+uid);b.wait(lambda s:len(row(s))>=12 and row(s)[11]==0 and row(s)[7]==0)
            print(f'PASS TCP race {race}: real equip/remove, public tier/quality/refinement, no UUID',flush=True)
        finally:
            a.close()
            if b:b.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/WearableAppearanceHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with guest_server(tmp,'WearableAppearanceHarness',port):run(port)
