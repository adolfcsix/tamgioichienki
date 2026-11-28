"""Real TCP attacks on fixture-positioned low-HP mobs, scoped story hunt credit and resume."""
from session_combat import SessionClient, ROOT
import socket,subprocess,tempfile,time

def run(port):
    for race in range(3):
        c=SessionClient(port,f'HELLO2|HuntHero{race}|{race}')
        try:
            c.wait(lambda s:s.get('map')==16+race and s.get('story',{}).get('chapter')==5)
            def kill(id):
                c.send(f'ATTACK|{id}|0');c.wait(lambda s:any(m[0]==id and m[2]==0 for m in s['mobs']));time.sleep(.65)
            kill(1);assert c.state['story']['guards']==0 and c.state['story']['elites']==0
            kill(4);assert c.state['story']['guards']==1
            kill(5);assert c.state['story']['elites']==1 and not c.state['story']['ready']
            token=c.token();c.close();time.sleep(.2);c=SessionClient(port,'RESUME|'+token);c.wait(lambda s:s.get('story',{}).get('guards')==1 and s['story']['elites']==1)
            c.send('ZONE|2');c.wait(lambda s:s.get('zone')==2);kill(4)
            assert c.state['story']['guards']==2 and c.state['story']['elites']==1 and c.state['story']['ready']
            print(f'PASS TCP race {race}: real ATTACK wrong-role rejection, guard/elite credit, resume, second zone guard',flush=True)
        finally:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryHuntHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoryHuntHarness',port):run(port)
