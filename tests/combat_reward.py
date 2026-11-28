"""Actual TCP reward events and snapshots with test-only fixtures."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(name,race,zone):
        c=SessionClient(port,f'HELLO2|{name}|{race}');clients.append(c)
        c.wait(lambda s:s.get('map')==12+race and s.get('zone')==zone and s['mobs'][1][2]==1)
        return c
    try:
        for race in range(3):
            c=join(f'RewardRace{race}',race,1)
            c.send('ATTACK|2|0');c.wait(lambda s:s['mobs'][1][2]==0 and s['power']==19 and s['potential']==10 and s['gold']==6)
            c.wait(lambda _:'E|MOB_REWARD|19|10|6' in c.lines)
            c.send('ATTACK|2|0');time.sleep(.2)
            assert c.state['gold']==6 and c.lines.count('E|MOB_REWARD|19|10|6')==1
        print('PASS TCP same hunter rewards across three races, exact event and no repeat payout',flush=True)
        c=join('CapReward',0,2);c.send('ATTACK|2|0');c.wait(lambda s:s['mobs'][1][2]==0 and all(s[k]==2147483647 for k in ('power','potential','gold')))
        c.wait(lambda _:'E|MOB_REWARD|1|0|2' in c.lines)
        token=c.token();c.close();clients.remove(c);time.sleep(.35)
        c=SessionClient(port,'RESUME|'+token);clients.append(c);c.wait(lambda s:s.get('map')==12 and s.get('zone')==2 and all(s[k]==2147483647 for k in ('power','potential','gold')))
        print('PASS TCP capped reward event and resume without integer wrap',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/CombatRewardHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'CombatRewardHarness',port):run(port)
