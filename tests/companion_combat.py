"""Real TCP attacks and recovery. Existing CompanionHarness unlocks quest only."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def hp(s): return next(m[2] for m in s['mobs'] if m[0]==1)
    try:
        a=join('HELLO2|PetFixture|0');a.wait(lambda s:s['quest']==5);a.move(650);event(a,'PET|RECRUIT','PET_RECRUITED');a.wait(lambda s:s['petMode']==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1);a.move(340)
        b=join('HELLO2|Observer|0');b.send('ZONE|2');b.wait(lambda s:s['zone']==2)
        event(b,'PET_ATTACK|1','PET_UNAVAILABLE');aid=a.state['id'];a.send('PET_ATTACK|1');a.wait(lambda s:hp(s)==37 and s['petStats']['ki']==36)
        a.wait(lambda _:any(l.startswith(f'PETFX|{aid}|1|8|') for l in a.lines));event(a,'PET_ATTACK|1','PET_COOLDOWN');assert a.state['ki']==100
        a.send('ATTACK|1|1');a.wait(lambda s:hp(s)==14);time.sleep(.65);a.send('ATTACK|1|0');a.wait(lambda s:hp(s)==2)
        a.wait(lambda s:s['petStats']['readyMs']==0);a.send('PET_ATTACK|1');a.wait(lambda s:hp(s)==0 and s['petStats']['xp']==1 and s['petStats']['ki']==32 and s['gold']==3)
        assert a.state['power']==10 and a.state['potential']==5 and len(a.state['drops'])==1
        event(a,'PET_ATTACK|1','PET_TARGET');assert not any(l.startswith('PETFX|') for l in b.lines)
        print('PASS TCP owner-directed damage, cooldown, separate KI, single kill credit and XP, zone isolation',flush=True)
        before=a.state['petStats'];token=a.token();a.close();time.sleep(.25);r=join('RESUME|'+token);r.wait(lambda s:s['petStats']['xp']==1);assert r.state['petStats']['ki']==before['ki'] and r.state['petStats']['hp']==before['hp']
        event(r,'PET|RECOVER','PET_RECOVER_HOME');event(r,'PET|REST','PET_REST');event(r,'PET_ATTACK|1','PET_UNAVAILABLE')
        r.move(65);r.send('PORTAL');r.wait(lambda s:s['map']==0);r.move(120);r.send('HOME');r.wait(lambda s:s['privateHome']);event(r,'PET|RECOVER','PET_RECOVERED');r.wait(lambda s:s['petStats']['hp']==60 and s['petStats']['ki']==40);assert r.state['petStats']['xp']==1
        event(r,'PET|RECOVER','PET_UNCHANGED');print('PASS TCP resume, rest disables combat, private recovery preserves XP',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CompanionHarness',port):run(port)
