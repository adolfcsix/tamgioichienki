"""Real TCP tests for mentor gates, skill economy, damage and resume."""
from session_combat import SessionClient
from integration import ROOT
import socket, subprocess, tempfile, time

def run(port):
    a=SessionClient(port,'HELLO2|Apprentice|0');a.wait(bool)
    try:
        assert a.state['signatureRank']==0
        a.send('ATTACK|1|2');a.wait(lambda _: 'E|SKILL_LOCKED' in a.lines)
        a.send('TRAIN_SKILL');a.wait(lambda _: 'E|NEAR_NPC' in a.lines)
        a.move(210);a.send('TRAIN_SKILL');a.wait(lambda _: 'E|SKILL_QUEST_REQUIRED' in a.lines)
        a.send('QUEST');a.wait(lambda s:s['quest']==1)
        a.send('TRAIN_SKILL');a.wait(lambda s:s['signatureRank']==1)
        a.send('TRAIN_SKILL');a.wait(lambda _: 'E|SKILL_POWER_LOW' in a.lines)
        assert a.state['potential']==0 and a.state['signatureDamage']==34
        print('PASS locked skill, mentor distance, quest gate, free learning and power requirement',flush=True)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        for ident,x in [(1,340),(2,560),(3,820)]:
            a.move(x);a.wait(lambda s:s['skillReadyMs']==0,timeout=5)
            a.send(f'ATTACK|{ident}|2');a.wait(lambda s:s['mobs'][ident-1][2]==11)
            time.sleep(.68);a.send(f'ATTACK|{ident}|0');a.wait(lambda s:s['mobs'][ident-1][2]==0)
        a.wait(lambda s:s['potential']==15 and s['power']==30 and s['quest']==2)
        # Cannot train in combat map, even with resources.
        a.send('TRAIN_SKILL');time.sleep(.2);assert a.state['signatureRank']==1 and a.state['potential']==15
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==0)
        a.move(210);a.send('TRAIN_SKILL');a.wait(lambda s:s['signatureRank']==2 and s['potential']==0)
        assert a.state['skillCost']==20
        assert a.state['signatureDamage']==39
        a.send('TRAIN_SKILL');time.sleep(.2);assert a.state['signatureRank']==2 and a.state['potential']==0
        print('PASS kill rewards fund upgrade, rejects field training and repeated upgrade; rank-2 stats',flush=True)
        a.send('QUEST');a.wait(lambda s:s['quest']==3)
        a.send('BEAN');a.wait(lambda s:s['ki']>=90)
        token=a.token();a.close();time.sleep(.3)
        a=SessionClient(port,'RESUME|'+token);a.wait(bool)
        assert a.state['signatureRank']==2 and a.state['potential']==20
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==1)
        a.move(340);ki=a.state['ki'];a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==6 and s['ki']==ki-20)
        print('PASS rank and resources survive resume; live rank-2 damage and KI',flush=True)
    finally:a.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
