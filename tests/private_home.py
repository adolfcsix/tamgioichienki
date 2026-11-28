"""Actual TCP: owner-only instances, shared tree, blocked public commands, resume and return."""
from integration import ROOT
from session_combat import SessionClient
import socket, subprocess, tempfile, time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(bool);return c
    try:
        a=join('HELLO2|HomeA|0');b=join('HELLO|HomeB|0');c=join('HELLO|HomeC|1')
        a.wait(lambda s:len(s['players'])==2)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2);b.send('ZONE|2');b.wait(lambda s:len(s['players'])==2)
        a.send('HOME');a.wait(lambda s:s['privateHome'] and s['map']==6 and len(s['players'])==1)
        b.wait(lambda s:len(s['players'])==1)
        b.send('HOME');b.wait(lambda s:s['privateHome'] and len(s['players'])==1)
        c.send('HOME');c.wait(lambda s:s['privateHome'] and s['map']==7)
        assert a.state['players'][0][0]==a.state['id'] and b.state['players'][0][0]==b.state['id']
        assert not a.state['mobs'] and not a.state['drops'] and not a.state['platforms']
        a.send('ZONE|1');a.wait(lambda _: 'E|HOME_PRIVATE' in a.lines)
        a.send('PORTAL');a.wait(lambda _: 'E|HOME_USE_DOOR' in a.lines)
        a.send('QUEST');a.wait(lambda _: 'E|NEAR_NPC' in a.lines)
        a.send('PICKUP|1');a.wait(lambda _: 'E|DROP_MISSING' in a.lines)
        assert a.state['zone']==2 and a.state['quest']==0
        print('PASS TCP isolated same-race homes, regional map, blocked zone/portal/quest/pickup',flush=True)
        a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6 and s['tree']['stock']==0)
        assert b.state['tree']['stock']==3 and b.state['beans']==3
        a.move(310);a.send('HOME');a.wait(lambda _: 'E|HOME_FAR' in a.lines)
        token=a.token();a.close();time.sleep(.4);a=join('RESUME|'+token)
        assert a.state['privateHome'] and a.state['map']==6 and a.state['beans']==6 and a.state['tree']['stock']==0
        a.move(120);a.send('HOME');a.wait(lambda s:not s['privateHome'] and s['map']==0 and s['zone']==2)
        assert len(a.state['players'])==1
        a.send('TREE_HARVEST');a.wait(lambda _: 'E|TREE_EMPTY' in a.lines)
        b.send('HOME');b.wait(lambda s:not s['privateHome']);a.wait(lambda s:len(s['players'])==2)
        print('PASS TCP independent tree, proximity, resume inside home, same stock and original zone after exit',flush=True)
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
