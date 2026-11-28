"""TCP recruit, follow/rest, room privacy and resume; fixture unlocks only main quest."""
from session_combat import SessionClient, ROOT, guest_server
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    try:
        a=join('HELLO2|PetFixture|0');b=join('HELLO2|Observer|0');a.wait(lambda s:s['quest']==5);aid=a.state['id']
        event(b,'PET|RECRUIT','PET_LOCKED');event(a,'PET|RECRUIT','PET_FAR');a.move(650)
        event(a,'PET|RECRUIT','PET_RECRUITED');a.wait(lambda s:s['petMode']==1);b.wait(lambda s:len(s['companions'])==1 and s['companions'][0][0]==aid and s['companions'][0][5:8]==[1,60,0])
        event(a,'PET|RECRUIT','PET_OWNED');event(a,'PET|FOLLOW','PET_UNCHANGED');assert a.state['gold']==0 and b.state['petMode']==0
        print('PASS TCP companion unlock, range, ownership, idempotence and shared visibility',flush=True)
        a.move(120);a.send('HOME');a.wait(lambda s:s['privateHome']);b.wait(lambda s:not s['companions']);assert len(a.state['companions'])==1
        event(a,'PET|REST','PET_REST');a.wait(lambda s:s['petMode']==2 and s['companions'][0][2]==320 and s['companions'][0][5:8]==[2,60,0])
        a.send('HOME');a.wait(lambda s:not s['privateHome'] and not s['companions']);event(a,'PET|FOLLOW','PET_FOLLOW');a.wait(lambda s:len(s['companions'])==1)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2);b.wait(lambda s:not s['companions']);assert len(a.state['companions'])==1
        print('PASS TCP private home rest, follow, zone isolation',flush=True)
        event(a,'PET|REST','PET_REST');a.wait(lambda s:s['petMode']==2);token=a.token();a.close();time.sleep(.25)
        r=join('RESUME|'+token);r.wait(lambda s:s['petMode']==2 and s['zone']==2);event(r,'PET|FOLLOW','PET_FOLLOW');r.wait(lambda s:len(s['companions'])==1)
        r.move(1380);r.send('PORTAL');r.wait(lambda s:s['map']==1 and len(s['companions'])==1);assert r.state['companions'][0][0]==aid
        print('PASS TCP resume preserves mode and companion follows across portal',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with guest_server(tmp,'CompanionHarness',port):run(port)
