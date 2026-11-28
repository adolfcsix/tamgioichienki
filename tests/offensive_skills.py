from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    def skill(s):return s.get('offensiveSkills',{}).get('skills',[{}])[0]
    def pending(s):return s.get('offensiveSkills',{}).get('pending',0)
    try:
        a=connect('HELLO2|OffensePierce|1');a.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'))
        a.send('LEARN_OFFENSE|11');a.wait(lambda _:'E|OFFENSE_INVALID' in a.lines)
        a.send('LEARN_OFFENSE|10');a.wait(lambda s:s.get('map')==3 and skill(s).get('learned'));assert a.state['potential']==60
        a.send('OFFENSE|10|1');a.wait(lambda s:pending(s)==10 and s.get('ki')==72);assert not any(l.startswith('HIT|') for l in a.lines)
        a.send('INPUT|1|0');a.send('INPUT|0|0');a.wait(lambda _:'E|OFFENSE_INTERRUPTED' in a.lines);time.sleep(.8);assert not any(l.startswith('HIT|') for l in a.lines)
        a.send('OFFENSE|10|1');a.wait(lambda _:'E|SKILL_COOLDOWN' in a.lines);token=a.token();a.close();time.sleep(.25)
        b=connect('RESUME|'+token);b.wait(lambda s:skill(s).get('readyMs',0)>0);assert b.state['ki']==72 and pending(b.state)==0
        print('PASS TCP explicit learn, race guard, cancel, cooldown and resume',flush=True)
        v=connect('HELLO|OffenseVolley|2');v.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'));v.send('LEARN_OFFENSE|11');v.wait(lambda s:s.get('map')==5 and skill(s).get('learned'))
        v.send('OFFENSE|11|1');v.wait(lambda _:'E|OFFENSE_FINISHED' in v.lines);hits=[l for l in v.lines if l.startswith('HIT|1|')];assert len(hits)==3 and all(l=='HIT|1|18' for l in hits),hits
        assert v.state.get('ki')==68;print('PASS TCP volley scheduled damage and bounded hit count',flush=True)
        a2=connect('HELLO|OffenseBeam|1');a2.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'));a2.send('LEARN_OFFENSE|10');a2.wait(lambda s:s.get('map')==3 and skill(s).get('learned'));a2.send('OFFENSE|10|2');a2.wait(lambda _:'E|OUT_OF_RANGE' in a2.lines);assert a2.state['ki']==100
        a2.send('OFFENSE|10|1');a2.wait(lambda _:'E|OFFENSE_FINISHED' in a2.lines);assert [l for l in a2.lines if l.startswith('HIT|')]==['HIT|1|48'];print('PASS TCP charged impact and no charge on invalid target range',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/OffensiveSkillsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'OffensiveSkillsHarness',port):run(port)
