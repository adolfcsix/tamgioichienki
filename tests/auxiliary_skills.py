from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def connect(line):
        c=SessionClient(port,line);clients.append(c);return c
    def aux(s):return s.get('auxiliarySkills',{})
    def skill(s):return aux(s).get('skills',[{}])[0]
    try:
        a=connect('HELLO2|AuxBurst|0');a.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'))
        a.send('LEARN_AUX|13');a.wait(lambda _:'E|AUX_INVALID' in a.lines)
        a.send('LEARN_AUX|12');a.wait(lambda s:s.get('map')==1 and skill(s).get('learned'));assert a.state['potential']==50
        a.send('AUX|12|0');a.wait(lambda s:aux(s).get('burstBonus')==8);assert a.state['hp']==80 and a.state['ki']==85
        time.sleep(.7);a.send('ATTACK|1|1');a.wait(lambda _:any(l=='HIT|1|31' for l in a.lines));token=a.token();a.close();time.sleep(.25)
        b=connect('RESUME|'+token);b.wait(lambda s:skill(s).get('readyMs',0)>0);assert aux(b.state)['burstBonus']==0
        print('PASS TCP burst HP/KI cost, real damage bonus, race guard and resume',flush=True)
        v=connect('HELLO2|AuxSeed|1');v.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'));v.send('LEARN_AUX|13');v.wait(lambda s:s.get('map')==3 and skill(s).get('learned'))
        v.send('AUX|13|1');v.wait(lambda s:aux(s).get('seedRemaining')==4);assert v.state['ki']==75
        v.wait(lambda _:any(l=='HIT|1|9' for l in v.lines));v.send('ZONE|2');v.wait(lambda s:s.get('zone')==2 and aux(s).get('seedRemaining')==0);n=len([l for l in v.lines if l.startswith('HIT|')]);time.sleep(1.8);assert len([l for l in v.lines if l.startswith('HIT|')])==n
        token=v.token();v.close();time.sleep(.25);r=connect('RESUME|'+token);r.wait(lambda s:skill(s).get('readyMs',0)>0);assert aux(r.state)['seedRemaining']==0
        print('PASS TCP summon hit, zone cancellation and durable cooldown across resume',flush=True)
        w=connect('HELLO|AuxFullSeed|1');w.wait(lambda s:s.get('potential')==100 and s.get('skillNpcNear'));w.send('LEARN_AUX|13');w.wait(lambda s:s.get('map')==3 and skill(s).get('learned'));w.send('ZONE|2');w.wait(lambda s:s.get('zone')==2);w.send('AUX|13|1');w.wait(lambda s:aux(s).get('seedRemaining')==4)
        deadline=time.monotonic()+8
        while time.monotonic()<deadline and len([l for l in w.lines if l=='HIT|1|9'])<4:time.sleep(.05)
        hits=[l for l in w.lines if l.startswith('HIT|')];assert hits==['HIT|1|9']*4,hits
        w.wait(lambda s:aux(s).get('seedRemaining')==0);print('PASS TCP full four-pulse summon budget',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/AuxiliarySkillsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'AuxiliarySkillsHarness',port):run(port)
