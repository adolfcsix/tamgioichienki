"""Real guest TCP, purchase and equip all five pieces then remove and resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        a=SessionClient(port,f'HELLO2|SetHero{race}|{race}');b=None
        try:
            a.wait(lambda s:s.get('shopNear') and s.get('gold')==1000)
            assert a.state['equipmentSet']['pieces']==0
            ids=[25+race]+list(range(12+race*4,16+race*4));owned=[]
            for i,item in enumerate(ids):
                a.send(f'BUY|{item}|1');a.wait(lambda s:len(s['gear'])==i+1)
                uid=a.state['gear'][-1][0];owned.append(uid)
                a.send('WEAR|'+uid);a.wait(lambda s:s['equipmentSet']['pieces']==i+1)
                bonus=a.state['equipmentSet'];assert bonus['attack']==([2,1,3][race] if i>=2 else 0);assert bonus['defense']==([1,2,1][race] if i>=1 else 0);assert bonus['critical']==([2,1,3][race] if i==4 else 0)
            assert a.state['statTraining']['criticalChance']==4+[2,1,3][race]
            assert a.state['equipmentBonus']==[18,17,21][race] and a.state['defense']==[17,21,17][race]
            a.send('REMOVE_GEAR|'+owned[0]);a.wait(lambda s:s['equipmentSet']['pieces']==4);assert a.state['statTraining']['criticalChance']==4
            a.send('WEAR|'+owned[0]);a.wait(lambda s:s['equipmentSet']['pieces']==5)
            token=a.token();a.close();time.sleep(.3);b=SessionClient(port,'RESUME|'+token);b.wait(lambda s:s.get('equipmentSet',{}).get('pieces')==5)
            assert b.state['statTraining']['criticalChance']==4+[2,1,3][race]
            print(f'PASS TCP race {race}: all thresholds, purchase, removal, re-equip and resume',flush=True)
        finally:
            for c in (a,b):
                if c:
                    try:c.close()
                    except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/EquipmentSetsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'EquipmentSetsHarness',port):run(port)
