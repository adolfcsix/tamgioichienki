"""TCP hard difficulty progression with fixture-seeded legal trained stats; production combat commands."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c);c.wait(lambda s:s.get('power',0)==240);return c
    def cmd(c,line,event):
        start=len(c.lines);c.send(line);c.wait(lambda _: 'E|'+event in c.lines[start:])
    def hit(c,mid,wave):
        for _ in range(20):
            s=c.state
            if s['dungeon'].get('wave')!=wave:return
            m=next((x for x in s['mobs'] if x[0]==mid),None)
            if not m or m[2]==0:return
            if s['hp']<80:c.send('BEAN');time.sleep(.15)
            if abs(c.x()-m[1])>45:c.move(m[1]-25)
            c.send(f'ATTACK|{mid}|0');time.sleep(.68)
        raise AssertionError(('attack limit',mid,c.state))
    try:
        a,b,c=[join(n,r) for n,r in [('RaidHardAlpha',0),('RaidHardBeta',1),('RaidHardIdle',2)]]
        cmd(a,'PARTY|CREATE','PARTY_CREATED')
        for q in [b,c]:
            cmd(a,'PARTY|INVITE|'+str(q.state['id']),'PARTY_INVITED');ticket=q.wait(lambda s:s['party']['invite'] is not None)['party']['invite']['ticket'];cmd(q,'PARTY|ACCEPT|'+ticket,'PARTY_JOINED')
        a.wait(lambda s:len(s['party']['members'])==3);cmd(a,'DUNGEON|START_HARD','DUNGEON_ENTERED');a.wait(lambda s:s['dungeon']['active']);assert a.state['dungeon']['difficulty']=='HARD' and a.state['mobs'][0][6]==120;b.wait(lambda s:s['dungeon']['active']);c.wait(lambda s:s['dungeon']['active'])
        for q,mid in [(a,1),(b,2),(a,3)]:hit(q,mid,1)
        a.wait(lambda s:s['dungeon'].get('wave')==2);b.wait(lambda s:s['dungeon'].get('wave')==2);assert a.state['gold']==b.state['gold']==0
        hit(a,4,2);hit(b,5,2);a.wait(lambda s:s['dungeon'].get('wave')==3);b.wait(lambda s:s['dungeon'].get('wave')==3);assert a.state['gold']==b.state['gold']==0
        print('PASS TCP waves 1 and 2, no intermediate currency',flush=True)
        c.send("INPUT|0|0");b.send("INPUT|0|0") # maintain idle connections without contributing damage
        hit(a,6,3);a.wait(lambda s:s['dungeon'].get('cleared'));b.wait(lambda s:s['dungeon'].get('cleared'));c.wait(lambda s:s['dungeon'].get('cleared'))
        assert a.state['power']+b.state['power']==585 and a.state['potential']+b.state['potential']==55 and a.state['gold']+b.state['gold']==45
        assert a.state['stones']==b.state['stones']==2 and c.state['gold']==c.state['stones']==0
        assert a.state['dungeon']['rewards']['seals']==b.state['dungeon']['rewards']['seals']==1 and c.state['dungeon']['rewards']['seals']==0
        assert a.state['dungeon']['rewards']['remaining']==b.state['dungeon']['rewards']['remaining']==2 and c.state['dungeon']['rewards']['remaining']==3
        assert a.state['dungeon']['damage']+b.state['dungeon']['damage']==1152
        assert len(a.state['gear'])==1 and not b.state['gear'] and not c.state['gear'];g=a.state['gear'][0];assert g[1] in (12,13,14,15,25);assert a.state['qualities'][g[0]]==1
        print('PASS TCP hard boss, fixed pool, rare racial gear and idle exclusion',flush=True)
        gold=a.state['gold'];a.send('ATTACK|6|0');time.sleep(.8);assert a.state['gold']==gold and len([x for x in a.lines if x.startswith('E|DUNGEON_REWARD|')])==1
        token=a.token();a.close();r=SessionClient(port,'RESUME|'+token);clients.append(r)
        # EOF processing may lag behind the new socket. Retry only the explicit pending status.
        deadline=time.monotonic()+3
        while True:
            r.wait(lambda s:bool(s) or 'E|RESUME_PENDING' in r.lines or 'E|RESUME_INVALID' in r.lines)
            if r.state:break
            assert 'E|RESUME_PENDING' in r.lines and 'E|RESUME_INVALID' not in r.lines and time.monotonic()<deadline
            r.close();time.sleep(.05);r=SessionClient(port,'RESUME|'+token);clients.append(r)
        r.wait(lambda s:s.get('map')==15);assert r.state['gold']==gold and r.state['stones']==2 and not r.state['dungeon']['active'] and r.state['gear']==[g] and r.state['qualities'][g[0]]==1
        assert r.state['dungeon']['rewards']['seals']==1 and r.state['dungeon']['rewards']['remaining']==2
        print('PASS TCP no repeated payout, resume retains guest reward outside room',flush=True)
    finally:
        for q in clients:
            try:q.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DungeonHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DungeonHarness',port):run(port)
