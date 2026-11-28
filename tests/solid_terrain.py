"""Real TCP geometry/animation acceptance, no Godot or DB required."""
from integration import Client, ROOT
import socket,subprocess,tempfile,time

def pos(c):return next((p[3],p[4]) for p in c.state['players'] if p[0]==c.state['id'])
def hold(c,dx,dy,predicate,seconds=4):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        c.send(f'INPUT|{dx}|{dy}');time.sleep(.05)
        if predicate(pos(c)):return
    raise AssertionError((pos(c),c.state))
def run(port):
    a=Client(port,'CliffA',0);b=Client(port,'CliffB',0)
    try:
        a.wait(bool);b.wait(bool)
        assert a.state['solids']==b.state['solids']==[[720,816,136,168]]
        a.move(770)
        hold(a,0,-1,lambda p:p[1]==204)
        for _ in range(8):a.send('INPUT|0|-1');time.sleep(.05)
        assert pos(a)[1]==204,pos(a)
        a.send('INPUT|0|0');a.wait(lambda s:pos(a)[1]==280)
        print('PASS real socket flight cannot penetrate solid ceiling',flush=True)
        a.move(690);hold(a,0,-1,lambda p:p[1]<=155)
        hold(a,1,0,lambda p:p[0]==710 and p[1]<204 and p[1]>136,1)
        # Climb clear of the top then cross above it; no horizontal penetration until clear.
        hold(a,0,-1,lambda p:p[1]<=110)
        hold(a,1,-1,lambda p:p[0]>=765)
        a.send('INPUT|0|0');a.wait(lambda s:pos(a)[1]==136)
        b.wait(lambda s:any(p[0]==a.state['id'] and p[4]==136 for p in s['players']))
        for _ in range(8):a.send('INPUT|0|1');time.sleep(.05)
        assert pos(a)[1]==136,pos(a)
        a.send('INPUT|0|0');a.move(870);a.wait(lambda s:pos(a)[1]==280)
        print('PASS side collision, landing, solid drop prevention, remote Y and walk-off',flush=True)
        a.move(210);a.send("QUEST");a.wait(lambda s:s["quest"]==1)
        a.send("TRAIN_SKILL");a.wait(lambda s:s["signatureRank"]==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        assert a.state['solids']==[[704,800,120,152]] and b.state['solids']==[[720,816,136,168]]
        a.move(340);a.wait(lambda s:s['mobs'][0][5]==1)
        a.wait(lambda s:s['mobs'][0][5]==2)
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==11 and s['mobs'][0][5]==3)
        time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==0 and s['mobs'][0][5]==4)
        a.wait(lambda s:s['mobs'][0][5]==5);a.wait(lambda s:s['mobs'][0][2]==45 and s['mobs'][0][5]==0,timeout=6)
        print('PASS map-specific geometry and mob pose lifecycle over TCP',flush=True)
    finally:
        for c in (a,b):
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'Main',port):run(port)
