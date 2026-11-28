"""Real TCP level-up, resume and dynamic recovery; fixture seeds XP16 and a weakened mob."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    try:
        a=join('HELLO2|PetGrowth|0');a.wait(lambda s:s['petStats']['xp']==16)
        a.send('PET_ATTACK|1');a.wait(lambda s:s['petStats']['xp']==17)
        stats=a.state['petStats'];assert stats['level']==6 and stats['maxHp']==65 and stats['maxKi']==44 and stats['nextXp']==23 and stats['ki']==36 and stats['hp']<=50 and stats['damage']==18
        assert a.state['gold']==3
        event(a,'PET_ATTACK|1','PET_TARGET')
        print('PASS TCP companion level 5 to 6, one kill reward, no free heal or duplicate XP',flush=True)
        token=a.token();a.close();time.sleep(.25);r=join('RESUME|'+token);r.wait(lambda s:s['petStats']['xp']==17)
        assert r.state['petStats']['ki']==36 and r.state['petStats']['maxHp']==65
        event(r,'PET|RECOVER','PET_RECOVER_HOME');event(r,'PET|REST','PET_REST')
        r.move(65);r.send('PORTAL');r.wait(lambda s:s['map']==0);r.move(120);r.send('HOME');r.wait(lambda s:s['privateHome'])
        event(r,'PET|RECOVER','PET_RECOVERED');r.wait(lambda s:s['petStats']['hp']==65 and s['petStats']['ki']==44)
        event(r,'PET|RECOVER','PET_UNCHANGED');assert r.state['petStats']['xp']==17
        print('PASS TCP resume, dynamic private recovery and idempotent full recovery',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionProgressionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CompanionProgressionHarness',port):run(port)
