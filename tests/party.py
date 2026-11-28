"""Real TCP party lifecycle using the production server, no fixtures."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(name,race=0,hello=None):
        c=SessionClient(port,hello or f'HELLO2|{name}|{race}');clients.append(c);c.wait(lambda s:'party' in s);return c
    def cmd(c,msg,event):
        start=len(c.lines);c.send('PARTY|'+msg);c.wait(lambda _: 'E|'+event in c.lines[start:])
    def state(c,n):return c.wait(lambda s:len(s['party']['members'])==n)['party']
    def invite(a,b):
        cmd(a,'INVITE|'+str(b.state['id']),'PARTY_INVITED');return b.wait(lambda s:s['party']['invite'] is not None)['party']['invite']['ticket']
    try:
        a,b,c,d,e=[join('Team'+str(i)) for i in range(5)];f=join('OtherRace',1)
        cmd(a,'CREATE','PARTY_CREATED');state(a,1)
        cmd(a,'INVITE|'+str(f.state['id']),'PARTY_TARGET_UNAVAILABLE')
        t=invite(a,b);cmd(c,'ACCEPT|'+t,'PARTY_INVITE_INVALID');cmd(b,'ACCEPT|'+t,'PARTY_JOINED');state(a,2)
        cmd(b,'ACCEPT|'+t,'PARTY_INVITE_INVALID')
        for q in [c,d]:cmd(q,'ACCEPT|'+invite(a,q),'PARTY_JOINED')
        state(a,4);cmd(a,'INVITE|'+str(e.state['id']),'PARTY_FULL');cmd(b,'KICK|'+str(c.state['id']),'PARTY_NOT_LEADER')
        assert e.state['party']['id']==0 and e.state['party']['members']==[]
        print('PASS TCP party creation, scoped invitation, stolen/replayed ticket, four-member cap, leader authorization',flush=True)
        cmd(a,'TRANSFER|'+str(b.state['id']),'PARTY_TRANSFERRED');b.wait(lambda s:s['party']['leader']==b.state['id'])
        cmd(b,'KICK|'+str(c.state['id']),'PARTY_KICKED');state(c,0);state(b,3)
        t=invite(b,e);cmd(e,'DECLINE|'+t,'PARTY_DECLINED');e.wait(lambda s:s['party']['invite'] is None)
        b.send('ZONE|2');b.wait(lambda s:s['zone']==2);a.wait(lambda s:any(m['id']==b.state['id'] and m['zone']==2 for m in s['party']['members']))
        token=b.token();b.close();a.wait(lambda s:s['party']['leader']==a.state['id'] and len(s['party']['members'])==2)
        br=join('',hello='RESUME|'+token);state(br,0);assert br.state['zone']==2
        cmd(a,'LEAVE','PARTY_LEFT');d.wait(lambda s:s['party']['leader']==d.state['id']);cmd(d,'LEAVE','PARTY_LEFT');state(d,0)
        print('PASS TCP transfer, kick, decline, cross-zone roster, disconnect succession, resume without stale membership, disband',flush=True)
    finally:
        for q in clients:
            try:q.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):run(port)
