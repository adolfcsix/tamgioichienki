"""Actual TCP combat in seeded advanced region; no synthetic kill/reward mutation."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    try:
        for name in ('BossActor','BossWatch','BossOther'):
            c=SessionClient(port,'HELLO2|'+name+'|0');clients.append(c);c.wait(lambda s:s.get('map')==9)
        a,b,c=clients
        def boss(s):return next(m for m in s['mobs'] if m[0]==6)
        a.wait(lambda s:len(s['mobs'])==6);b.wait(lambda s:len(s['mobs'])==6);c.wait(lambda s:len(s['mobs'])==5)
        assert boss(a.state)[6:10]==[240,False,1,52]
        a.wait(lambda s:boss(s)[3]==2)
        # First actual attack during phase-1 windup, then dodge and return.
        a.send('ATTACK|6|0');a.wait(lambda s:boss(s)[2]==188)
        a.move(290);a.wait(lambda s:boss(s)[3]!=2)
        assert a.state['hp']==100,(a.state['hp'],boss(a.state))
        print('PASS boss spawn isolated to zone 2; actual strike and dodge telegraph',flush=True)
        aid=a.state['id']
        for i in range(8):
            m=boss(a.state)
            if m[2]==0:break
            if a.state['hp']<70:a.send('BEAN');time.sleep(.3)
            a.move(m[1]);a.send('ATTACK|6|0');time.sleep(.74)
            if 0<boss(a.state)[2]<=120:assert boss(a.state)[8]==2
        a.wait(lambda s:boss(s)[2]==0 and s['gold']==20)
        b.wait(lambda s:boss(s)[2]==0)
        assert a.state['power']==40 and a.state['potential']==20
        assert a.state['regionalQuest']=={'stage':0,'normal':0,'elite':0}
        drops=[d for d in a.state['drops'] if d[2]==aid]
        assert sorted((d[1],d[5]) for d in drops)==[(3,2),(6,1),(7,0)],drops
        assert c.state['gold']==0 and all(m[0]!=6 for m in c.state['mobs'])
        a.send('ATTACK|6|0');time.sleep(.25);assert a.state['gold']==20 and len([d for d in a.state['drops'] if d[2]==aid])==3
        print('PASS actual boss kill, phase two, exact reward and rare radar/stone/exceptional armor drops; no duplicate credit',flush=True)
        token=a.token();a.close();b.wait(lambda s:all(p[0]!=aid for p in s['players']))
        r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:s.get('map')==9)
        assert r.state['zone']==2 and r.state['gold']==20 and boss(r.state)[2]==0
        print('PASS resume preserves earned reward and shared boss death',flush=True)
        radar=next(d for d in r.state['drops'] if d[1]==6 and d[2]==aid)
        b.send('PICKUP|'+str(radar[0]));b.wait(lambda _:'E|DROP_OWNER' in b.lines)
        r.move(radar[3]);r.send('PICKUP|'+str(radar[0]));r.wait(lambda s:len(s['gear'])==1 and len(s['qualities'])==1)
        uid=r.state['gear'][0][0];assert r.state['qualities']=={uid:1}
        r.send('WEAR|'+uid);r.wait(lambda s:s['equipmentBonus']==4)
        r.send('PICKUP|'+str(radar[0]));r.wait(lambda _:'E|DROP_MISSING' in r.lines)
        print('PASS boss rare radar ownership, actual pickup, equip bonus and duplicate rejection',flush=True)
        armor=next(d for d in r.state['drops'] if d[1]==3 and d[2]==aid)
        r.move(armor[3]);r.send('PICKUP|'+str(armor[0]));r.wait(lambda s:len(s['gear'])==2 and len(s['qualities'])==2)
        aid_armor=next(g[0] for g in r.state['gear'] if g[1]==3)
        assert r.state['qualities'][aid_armor]==2
        r.send('WEAR|'+aid_armor);r.wait(lambda s:next(g for g in s['gear'] if g[0]==aid_armor)[2])
        assert r.state['equipmentBonus']==4 and r.state['defense']==5
        token=r.token();r.close();time.sleep(.4);r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:len(s.get('gear',[]))==2)
        assert r.state['qualities'][aid_armor]==2 and next(g for g in r.state['gear'] if g[0]==aid_armor)[2]
        print('PASS exceptional armor actual boss pickup, equip and resume',flush=True)
    finally:
        for v in clients:
            try:v.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/BossHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'BossHarness',port):run(port)
