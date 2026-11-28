"""Production TCP commands with test-only initial progress."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(name,race):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c);c.wait(lambda s:s.get('power',0)>=159);return c
    def cmd(c,line,event):
        start=len(c.lines);c.send(line);c.wait(lambda _: 'E|'+event in c.lines[start:])
    def team(a,b):
        cmd(a,'PARTY|CREATE','PARTY_CREATED');cmd(a,'PARTY|INVITE|'+str(b.state['id']),'PARTY_INVITED')
        ticket=b.wait(lambda s:s['party']['invite'] is not None)['party']['invite']['ticket'];cmd(b,'PARTY|ACCEPT|'+ticket,'PARTY_JOINED');a.wait(lambda s:len(s['party']['members'])==2)
    def active(c):return c.wait(lambda s:s['dungeon']['active'])['dungeon']['id']
    def out(c):return c.wait(lambda s:bool(s) and not s['dungeon']['active'] and s['map']==15)
    try:
        a,b,c,d,low,watch=[join(n,r) for n,r in [('Alpha',0),('Beta',1),('Gamma',2),('Delta',0),('LowHero',1),('PublicWatch',0)]]
        cmd(low,'DUNGEON|START','DUNGEON_NOT_LEADER');team(a,low);cmd(a,'DUNGEON|START','DUNGEON_REQUIREMENTS');assert a.state['map']==15 and low.state['map']==15
        cmd(a,'PARTY|LEAVE','PARTY_LEFT');cmd(low,'PARTY|LEAVE','PARTY_LEFT');team(a,b);team(c,d)
        cmd(b,'DUNGEON|START','DUNGEON_NOT_LEADER');cmd(a,'DUNGEON|START','DUNGEON_ENTERED');cmd(c,'DUNGEON|START','DUNGEON_ENTERED');k=active(a);l=active(c);assert k!=l and active(b)==k and active(d)==l
        a.wait(lambda s:len(s['players'])==2);c.wait(lambda s:len(s['players'])==2);assert {p[0] for p in a.state['players']}=={a.state['id'],b.state['id']};assert watch.state['map']==9 and not watch.state['dungeon']['active']
        cmd(a,'DUNGEON|START','DUNGEON_ACTIVE');cmd(b,'ZONE|1','DUNGEON_RESTRICTED');cmd(b,'PORTAL','DUNGEON_RESTRICTED');cmd(b,'QUEST','DUNGEON_RESTRICTED');cmd(a,'PARTY|KICK|'+str(b.state['id']),'DUNGEON_ACTIVE');cmd(watch,'DUNGEON|ENTER|'+str(k),'BAD_COMMAND')
        print('PASS TCP atomic admission, cross-race parties, unique rooms, unauthorized entry and escape rejected',flush=True)
        a.move(310);base=a.state.copy();watch_start=len(watch.lines);c_start=len(c.lines);a.send('ATTACK|1|1');a.wait(lambda s:s['mobs'][0][2]<75);b.wait(lambda s:s['mobs'][0][2]<75);time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==0);assert a.state['power']==base['power'] and a.state['gold']==base['gold'] and a.state['potential']==base['potential'];assert not a.state['drops'];assert c.state['mobs'][0][2]==75 and watch.state['mobs'][0][2]==75
        assert not any(x.startswith('FX|'+str(a.state['id'])+'|') for x in c.lines[c_start:]+watch.lines[watch_start:])
        print('PASS TCP actual combat isolation, shared team HP, no public reward or FX leak',flush=True)
        token=b.token();b.close();a.wait(lambda s:len(s['party']['members'])==1);br=SessionClient(port,'RESUME|'+token);clients.append(br);out(br);assert br.state['party']['id']==0
        cmd(a,'DUNGEON|LEAVE','DUNGEON_LEFT');out(a);cmd(c,'PARTY|LEAVE','PARTY_LEFT');out(c);assert d.wait(lambda s:s['party']['leader']==s['id'])['dungeon']['active'];cmd(d,'DUNGEON|LEAVE','DUNGEON_LEFT');out(d);assert not watch.state['dungeon']['active']
        print('PASS TCP disconnect, resume outside, voluntary exit, leader succession and team leave',flush=True)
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
