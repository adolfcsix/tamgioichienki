"""Real TCP: mob movement, telegraph, evasion, room isolation and platform resume."""
from session_combat import SessionClient
from integration import ROOT
import socket, subprocess, tempfile, time

def mob(c):return c.state['mobs'][0]
def run(port):
    a=SessionClient(port,'HELLO2|Scout|0'); a.wait(bool);token=a.token()
    b=SessionClient(port,'HELLO|Observer|0'); b.wait(bool)
    c=SessionClient(port,'HELLO|OtherZone|0'); c.wait(bool)
    clients=[a,b,c]
    try:
        # Stable elevated point must survive a guest resume.
        a.move(550);a.send('JUMP');a.wait(lambda s:a.y()==232)
        a.close();time.sleep(.25)
        a=SessionClient(port,'RESUME|'+token);clients.append(a);a.wait(bool)
        assert a.y()==232
        print('PASS resume preserves stable raised platform position',flush=True)
        a.send('INPUT|0|1');a.wait(lambda s:a.y()==280);a.send('INPUT|0|0')
        c.send('ZONE|2');c.wait(lambda s:s['zone']==2)
        for x in (a,b,c):
            x.move(1380);x.send('PORTAL');x.wait(lambda s:s['map']==1)
        first=mob(a)[1];a.wait(lambda s:mob(a)[1]!=first)
        assert abs(mob(a)[1]-360)<=12 and mob(a)[3]==0
        b.wait(lambda s:abs(mob(b)[1]-mob(a)[1])<=4)
        print('PASS patrol bounds and same-room position snapshots',flush=True)
        a.move(335);a.wait(lambda s:mob(a)[3]==2)
        a.wait(lambda s:s['hp']<=93)
        assert b.state['hp']==100 and c.state['hp']==100
        print('PASS telegraph precedes damage; other players not hit',flush=True)
        # Escape beyond leash; no continuing attack. Change room during chase.
        a.move(445);a.wait(lambda s:mob(a)[3] in (1,2) and mob(a)[1]>375)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2)
        b.wait(lambda s:mob(b)[3]==0 and abs(mob(b)[1]-360)<=12)
        assert mob(b)[2]==45 and mob(c)[2]==45
        print('PASS chase, zone switch disengagement and return to spawn',flush=True)
    finally:
        for x in clients:
            try:x.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):
            run(port)
