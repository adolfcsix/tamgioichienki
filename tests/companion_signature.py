"""TCP racial signature and guard mode, session restoration. Fixture seeds level six."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race,(name,ki,dmg) in enumerate([('Liên Võ',10,32),('Sinh Mộc',10,24),('Tinh Tiễn',12,28)]):
        clients=[]
        def join(msg):
            c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
        def event(c,cmd,name):
            msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
        try:
            a=join(f'HELLO2|PetSig{race}|{race}');a.wait(lambda s:s.get('petSignature',{}).get('unlocked',False))
            spec=a.state['petSignature'];assert spec['name']==name and spec['damage']==dmg and spec['ki']==ki
            a.send('PET_ATTACK|1|2');a.wait(lambda s:s['petStats']['ki']==44-ki)
            a.wait(lambda _:any(x.startswith(f'PETFX|{a.state["id"]}|1|{dmg}|') for x in a.lines))
            event(a,'PET_ATTACK|1|0','PET_COOLDOWN')
            event(a,'PET_ASSIST|2','PET_GUARD_ON');a.wait(lambda s:s['petAssistMode']==2)
            event(a,'PET_ASSIST|0','PET_ASSIST_OFF');a.wait(lambda s:s['petAssistMode']==0)
            event(a,'PET_ASSIST|2','PET_GUARD_ON');a.wait(lambda s:s['petAssistMode']==2)
            token=a.token();a.close();time.sleep(.2);r=join('RESUME|'+token);r.wait(lambda s:s['petSignature']['unlocked'])
            assert r.state['petAssistMode']==0 and not r.state['petAssist'] and r.state['petStats']['ki']==44-ki
            print(f'PASS TCP {name}: damage {dmg}, KI {ki}, shared cooldown, guard mode and resume',flush=True)
            if race==0:
                event(r,'PET_ASSIST|2','PET_GUARD_ON');r.wait(lambda s:s['petStats']['ki']==44-2*ki,timeout=6)
                assert r.state['petStats']['xp']==18
                event(r,'PET_ASSIST|0','PET_ASSIST_OFF')
                print('PASS TCP guard automatically uses signature against owner attacker and credits kill',flush=True)
        finally:
            for c in clients:
                try:c.close()
                except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CompanionSignatureHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CompanionSignatureHarness',port):run(port)
