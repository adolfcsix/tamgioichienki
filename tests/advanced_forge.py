"""Real guest TCP with seeded +3 gear. No probabilistic pass condition."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|ForgeNew{race}|{race}'); b=None
        try:
            a.wait(lambda s:s.get('forgeNear') and s.get('gold')==1000 and s.get('gear'))
            uid=a.state['gear'][0][0];ticket=a.state['forgeTicket'];assert a.state['forgeChances']==[100,100,100,40,40,40,15,15,5,0]
            a.send(f'FORGE|{uid}|3');a.wait(lambda _:'E|FORGE_STALE' in a.lines)
            assert a.state['gold']==1000
            command=f'FORGE|{uid}|3|{ticket}';a.send(command);a.wait(lambda s:s['gold']==975 and s['stones']==96 and s['forgeTicket']!=ticket)
            rank=a.state['refinements'][uid];assert rank in (3,4)
            event='FORGE_OK' if rank==4 else 'FORGE_PROTECTED_FAIL';a.wait(lambda _:f'E|{event}' in a.lines)
            count=a.lines.count('E|FORGE_STALE');a.send(command);a.wait(lambda _:a.lines.count('E|FORGE_STALE')>count)
            assert a.state['gold']==975 and a.state['stones']==96
            token=a.token();a.close();time.sleep(.35);b=SessionClient(port,'RESUME|'+token);b.wait(lambda s:s.get('gold')==975)
            assert b.state['refinements'][uid]==rank and b.state['stones']==96 and b.state['forgeTicket']!=ticket
            b.send(command);b.wait(lambda _:'E|FORGE_STALE' in b.lines);assert b.state['gold']==975
            print(f'PASS TCP race {race}: {event}, single debit, replay and resume',flush=True)
        finally:
            for c in (a,b):
                if c:
                    try:c.close()
                    except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/AdvancedForgeHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'AdvancedForgeHarness',port):run(port)
