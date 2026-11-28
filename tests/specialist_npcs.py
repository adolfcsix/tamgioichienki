"""Real TCP, no fixture: NPC gates, actual quest-funded equipment and peer appearance."""
from session_combat import SessionClient,ROOT
import subprocess,tempfile,socket,time

def run(port):
    a=SessionClient(port,'HELLO2|SpecialistHero|0');b=SessionClient(port,'HELLO|SpecialistPeer|0')
    def event(c,cmd,name):
        e='E|'+name;n=c.lines.count(e);c.send(cmd);c.wait(lambda _:c.lines.count(e)>n)
    try:
        a.wait(bool);b.wait(bool);a.move(650);a.wait(lambda s:s['trainerNear'] and s['skillNpcNear'] and not s['mentorNear'])
        event(a,'TRAIN_SKILL','SKILL_QUEST_REQUIRED');event(a,'QUEST','NEAR_NPC')
        a.move(210);event(a,'QUEST','QUEST_ACCEPTED');event(a,'SIDE_QUEST|ACCEPT','EXTRA_ACCEPTED')
        a.move(650);event(a,'TRAIN_SKILL','SKILL_LEARNED');a.wait(lambda s:s['signatureRank']==1)
        print('PASS TCP dedicated trainer skill gate, quest stays at elder',flush=True)
        a.move(120);event(a,'TREE_HARVEST','TREE_HARVESTED');a.move(210);event(a,'SIDE_QUEST|CLAIM','EXTRA_REWARDED')
        a.move(440);event(a,'SELL_STACK|1|2','SHOP_SOLD');a.wait(lambda s:s['gold']==10)
        event(a,'BUY|4|1','SHOP_BOUGHT');a.wait(lambda s:len(s['gear'])==1);gid=a.state['gear'][0][0];aid=a.state['id']
        def observed(mask):return lambda s:any(p[0]==aid and p[7]==mask for p in s.get('players',[]))
        b.send('PING');b.wait(observed(0));event(a,'WEAR|'+gid,'EQUIP_OK');b.wait(observed(4));event(a,'REMOVE_GEAR|'+gid,'UNEQUIP_OK');b.wait(observed(0))
        event(a,'WEAR|'+gid,'EQUIP_OK');b.wait(observed(4));print('PASS TCP actual bought gear appearance observed by another client; wear/remove',flush=True)
        a.move(120);event(a,'HOME','HOME_ENTERED');a.move(250);a.wait(lambda s:s['keeperNear'] and s['warehouseNear'] and not s['homeDoorNear'])
        event(a,'STORE|1|1','WAREHOUSE_STORED');a.wait(lambda s:s['warehouse']['beans']==1)
        event(a,'STORE|'+gid,'WAREHOUSE_UNAVAILABLE');event(a,'REMOVE_GEAR|'+gid,'UNEQUIP_OK');event(a,'STORE|'+gid,'WAREHOUSE_STORED');a.wait(lambda s:len(s['warehouse']['gear'])==1)
        b.send('PING');b.wait(lambda s:all(p[0]!=aid for p in s['players']))
        event(a,'WITHDRAW|'+gid,'WAREHOUSE_WITHDRAWN');event(a,'WEAR|'+gid,'EQUIP_OK');a.move(310);event(a,'WITHDRAW|1|1','WAREHOUSE_FAR')
        a.move(120);event(a,'HOME','HOME_EXITED');b.wait(observed(4));print('PASS TCP keeper storage, private isolation, worn rejection, return appearance',flush=True)
    finally:
        for c in (a,b):
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
