"""Production protocol test with seeded progress; real TCP, no database."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(msg):
        c=SessionClient(port,msg);clients.append(c);return c
    def spec(c,id):return next(s for s in c.state['support']['skills'] if s['id']==id)
    try:
        a=connect('HELLO2|SupportHuman|0');b=connect('HELLO|SupportGreen|1');c=connect('HELLO|SupportStar|2')
        for p in (a,b,c):p.wait(lambda s:s.get('hp')==50 and s.get('signatureRank')==1)
        assert [s['id'] for s in a.state['support']['skills']]==[5,6]
        assert [s['id'] for s in b.state['support']['skills']]==[7] and not c.state['support']['skills']
        c.send('SUPPORT|5');c.wait(lambda _: 'E|SUPPORT_INVALID' in c.lines)
        a.send('SUPPORT|5');a.wait(lambda s:s.get('hp')==85 and s.get('ki')==40);assert spec(a,5)['readyMs']>0
        b.send('SUPPORT|7');b.wait(lambda s:s.get('hp')==74 and s.get('ki')==75);assert spec(b,7)['readyMs']>0
        time.sleep(.65);a.send('SUPPORT|6');a.wait(lambda s:s['support']['shieldRemaining']==25 and s['ki']==20)
        assert spec(a,5)['readyMs']>0 and spec(a,6)['readyMs']>0 and a.state['skillReadyMs']==0
        assert b.state['support']['shieldRemaining']==0 and c.state['hp']==50 and c.state['ki']==60
        print('PASS TCP race validation, self restoration, independent cooldown and shield isolation',flush=True)
        token=a.token();a.close();time.sleep(.4);r=connect('RESUME|'+token);r.wait(lambda s:s.get('id')==a.state['id'])
        assert r.state['support']['shieldRemaining']==0 and spec(r,5)['readyMs']>0 and spec(r,6)['readyMs']>0
        r.send('SUPPORT|5');r.wait(lambda _: 'E|SUPPORT_COOLDOWN' in r.lines)
        assert r.state['ki']==20
        print('PASS TCP resume clears active shield but retains cooldown and rejects replay',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/SupportSkillsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'SupportSkillsHarness',port):run(port)
