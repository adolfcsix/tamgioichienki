"""TCP opt-in auto combat and scene cancellation; test-only quest unlock."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def pet(s):return next(p for p in s['companions'] if p[0]==aid)
    def hits(c):return [l for l in c.lines if l.startswith(f'PETFX|{aid}|')]
    try:
        a=join('HELLO2|PetFixture|0');aid=a.state['id'];a.wait(lambda s:s['quest']==5)
        event(a,'PET_ASSIST|1','PET_ASSIST_UNAVAILABLE');a.move(650);event(a,'PET|RECRUIT','PET_RECRUITED')
        event(a,'PET_ASSIST|1','PET_ASSIST_UNAVAILABLE');a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        b=join('HELLO2|Observer|0');b.send('ZONE|2');b.wait(lambda s:s['zone']==2);b.move(1380);b.send('PORTAL');b.wait(lambda s:s['map']==1)
        a.move(270);a.wait(lambda s:len(s['companions'])==1);x=pet(a.state)[2];assert not a.state['petAssist']
        event(a,'PET_ASSIST|1','PET_ASSIST_ON');a.wait(lambda s:s['petAssist'] and s['petStats']['ki']==36,timeout=5)
        assert pet(a.state)[2]>x and a.state['ki']==100
        a.wait(lambda _:len(hits(a))>=1);event(a,'PET_ASSIST|0','PET_ASSIST_OFF');a.wait(lambda s:not s['petAssist']);n=len(hits(a));time.sleep(1.35);assert len(hits(a))==n and not hits(b)
        print('PASS TCP opt-in independent movement, autonomous strike, separate KI, disable and zone isolation',flush=True)
        event(a,'PET_ASSIST|1','PET_ASSIST_ON');a.wait(lambda s:s['petStats']['xp']==1 and s['gold']==3,timeout=12)
        assert a.state['power']==10 and a.state['potential']==5 and a.state['petStats']['ki']==16 and len(a.state['drops'])==1
        print('PASS TCP autonomous kill credits owner and companion XP exactly once',flush=True)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and not s['petAssist']);b.wait(lambda s:any(p[0]==aid for p in s['companions']));n=len(hits(a));time.sleep(1.35);assert len(hits(a))==n
        event(a,'PET_ASSIST|1','PET_ASSIST_ON');a.wait(lambda s:s['petAssist']);b.wait(lambda _:len(hits(b))>=1,timeout=5);token=a.token();a.close();time.sleep(.3);r=join('RESUME|'+token);r.wait(lambda s:not s['petAssist'] and s['petMode']==1);n=len(hits(r));time.sleep(1.35);assert len(hits(r))==n
        event(r,'PET_ASSIST|1','PET_ASSIST_ON');event(r,'PET|REST','PET_REST');r.wait(lambda s:not s['petAssist'] and s['petMode']==2)
        print('PASS TCP zone, disconnect/resume and rest cancel autonomous assistance',flush=True)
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
