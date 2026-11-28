"""TCP exchange, authorization and resume; fixture preloads seals and daily claims."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile

def run(port):
    clients=[]
    def join(name):
        c=SessionClient(port,f'HELLO2|{name}|0');clients.append(c);c.wait(lambda s:s.get('dungeon',{}).get('rewards',{}).get('seals')==6);return c
    def cmd(c,line,event):
        start=len(c.lines);c.send(line);c.wait(lambda _: 'E|'+event in c.lines[start:])
    def rewards(c):return c.state['dungeon']['rewards']
    try:
        a=join('SealAlpha');b=join('FullBeta');ticket=rewards(a)['ticket'];bt=rewards(b)['ticket']
        assert rewards(a)['remaining']==0 and rewards(a)['canExchange'] and not rewards(b)['canExchange']
        cmd(b,'DUNGEON|EXCHANGE|'+ticket,'DUNGEON_EXCHANGE_STALE');cmd(b,'DUNGEON|EXCHANGE|'+bt,'BAG_FULL');assert rewards(b)['seals']==6 and b.state['stones']==98
        a.move(500);cmd(a,'DUNGEON|EXCHANGE|'+ticket,'DUNGEON_EXCHANGE_FAR');a.move(720)
        cmd(a,'DUNGEON|EXCHANGE|'+ticket,'DUNGEON_EXCHANGED');a.wait(lambda s:s['stones']==3 and s['dungeon']['rewards']['seals']==3);cmd(a,'DUNGEON|EXCHANGE|'+ticket,'DUNGEON_EXCHANGE_STALE');assert a.state['stones']==3
        print('PASS TCP bound exchange, location, cross-player token, full bag and replay',flush=True)
        token=a.token();a.close();r=SessionClient(port,'RESUME|'+token);clients.append(r);r.wait(lambda s:s.get('dungeon',{}).get('rewards',{}).get('seals')==3);assert r.state['stones']==3 and rewards(r)['remaining']==0
        cmd(r,'DUNGEON|EXCHANGE|'+rewards(r)['ticket'],'DUNGEON_EXCHANGED');r.wait(lambda s:s['stones']==6 and s['dungeon']['rewards']['seals']==0)
        print('PASS TCP guest resume retains quota and seals, new exchange consumes remaining seals',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DungeonRewardsHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'DungeonRewardsHarness',port):run(port)
