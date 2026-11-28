from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    try:
        a=connect('HELLO2|LedgerStar|2');a.wait(lambda s:s.get('map')==5 and s.get('signatureRank')==1)
        a.send('ATTACK|1|1');a.wait(lambda s:s.get('ki')==88)
        assert a.state['boltReadyMs']>0 and a.state['signatureReadyMs']==0
        time.sleep(.65);a.send('ATTACK|1|2');a.wait(lambda s:s.get('ki')==63)
        assert a.state['boltReadyMs']>0 and a.state['signatureReadyMs']>0
        token=a.token();a.close();time.sleep(.15);r=connect('RESUME|'+token);r.wait(lambda s:s.get('ki')==63)
        assert r.state['signatureReadyMs']>0 and r.state['boltReadyMs']>0
        print('PASS TCP bolt then signature before bolt cooldown ends; independent timers survive resume',flush=True)
        h=connect('HELLO2|LedgerHuman|0');h.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'))
        h.send('TRAIN_SUPPORT|5|1');h.wait(lambda s:s.get('potential')==80)
        assert [s['rank'] for s in h.state['support']['skills']]==[2,1]
        h.send('TRAIN_SUPPORT|5|1');h.wait(lambda _: 'E|SUPPORT_STALE' in h.lines);assert h.state['potential']==80
        token=h.token();h.close();time.sleep(.15);h=connect('RESUME|'+token);h.wait(lambda s:s.get('potential')==80)
        assert [s['rank'] for s in h.state['support']['skills']]==[2,1]
        print('PASS TCP support mastery, stale upgrade rejection and resume',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/SkillLedgerHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'SkillLedgerHarness',port):run(port)
