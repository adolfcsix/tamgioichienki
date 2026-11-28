"""Real TCP terrain acceptance. Does not require Godot or DB."""
from integration import Client, ROOT
import socket, subprocess, tempfile, time

def pos(c):
    return next((p[3],p[4]) for p in c.state['players'] if p[0]==c.state['id'])

def run(port):
    a=Client(port,'TerrainA',0);b=Client(port,'TerrainB',0)
    try:
        a.wait(lambda s:len(s.get('players',[]))==2);b.wait(lambda s:len(s.get('players',[]))==2)
        assert a.state['platforms']==[[480,640,232],[960,1120,184]]
        assert a.state['platforms']==b.state['platforms']
        a.move(550);a.wait(lambda s:pos(a)[1]==280)
        a.send('JUMP');a.wait(lambda s:pos(a)[1]<280)
        a.wait(lambda s:pos(a)[1]==232)
        time.sleep(.8);assert pos(a)[1]==232
        b.wait(lambda s:any(p[0]==a.state['id'] and p[4]==232 for p in s['players']))
        print('PASS ground-to-platform jump, stable landing, snapshot geometry and remote Y',flush=True)
        a.send('JUMP');a.wait(lambda s:pos(a)[1]<220)
        a.wait(lambda s:pos(a)[1]==232);time.sleep(.3)
        assert pos(a)[1]==232
        a.send('INPUT|0|1');a.wait(lambda s:pos(a)[1]>232)
        a.send('INPUT|0|0');a.wait(lambda s:pos(a)[1]==280)
        print('PASS jump from raised surface and intentional drop-through',flush=True)
        a.move(1040)
        end=time.monotonic()+3
        while pos(a)[1]>150 and time.monotonic()<end:
            a.send('INPUT|0|-1');time.sleep(.05)
        assert pos(a)[1]<=150,pos(a)
        a.send('INPUT|0|0');a.wait(lambda s:pos(a)[1]==184)
        time.sleep(.5);assert pos(a)[1]==184
        a.move(1165);a.wait(lambda s:pos(a)[1]==280)
        print('PASS flight landing on higher platform and falling after walking off edge',flush=True)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s.get('map')==1)
        assert a.state['platforms']==[[448,608,232],[960,1120,184]]
        assert b.state['platforms']==[[480,640,232],[960,1120,184]]
        print('PASS per-map terrain and portal transition isolation',flush=True)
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
