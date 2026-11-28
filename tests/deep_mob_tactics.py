"""Actual server tick and TCP snapshots with test-only player placement."""
from session_combat import SessionClient, ROOT
import subprocess,socket,tempfile,time

def run(port):
    for race,expected in [(0,88),(1,100),(2,70)]:
        c=SessionClient(port,f'HELLO2|Tactics{race}|{race}')
        try:
            c.wait(lambda s:s.get('map')==16+race)
            profile=c.state['frontierEcology']['species']['5' if race==2 else '1']
            assert profile['range']==[60,38,46][race] and profile['passive']==(race==1)
            if race==1:
                time.sleep(1.8);assert c.state['hp']==100 and c.state['mobs'][0][3]==0
                c.send('ATTACK|1|0');c.wait(lambda s:s.get('hp',100)<100)
                assert c.state['hp']==89,c.state['hp']
                print('PASS TCP passive swamp scout ignores proximity, retaliates after player attack',flush=True)
            else:
                c.wait(lambda s:s.get('hp',100)<100)
                assert c.state['hp']==expected,(race,c.state['hp'])
                print(f'PASS TCP race {race}: authoritative {100-expected} damage with tactic metadata',flush=True)
        finally:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DeepMobTacticsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DeepMobTacticsHarness',port):run(port)
