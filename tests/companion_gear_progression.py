"""TCP: fixture seeds old equipment and max XP, upgrades and wear are actual commands."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    try:
        for race in range(3):
            a=join(f'HELLO2|GearHero{race}|{race}');a.wait(lambda s:s['gold']==1000 and s['petTraining']['bracer']==3);a.move(650)
            g=a.state['petTraining'];b,gid=g['bracerId'],g['guardId']
            for rank in range(3,6):
                event(a,f'PET_TRAIN|BRACER|{rank}','PET_BRACER_OK');event(a,f'PET_TRAIN|BRACER|{rank}','PET_TRAIN_STALE');event(a,f'PET_TRAIN|GUARD|{rank}','PET_GUARD_OK')
            a.wait(lambda s:s['petTraining']['guard']==6 and s['petTraining']['bracer']==6 and s['gold']==430 and s['stones']==0)
            g=a.state['petTraining'];assert g['bracerId']==b and g['guardId']==gid and g['damage']==38+(2 if race==0 else 0) and g['defense']==6+(2 if race==1 else 0)
            assert a.state['petSignature']['damage']==g['damage']+[14,6,13][race]
            event(a,'PET_TRAIN|BRACER|6','PET_TRAIN_MAX');event(a,'PET_REMOVE|'+b,'PET_REMOVE_OK');a.wait(lambda s:not s['petTraining']['bracerWorn'])
            token=a.token();a.close();time.sleep(.3);r=join('RESUME|'+token);r.wait(lambda s:s['petTraining']['bracerId']==b and not s['petTraining']['bracerWorn']);assert r.state['gold']==430 and r.state['stones']==0
            event(r,'PET_WEAR|'+b,'PET_WEAR_OK');r.wait(lambda s:s['petTraining']['bracerWorn']);r.close()
            print(f'PASS TCP race {race}: rank +6, cost, replay, aptitude, signature, UUID and resume',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionGearProgressionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CompanionGearProgressionHarness',port):run(port)
