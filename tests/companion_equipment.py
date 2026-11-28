"""TCP gear acceptance: fixture seeds resources and tutorial, purchases are real commands."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def gear(s):return s['petTraining']
    try:
        a=join('HELLO2|PetTraining|0');a.wait(lambda s:s['quest']==5 and s['gold']==50);a.move(650)
        b=join('HELLO2|Observer|0');aid=a.state['id']
        event(a,'PET|RECRUIT','PET_RECRUITED');a.wait(lambda s:s['petMode']==1)
        event(a,'PET_TRAIN|BRACER|0','PET_BRACER_OK');event(a,'PET_TRAIN|GUARD|0','PET_GUARD_OK')
        a.wait(lambda s:gear(s)['guard']==1 and gear(s)['bracer']==1 and s['gold']==25)
        br=gear(a.state)['bracerId'];gd=gear(a.state)['guardId'];assert br!=gd and gear(a.state)['damage']==12 and gear(a.state)['defense']==1
        b.wait(lambda s:any(p[0]==aid and p[7]==3 for p in s['companions']))
        event(a,'PET_TRAIN|GUARD|0','PET_TRAIN_STALE');event(a,'PET_REMOVE|not-a-uuid','PET_GEAR_UNAVAILABLE')
        event(a,'PET_REMOVE|'+br,'PET_REMOVE_OK');event(a,'PET_REMOVE|'+br,'PET_UNCHANGED');a.wait(lambda s:not gear(s)['bracerWorn'] and gear(s)['damage']==10)
        b.wait(lambda s:any(p[0]==aid and p[7]==2 for p in s['companions']))
        event(a,'PET_TRAIN|BRACER|1','PET_BRACER_OK');a.wait(lambda s:gear(s)['bracer']==2 and gear(s)['bracerId']==br and not gear(s)['bracerWorn'] and s['gold']==5)
        event(a,'PET_WEAR|'+br,'PET_WEAR_OK');a.wait(lambda s:gear(s)['damage']==14 and gear(s)['bracerWorn']);b.wait(lambda s:any(p[0]==aid and p[7]==3 for p in s['companions']))
        event(a,'PET_REMOVE|'+gd,'PET_REMOVE_OK');a.wait(lambda s:gear(s)['defense']==0)
        print('PASS TCP purchase, UUID stability, stored upgrade, replay and observer appearance',flush=True)
        a.move(120);a.send('HOME');a.wait(lambda s:s['privateHome']);b.wait(lambda s:not s['companions']);event(a,'PET_WEAR|'+gd,'PET_WEAR_OK');a.wait(lambda s:gear(s)['defense']==1)
        a.send('HOME');a.wait(lambda s:not s['privateHome']);event(a,'PET_REMOVE|'+gd,'PET_GEAR_FAR')
        token=a.token();a.close();time.sleep(.3);r=join('RESUME|'+token);r.wait(lambda s:gear(s)['bracerId']==br and gear(s)['guardId']==gd and gear(s)['bracerWorn'] and gear(s)['guardWorn']);assert r.state['gold']==5
        print('PASS TCP private home wear, room isolation, remote rejection and resume',flush=True)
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
