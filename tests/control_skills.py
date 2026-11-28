from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    def skills(s):return s.get('controlSkills',{}).get('skills',[])
    try:
        a=connect('HELLO2|ControlHero|0');a.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'))
        a.send('LEARN_CONTROL|8');a.wait(lambda s:s.get('potential')==70 and skills(s)[0]['learned'])
        a.send('LEARN_CONTROL|8');a.wait(lambda _:'E|CONTROL_ALREADY' in a.lines)
        a.send('LEARN_CONTROL|9');a.wait(lambda s:s.get('map')==1 and s.get('potential')==40)
        a.send('CONTROL|8|1');a.wait(lambda s:s.get('ki')==82 and s.get('controlSkills',{}).get('stunned',{}).get('1',0)>0)
        assert skills(a.state)[0]['readyMs']>0 and skills(a.state)[1]['readyMs']==0
        time.sleep(.65);a.send('CONTROL|9|-1');a.wait(lambda s:s.get('ki')==70)
        assert next(p[3] for p in a.state['players'] if p[0]==a.state['id'])==194
        assert all(k['readyMs']>0 for k in skills(a.state))
        token=a.token();a.close();time.sleep(.2);b=connect('RESUME|'+token);b.wait(lambda s:s.get('ki')==70)
        assert all(k['learned'] and k['readyMs']>0 for k in skills(b.state))
        print('PASS TCP explicit learn, duplicate rejection, stun, independent blink and session resume')
        c=connect('HELLO|ControlOther|1');c.wait(lambda s:s.get('potential')==100)
        c.send('LEARN_CONTROL|8');c.wait(lambda _:'E|CONTROL_INVALID' in c.lines);assert c.state['potential']==100 and not skills(c.state)
        print('PASS TCP race isolation')
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/ControlSkillsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'ControlSkillsHarness',port):run(port)
