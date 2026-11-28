"""Real TCP advanced fusion, damage, resource debit, cancellation and resume."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    for race,(ki,petki,attack,guard) in enumerate([(50,20,24,3),(45,18,19,8),(55,22,27,3)]):
        clients=[]
        def join(msg):
            c=SessionClient(port,msg);clients.append(c);c.wait(lambda s:s.get('petMode')==1);return c
        def event(c,cmd,name):
            msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
        try:
            a=join(f'HELLO2|Merge{race}|{race}');a.wait(lambda s:s.get('fusionForms',{}).get('advancedUnlocked',False));aid=a.state['id'];before=a.state['signatureDamage'];base=a.state['defense']
            event(a,'FUSION|3','FUSION_INVALID');event(a,'FUSION|2','FUSION_ADVANCED_OK');a.wait(lambda s:s['fusionForms']['tier']==2 and s['ki']==100-ki)
            assert a.state['petStats']['ki']==60-petki and a.state['fusionBonus']==attack and a.state['defense']==base+guard and a.state['signatureDamage']==before+attack
            event(a,'FUSION|2','FORM_ACTIVE');event(a,'TRANSFORM|2','FORM_ACTIVE');event(a,'PET|REST','PET_FUSED')
            a.send('ATTACK|1|0');a.wait(lambda _:any(x.startswith(f'FX|{aid}|1|0|{12+attack}|') for x in a.lines))
            a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['fusionForms']['tier']==0);assert a.state['defense']==base
            token=a.token();a.close();time.sleep(.3);b=join('RESUME|'+token);b.wait(lambda s:s['transformReadyMs']>0 and s['fusionForms']['tier']==0);assert b.state['ki']==100-ki and b.state['petStats']['ki']==60-petki
            event(b,'FUSION|2','FUSION_COOLDOWN');event(b,'TRANSFORM','TRANSFORM_COOLDOWN')
            print(f'PASS TCP race {race}: advanced fusion, attack {attack}, guard {guard}, damage, resources, shared cooldown and resume',flush=True)
        finally:
            for c in clients:
                try:c.close()
                except OSError:pass
    a=SessionClient(port,'HELLO2|MergeGuard|1')
    try:
        a.wait(lambda s:s.get('fusionForms',{}).get('advancedUnlocked',False));a.send('FUSION|2');a.wait(lambda s:s['fusionForms']['tier']==2)
        a.wait(lambda s:s['hp']<100,timeout=5);assert a.state['hp']==99,a.state['hp']
        print('PASS TCP actual Lục fusion mitigation: 7 to 1',flush=True)
    finally:a.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/AdvancedFusionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'AdvancedFusionHarness',port):run(port)
