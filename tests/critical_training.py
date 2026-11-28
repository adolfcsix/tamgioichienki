from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    def training(s):return s.get('statTraining',{})
    try:
        for race,base in [(0,23),(1,20),(2,26)]:
            a=connect(f'HELLO2|Crit{race}|{race}');a.wait(lambda s:s.get('potential')==1500)
            assert training(a.state)['criticalChance']==0
            for rank in range(10):
                a.send(f'TRAIN_STAT|CRITICAL|{rank}');a.wait(lambda s:training(s).get('criticalRank')==rank+1)
            assert a.state['potential']==200 and training(a.state)['criticalChance']==(20 if race==2 else 10)
            a.send('TRAIN_STAT|CRITICAL|9');a.wait(lambda _:'E|TRAIN_STALE' in a.lines)
            a.send('TRAIN_STAT|CRITICAL|10');a.wait(lambda _:'E|TRAIN_MAX' in a.lines)
            a.send('ATTACK|1|1');a.wait(lambda _:any(l.startswith('HIT|1|') for l in a.lines))
            a.wait(lambda _:any(l.startswith('FX|') for l in a.lines));time.sleep(.2)
            damage=int(next(l.split('|')[2] for l in a.lines if l.startswith('HIT|1|')))
            assert damage in (base,3*base//2),damage
            assert ('E|CRITICAL_HIT' in a.lines)==(damage!=base)
            token=a.token();a.close();time.sleep(.25);r=connect('RESUME|'+token);r.wait(lambda s:training(s).get('criticalRank')==10)
            assert training(r.state)['criticalChance']==(20 if race==2 else 10) and r.state['potential']==200
            print(f'PASS TCP race {race}: critical training, cap, replay, direct damage {damage}, matching event and resume',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CriticalTrainingHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'CriticalTrainingHarness',port):run(port)
