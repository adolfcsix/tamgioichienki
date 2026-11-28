"""Actual TCP effective damage, contribution reward, resume and scope."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(lambda s:s.get('map')==9);return c
    def boss(s):return next(m for m in s['mobs'] if m[0]==6)
    def hit(c,hp):
        if c.state['hp']<70:c.send('BEAN');c.wait(lambda s:s['hp']>=70)
        c.send('ATTACK|6|0');c.wait(lambda s:boss(s)[2]==hp)
    try:
        a,b,c,d,e,w=[connect('HELLO2|'+n+'|0') for n in ('ShareA','ShareB','ShareTiny','ShareLast','ShareOther','ShareWatch')]
        hit(a,188);assert boss(a.state)[12:14]==[52,24];b.wait(lambda s:boss(s)[2]==188);assert boss(b.state)[12:14]==[0,24]
        hit(b,136);token=b.token();bid=b.state['id'];b.close();a.wait(lambda s:all(p[0]!=bid for p in s['players']))
        b=connect('RESUME|'+token);assert b.state['id']==bid and boss(b.state)[12:14]==[52,24]
        print('PASS owner-only damage counter and contribution survives genuine TCP resume',flush=True)
        time.sleep(.65);hit(a,84);time.sleep(.65);hit(a,32);hit(c,20);hit(d,0)
        a.wait(lambda s:s['gold']==15);b.wait(lambda s:s['gold']==5)
        assert (a.state['power'],a.state['potential'])==(30,15) and (b.state['power'],b.state['potential'])==(10,5)
        d.wait(lambda _: 'E|BOSS_NO_REWARD' in d.lines)
        for x in (c,d,e,w):assert x.state['gold']==0 and 'E|BOSS_REWARD' not in x.lines
        assert len(a.state['drops'])==3 and all(x[2]==a.state['id'] for x in a.state['drops'])
        print('PASS fixed pool 30/10 power and 15/5 gold/potential; low-damage finisher, observer and other zone excluded; top damage owns loot',flush=True)
        for x in (a,b,d):x.send('ATTACK|6|0')
        time.sleep(.35);assert a.state['gold']==15 and b.state['gold']==5 and len(a.state['drops'])==3
        assert a.lines.count('E|BOSS_REWARD')==1 and b.lines.count('E|BOSS_REWARD')==1
        print('PASS duplicate kill commands cannot pay twice',flush=True)
    finally:
        for x in clients:
            try:x.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/BossContributionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'BossContributionHarness',port):run(port)
