from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    try:
        for race,gain,kg in [(0,5,5),(1,7,4),(2,4,5)]:
            a=connect(f'HELLO2|Stat{race}|{race}');a.wait(lambda s:s.get('potential')==100)
            assert a.state['maxHp']==a.state['maxKi']==100
            a.send('TRAIN_STAT|HP|0');a.wait(lambda s:s.get('maxHp')==100+gain);assert a.state['hp']==100 and a.state['potential']==85
            a.send('TRAIN_STAT|HP|0');a.wait(lambda _:'E|TRAIN_STALE' in a.lines)
            a.send('TRAIN_STAT|KI|0');a.wait(lambda s:s.get('maxKi')==100+kg);assert a.state['ki']==100 and a.state['potential']==70
            a.send('TRAIN_STAT|DEFENSE|0');a.wait(lambda s:s.get('defense')==1);assert a.state['potential']==40
            a.send('BEAN');a.wait(lambda s:s.get('hp')==100+gain and s.get('ki')==100+kg);assert a.state['beans']==2
            a.send('TRAIN_STAT|DEFENSE|1');a.wait(lambda _:'E|TRAIN_LOW' in a.lines);assert a.state['potential']==40
            token=a.token();a.close();time.sleep(.25);r=connect('RESUME|'+token);r.wait(lambda s:s.get('maxHp')==100+gain);assert r.state['maxKi']==100+kg and r.state['defense']==1 and r.state['potential']==40 and r.state['hp']==100+gain
            print(f'PASS TCP race {race}: HP/KI/defense training, stale guard, bean recovery, low potential and resume',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StatTrainingHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StatTrainingHarness',port):run(port)
