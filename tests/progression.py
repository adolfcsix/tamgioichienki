"""Socket test: potential accrual -> server-authoritative upgrade -> damage -> resume."""
from session_combat import SessionClient
from integration import ROOT
import socket, subprocess, tempfile, time

def run(port):
    a=SessionClient(port,'HELLO2|Trainer|0');a.wait(bool);token=a.token()
    b=SessionClient(port,'REGISTER|Account01|TestPassword123!|0')
    try:
        b.wait(lambda _: 'E|DB_DISABLED' in b.lines)
        a.send('TRAIN|ATTACK');a.wait(lambda _: 'E|TRAIN_LOW' in a.lines)
        assert a.state['potential']==0 and a.state['attackLevel']==0
        print('PASS guest mode rejects persistent auth; insufficient potential rejected',flush=True)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s.get('map')==1)
        for ident,x in [(1,340),(2,560)]:
            a.move(x)
            a.send(f'ATTACK|{ident}|1');a.wait(lambda s:s['mobs'][ident-1][2]==22)
            time.sleep(.65);a.send(f'ATTACK|{ident}|0');a.wait(lambda s:s['mobs'][ident-1][2]==10)
            time.sleep(.65);a.send(f'ATTACK|{ident}|0');a.wait(lambda s:s['mobs'][ident-1][2]==0)
        a.wait(lambda s:s['potential']==10)
        a.send('TRAIN|ATTACK');a.wait(lambda s:s['attackLevel']==1 and s['potential']==0)
        a.send('TRAIN|ATTACK');time.sleep(.2);assert a.state['attackLevel']==1 and a.state['potential']==0
        a.move(820);a.send('ATTACK|3|0');a.wait(lambda s:s['mobs'][2][2]==31)
        print('PASS two kills fund upgrade, no overspend, damage increases 12 to 14',flush=True)
        a.close();time.sleep(.3)
        r=SessionClient(port,'RESUME|'+token)
        try:
            r.wait(lambda s:s.get('attackLevel')==1 and s.get('potential')==0 and s.get('power')==20)
            print('PASS resume preserves upgraded attack and spent potential',flush=True)
        finally:r.close()
    finally:
        for c in (a,b):
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
