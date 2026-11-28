"""Actual TCP attacks; fixture unlocks skill and places three clients in combat field."""
from integration import ROOT
from session_combat import SessionClient
import socket,subprocess,tempfile,time

def run(port):
    a=SessionClient(port,'HELLO2|ComboActor|0'); b=SessionClient(port,'HELLO|ComboWatch|0'); c=SessionClient(port,'HELLO|ComboOther|0')
    clients=[a,b,c]
    try:
        for v in clients:v.wait(lambda s:s.get('map')==1)
        c.wait(lambda s:s['zone']==2)
        aid=a.state['id']; prefix=f'FX|{aid}|'; token=a.token()
        def hits(v,mob):return [l.split('|') for l in v.lines if l.startswith(f'{prefix}{mob}|2|')]
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==33 and s['comboRemaining']==2)
        assert a.state['ki']==82
        a.send('ATTACK|1|2');a.wait(lambda _:'E|SKILL_COOLDOWN' in a.lines)
        a.wait(lambda s:s['mobs'][0][2]==11 and s['comboRemaining']==0)
        b.wait(lambda _:len(hits(b,1))==3)
        assert [int(l[4]) for l in hits(a,1)]==[12,11,11]
        assert [l[-2:] for l in hits(b,1)]==[['1','3'],['2','3'],['3','3']]
        assert c.state['mobs'][0][2]==45 and not hits(c,1) and a.state['ki']==82
        print('PASS three actual impacts, partial HP snapshots, one KI debit, duplicate cast rejected, scoped FX',flush=True)
        a.wait(lambda s:s['skillReadyMs']==0,timeout=5);a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==0 and s['gold']==3)
        time.sleep(.55);assert len(hits(a,1))==4 and a.state['comboRemaining']==0 and a.state['kills']==1 and a.state['power']==10
        assert len([d for d in a.state['drops'] if d[2]==aid])==1
        print('PASS early kill cancels remaining hits, single reward/drop/quest credit',flush=True)
        a.move(580);a.wait(lambda s:s['skillReadyMs']==0,timeout=5);a.send('ATTACK|2|2');a.wait(lambda s:s['comboRemaining']==2)
        a.send('ZONE|2');a.send('ZONE|1');a.wait(lambda s:s['zone']==1 and s['comboRemaining']==0)
        time.sleep(.55);assert len(hits(a,2))==1 and b.state['mobs'][1][2]==33
        print('PASS zone switch and immediate return cancel queued strikes',flush=True)
        a.move(840);a.wait(lambda s:s['skillReadyMs']==0,timeout=5);a.send('ATTACK|3|2');a.wait(lambda s:s['comboRemaining']==2)
        a.close();b.wait(lambda s:all(p[0]!=aid for p in s['players']));a=SessionClient(port,'RESUME|'+token);clients.append(a);a.wait(bool)
        time.sleep(.55);assert a.state['comboRemaining']==0 and b.state['mobs'][2][2]==33 and len(hits(b,3))==1 and a.state['skillReadyMs']>0
        print('PASS disconnect/resume cancels pending hits without refund or cooldown reset',flush=True)
    finally:
        for v in clients:
            try:v.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/ComboHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'ComboHarness',port):run(port)
