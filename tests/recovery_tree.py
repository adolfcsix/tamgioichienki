"""Actual TCP: personal tree state, harvest idempotence, range and resume."""
from integration import ROOT
from session_combat import SessionClient
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    try:
        a=join('HELLO2|GardenA|0');b=join('HELLO|GardenB|0')
        assert a.state['tree']['stock']==b.state['tree']['stock']==3
        a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6 and s['tree']['stock']==0)
        assert b.state['beans']==3 and b.state['tree']['stock']==3
        a.send('TREE_HARVEST');a.wait(lambda _:'E|TREE_EMPTY' in a.lines)
        a.send('TREE_UPGRADE');a.wait(lambda _:'E|TREE_GOLD_LOW' in a.lines)
        assert a.state['beans']==6 and a.state['tree']['level']==1
        print('PASS real TCP personal harvest, isolation, duplicate harvest and insufficient gold',flush=True)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['tree']['stock']==0)
        a.move(310);a.send('TREE_HARVEST');a.wait(lambda _:'E|TREE_FAR' in a.lines)
        before=a.state['tree']['nextMs'];token=a.token();a.close();time.sleep(.35);a=join('RESUME|'+token)
        assert a.state['tree']['stock']==0 and 0<a.state['tree']['nextMs']<=before and a.state['beans']==6
        assert a.state['zone']==2
        print('PASS real TCP same tree across zone change, proximity rejection, resume timer and inventory',flush=True)
    finally:
        for c in clients:
            try:c.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
