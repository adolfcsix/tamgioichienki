"""Socket tests for P0 jump, reconnect, and scoped combat effects."""
from integration import Client, ROOT, guest_server
import socket, subprocess, tempfile, time, threading

class SessionClient(Client):
    def __init__(self, port, hello):
        self.s=socket.create_connection(('127.0.0.1',port)); self.state={}; self.lines=[]
        threading.Thread(target=self.read,daemon=True).start(); self.send(hello)
    def token(self):
        self.wait(lambda _: any(l.startswith('SESSION|') for l in self.lines))
        return next(l.split('|')[1] for l in self.lines if l.startswith('SESSION|'))
    def y(self): return next(p[4] for p in self.state['players'] if p[0]==self.state['id'])

def run(port):
    clients=[]
    def connect(msg):
        c=SessionClient(port,msg);clients.append(c);return c
    a=connect('HELLO2|Alpha|0'); a.wait(bool); token=a.token(); aid=a.state['id']
    b=connect('HELLO|Beta|0'); b.wait(bool)
    c=connect('HELLO|Gamma|0'); c.wait(bool);c.send('ZONE|2');c.wait(lambda s:s.get('zone')==2)
    a.send('JUMP');a.wait(lambda s:a.y()<265);a.send('JUMP');a.wait(lambda s:a.y()==280)
    assert a.state['ki']==100
    print('PASS jump, airborne rejection, landing, KI unchanged',flush=True)
    a.move(210);a.send('QUEST');a.wait(lambda s:s.get('quest')==1)
    a.move(1380);a.send('PORTAL');a.wait(lambda s:s.get('map')==1)
    b.move(1380);b.send('PORTAL');b.wait(lambda s:s.get('map')==1)
    c.move(1380);c.send('PORTAL');c.wait(lambda s:s.get('map')==1)
    a.move(340);a.send('ATTACK|1|1');a.wait(lambda s:s.get('mobs',[[0,0,45]])[0][2]==22)
    a.wait(lambda _:any(l.startswith(f'FX|{aid}|1|1|23|') for l in a.lines));b.wait(lambda _:any(l.startswith(f'FX|{aid}|1|1|23|') for l in b.lines))
    time.sleep(.3);assert not any(l.startswith('FX|') for l in c.lines)
    assert c.state['mobs'][0][2]==45
    print('PASS authoritative combat FX, same-room delivery, zone isolation',flush=True)
    pending=connect('RESUME|'+token);pending.wait(lambda _: 'E|RESUME_PENDING' in pending.lines)
    assert not pending.state and a.state['id']==aid
    pending.close();print('PASS active token retryable, no session takeover',flush=True)
    previous=a.state.copy(); a.close();b.wait(lambda s:len(s.get('players',[]))==1)
    duplicate=connect('HELLO|Alpha|0');duplicate.wait(lambda _: 'E|NAME_TAKEN' in duplicate.lines)
    wrong=connect('RESUME|invalid');wrong.wait(lambda _: 'E|RESUME_INVALID' in wrong.lines)
    resumed=connect('RESUME|'+token);resumed.wait(bool);new=resumed.token();assert new!=token
    for key in ['id','map','zone','quest','ki','gold','power','potential','beans']:assert resumed.state[key]==previous[key],(key,resumed.state[key],previous[key])
    replay=connect('RESUME|'+token);replay.wait(lambda _: 'E|RESUME_INVALID' in replay.lines)
    print('PASS reconnect preserves identity/progress, duplicate-name guard, token rotation and replay rejection',flush=True)
    resumed.send('LOGOUT');b.wait(lambda s:len(s.get('players',[]))==1)
    invalid=connect('RESUME|'+new);invalid.wait(lambda _: 'E|RESUME_INVALID' in invalid.lines)
    fresh=connect('HELLO|Alpha|0');fresh.wait(bool);assert fresh.state['id']!=aid
    print('PASS explicit logout revokes resume token and releases name',flush=True)
    for cl in clients:
        try:cl.close()
        except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with guest_server(tmp,'Main',port):run(port)
