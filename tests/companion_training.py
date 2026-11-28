"""Real TCP training and ranged combat; fixture seeds tutorial, XP and resources only."""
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
        a=join('HELLO2|PetTraining|0');a.wait(lambda s:s['quest']==5 and s['gold']==50);a.move(650)
        event(a,'PET_TRAIN|BRACER|0','PET_UNAVAILABLE');event(a,'PET|RECRUIT','PET_RECRUITED');a.wait(lambda s:s['petMode']==1)
        event(a,'PET_TRAIN|BRACER|0','PET_BRACER_OK');event(a,'PET_TRAIN|BRACER|0','PET_TRAIN_STALE');event(a,'PET_TRAIN|ORB|0','PET_ORB_OK');event(a,'PET_TRAIN|ORB|1','PET_LEVEL_LOW')
        a.wait(lambda s:s['petTraining']['bracer']==1 and s['petTraining']['orb']==1 and s['gold']==40 and s['potential']==22)
        assert a.state['petTraining']['damage']==12 and a.state['petTraining']['orbDamage']==18 and a.state['equipmentBonus']==0
        print('PASS TCP trainer purchase, learn, stale and level checks, owner stats unchanged',flush=True)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1);a.move(340)
        b=join('HELLO2|PetObserver|0');b.send('ZONE|2');b.wait(lambda s:s['zone']==2)
        event(a,'PET_TRAIN|BRACER|1','PET_FAR');event(a,'PET_ATTACK|1|2','PET_SIGNATURE_LOCKED');event(a,'PET_ATTACK|1|3','BAD_SKILL')
        aid=a.state['id'];a.send('PET_ATTACK|1|1');a.wait(lambda s:hp(s)==27 and s['petStats']['ki']==32)
        a.wait(lambda _:any(l.startswith(f'PETFX|{aid}|1|18|') and l.endswith('|1') for l in a.lines));event(a,'PET_ATTACK|1','PET_COOLDOWN')
        a.wait(lambda s:s['petStats']['readyMs']==0,4);a.send('PET_ATTACK|1');a.wait(lambda s:hp(s)==15 and s['petStats']['ki']==28)
        a.wait(lambda s:s['petStats']['readyMs']==0,4);a.send('PET_ATTACK|1|1');a.wait(lambda s:hp(s)==0 and s['petStats']['ki']==20 and s['petStats']['xp']==4 and s['gold']==43)
        assert a.state['potential']==27 and a.state['ki']==100 and a.state['power']==10 and len(a.state['drops'])==1
        event(a,'PET_ATTACK|1|1','PET_TARGET');assert not any(l.startswith('PETFX|') for l in b.lines)
        print('PASS TCP ranged and basic attacks, shared cooldown, exact KI, single reward and zone isolation',flush=True)
        token=a.token();a.close();time.sleep(.25);r=join('RESUME|'+token);r.wait(lambda s:s['petTraining']['orb']==1 and s['petStats']['xp']==4)
        assert r.state['petTraining']['bracer']==1 and r.state['gold']==43 and r.state['petStats']['ki']==20
        print('PASS TCP resume preserves learned skill, bracer, resources and XP',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionTrainingHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CompanionTrainingHarness',port):run(port)
