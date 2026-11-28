"""Local real TCP express travel and field supply integration."""
from session_combat import SessionClient, ROOT
import subprocess,socket,tempfile,time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);return c
    try:
        a=join('HELLO2|FieldLock|0');a.wait(lambda s:s.get('map')==15);a.send('FIELD_TRAVEL|OUT');a.wait(lambda _:'E|DEEP_LOCKED' in a.lines);assert a.state['gold']==50
        print('PASS TCP prerequisite lock, no charge',flush=True)
        for race in range(3):
            a=join(f'HELLO2|FieldHero{race}|{race}');a.wait(lambda s:s.get('map')==15 and s.get('fieldServices',{}).get('unlocked'))
            a.send(f'FIELD_TRAVEL|{16+(race+1)%3}');a.wait(lambda _:'E|BAD_COMMAND' in a.lines);assert a.state['map']==15
            a.send('FIELD_TRAVEL|OUT');a.wait(lambda s:s.get('map')==16+race and s.get('gold')==40 and s.get('fieldServices',{}).get('near'));assert a.state['zone']==2
            a.send('FIELD_TRAVEL|OUT');a.wait(lambda _:'E|FIELD_FAR' in a.lines);assert a.state['gold']==40
            a.send('BUY|24|1');a.wait(lambda _:'E|SHOP_FAR' in a.lines)
            a.send('BUY|1|2');a.wait(lambda s:s.get('beans')==5 and s.get('gold')==34)
            a.send('BUY|7|1');a.wait(lambda s:s.get('stones')==1 and s.get('gold')==26)
            token=a.token();a.close();time.sleep(.25);b=join('RESUME|'+token);b.wait(lambda s:s.get('map')==16+race and s.get('stones')==1);assert b.state['gold']==26 and b.state['zone']==2
            b.send('FIELD_TRAVEL|BACK');b.wait(lambda s:s.get('map')==15);assert b.state['gold']==26 and b.state['zone']==1
            print(f'PASS TCP race {race}: target rejection, fare, restricted supplies, resume, free return',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FieldServicesHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'FieldServicesHarness',port):run(port)
