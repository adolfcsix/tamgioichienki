"""Real TCP: separate fused skill, server-authoritative costs, one use and transition."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile

def run(port):
    for race,(activation,petki,cost,damage) in enumerate([(50,20,16,72),(45,18,14,55),(55,22,22,81)]):
        a=SessionClient(port,f'HELLO2|MergeTech{race}|{race}')
        def event(cmd,name):
            msg='E|'+name;n=a.lines.count(msg);a.send(cmd);a.wait(lambda _:a.lines.count(msg)>n)
        try:
            a.wait(lambda s:s.get('fusionForms',{}).get('advancedUnlocked',False));aid=a.state['id']
            event('ATTACK|1|30','FUSION_SKILL_LOCKED')
            event('FUSION|2','FUSION_ADVANCED_OK')
            a.wait(lambda s:s.get('fusionForms',{}).get('skill',{}).get('ready',False))
            event('ATTACK|99999|30','FUSION_SKILL_TARGET')
            event('ATTACK|1|30','FUSION_SKILL_OK')
            a.wait(lambda s:s.get('fusionForms',{}).get('skill',{}).get('used',False))
            assert a.state['ki']==100-activation-cost and a.state['petStats']['ki']==60-petki
            assert any(x.startswith(f'FX|{aid}|1|30|{damage}|') for x in a.lines),a.lines[-20:]
            event('ATTACK|1|30','FUSION_SKILL_USED')
            assert a.state['ki']==100-activation-cost
            a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['fusionForms']['tier']==0)
            event('ATTACK|1|30','FUSION_SKILL_LOCKED')
            event('FUSION|2','FUSION_COOLDOWN')
            print(f'PASS TCP race {race}: technique damage {damage}, KI debit, repeat blocked, zone cancel, cooldown',flush=True)
        finally:a.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/AdvancedFusionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'AdvancedFusionHarness',port):run(port)
