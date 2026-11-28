"""Focused TCP: fixture prerequisites, real elite attack, pickup, forge and resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    a=SessionClient(port,'HELLO2|MaterialHero|0'); r=None
    def event(c,cmd,name):
        e='E|'+name;n=c.lines.count(e);c.send(cmd);c.wait(lambda _:c.lines.count(e)>n)
    try:
        a.wait(lambda s:s.get('map')==9 and len(s.get('gloveItems',[]))==1)
        gid=a.state['gloveItems'][0][0]
        for _ in range(6):
            m=a.state['mobs'][4]
            if m[2]==0:break
            a.move(m[1]);a.send('ATTACK|5|0');time.sleep(.76)
        a.wait(lambda s:s['mobs'][4][2]==0 and any(d[1]==7 for d in s['drops']))
        assert any(d[1]==2 for d in a.state['drops'])
        d=next(d for d in a.state['drops'] if d[1]==7);a.move(d[3]);event(a,'PICKUP|'+str(d[0]),'ITEM_PICKED');a.wait(lambda s:s['stones']==1)
        event(a,'PICKUP|'+str(d[0]),'DROP_MISSING')
        print('PASS TCP real elite defeat, additional stone drop, pickup and replay rejection',flush=True)
        a.move(40);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        a.move(40);a.send('PORTAL');a.wait(lambda s:s['map']==0)
        a.move(850);event(a,f'FORGE|{gid}|0','FORGE_OK');a.wait(lambda s:s['refinements'].get(gid)==1 and s['stones']==1)
        event(a,f'FORGE|{gid}|1','FORGE_OK');a.wait(lambda s:s['refinements'].get(gid)==2 and s['stones']==0)
        gold=a.state['gold'];event(a,f'FORGE|{gid}|2','FORGE_STONE_LOW');assert a.state['gold']==gold
        token=a.token();a.close();time.sleep(.4);r=SessionClient(port,'RESUME|'+token);r.wait(bool);assert r.state['stones']==0 and r.state['refinements'][gid]==2 and r.state['gold']==gold
        print('PASS TCP material consumption, insufficient stone rejection and resume',flush=True)
    finally:
        for c in (a,r):
            if c:
                try:c.close()
                except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/MaterialHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'MaterialHarness',port):run(port)
