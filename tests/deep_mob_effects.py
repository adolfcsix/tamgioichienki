"""TCP production tick: on-hit slow and drain, real zone reset and reconnect."""
from session_combat import SessionClient, ROOT
import subprocess,socket,tempfile,time

def run(port):
    for race,duration in [(0,900),(1,1200),(2,0)]:
        c=SessionClient(port,f'HELLO2|Effects{race}|{race}')
        try:
            c.wait(lambda s:s.get('map')==16+race);token=c.token()
            c.wait(lambda s:s.get('hp',100)<100)
            if race==2:
                assert c.state['ki']==96 and c.state['deepEffects']['slowMs']==0,c.state
            else:
                assert 0<c.state['deepEffects']['slowMs']<=duration,c.state
                x=c.x();c.send('INPUT|1|0');c.wait(lambda s:c.x()>x)
                assert (c.x()-x)%5==0 and c.state['deepEffects']['slowMs']>0,(x,c.x(),c.state)
                c.send('INPUT|0|0')
                if race==1:
                    c.send('ZONE|2');c.wait(lambda s:s.get('zone')==2)
                    assert c.state['deepEffects']['slowMs']==0,c.state
                else:
                    assert c.state['deepEffects']['slowMs']>0,c.state
            hp,ki=c.state['hp'],c.state['ki'];c.close();time.sleep(.15)
            c=SessionClient(port,'RESUME|'+token);c.wait(bool)
            assert c.state['deepEffects']['slowMs']==0 and c.state['ki']==ki and c.state['hp']==hp,c.state
            print(f'PASS TCP race {race}: authoritative status, resource and session cleanup',flush=True)
        finally:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DeepMobEffectsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DeepMobEffectsHarness',port):run(port)
