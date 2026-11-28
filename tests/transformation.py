"""TCP test: fixture unlocks and positions players; all transformation/combat commands real."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def observed(c,id):return any(p[0]==id and len(p)>8 and p[8] for p in c.state['players'])
    try:
        a=join('HELLO2|AscendOne|0');a.wait(lambda s:s['quest']==5 and s['map']==1)
        b=join('HELLO2|AscendTwo|0');b.wait(lambda s:s['map']==1)
        c=join('HELLO2|AscendThree|0');c.wait(lambda s:s['map']==1);c.send('ZONE|2');c.wait(lambda s:s['zone']==2)
        aid=a.state['id'];event(a,'TRANSFORM','TRANSFORM_OK');a.wait(lambda s:s['transformBonus']==6 and s['ki']==70)
        b.wait(lambda _:observed(b,aid));assert not observed(c,aid)
        event(a,'TRANSFORM','TRANSFORM_ACTIVE');assert a.state['ki']==70 and a.state['signatureDamage']==40
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==5 and s['comboRemaining']==0)
        a.wait(lambda _:sum(int(l.split('|')[4]) for l in a.lines if l.startswith(f'FX|{aid}|1|2|'))==40)
        print('PASS TCP transform scope, one KI debit, duplicate rejection and 40-damage combo',flush=True)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['transformMs']==0 and s['transformBonus']==0)
        event(a,'TRANSFORM','TRANSFORM_COOLDOWN');assert a.state['ki']==52 and a.state['signatureDamage']==34
        print('PASS TCP zone cancellation and cooldown retained',flush=True)
        event(b,'TRANSFORM','TRANSFORM_OK');b.wait(lambda s:s['transformMs']>0)
        token=b.token();b.close();time.sleep(.3);r=join('RESUME|'+token);r.wait(lambda s:s['transformMs']==0 and s['transformReadyMs']>0 and s['ki']==70)
        event(r,'TRANSFORM','TRANSFORM_COOLDOWN')
        print('PASS TCP resume cancels buff, retains KI and cooldown',flush=True)
        # Natural expiry without time manipulation. Keep sockets alive.
        event(c,'TRANSFORM','TRANSFORM_OK');c.wait(lambda s:s['transformMs']>0)
        for _ in range(15):
            c.send('PING');time.sleep(1)
            if c.state.get('transformMs')==0:break
        c.wait(lambda s:s['transformMs']==0 and s['transformReadyMs']>0)
        assert c.state['transformBonus']==0 and c.state['ki']==70
        print('PASS TCP natural duration expiry without KI refund',flush=True)
    finally:
        for cl in clients:
            try:cl.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/TransformationHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'TransformationHarness',port):run(port)
