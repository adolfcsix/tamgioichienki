"""TCP: fixture seeds unlock and companion level, all commands use production paths."""
from session_combat import SessionClient,ROOT
import socket,subprocess,tempfile,time

def run(port):
    clients=[]
    def join(msg):
        c=SessionClient(port,msg);clients.append(c);c.wait(lambda s:s.get('petMode')==1);return c
    def event(c,cmd,name):
        msg='E|'+name;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
    def seen(s,id):return any(p[0]==id and len(p)>9 and p[9] for p in s['players'])
    def pet(s,id):return any(p[0]==id for p in s['companions'])
    try:
        a=join('HELLO2|FuseOne|0');b=join('HELLO2|FuseTwo|0');c=join('HELLO2|FuseThree|0')
        c.send('ZONE|2');c.wait(lambda s:s['zone']==2)
        aid=a.state['id'];b.wait(lambda s:pet(s,aid));event(a,'FUSION','FUSION_OK')
        a.wait(lambda s:s['fusionBonus']==10 and s['ki']==70 and s['petStats']['ki']==28 and not pet(s,aid))
        b.wait(lambda s:seen(s,aid) and not pet(s,aid));assert not seen(c.state,aid)
        event(a,'FUSION','FORM_ACTIVE');event(a,'TRANSFORM','FORM_ACTIVE');event(a,'PET_ATTACK|1','PET_FUSED');event(a,'PET|REST','PET_FUSED');event(a,'PET_ASSIST|1','PET_FUSED');event(a,'PET_TRAIN|GUARD|0','PET_FUSED');event(a,'PET_REMOVE|00000000-0000-0000-0000-000000000000','PET_FUSED')
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==1 and s['comboRemaining']==0)
        a.wait(lambda _:sum(int(l.split('|')[4]) for l in a.lines if l.startswith(f'FX|{aid}|1|2|'))==44)
        print('PASS TCP fusion scope, companion suppression, shared cooldown and 44-damage combo',flush=True)
        a.send('ZONE|2');a.wait(lambda s:s['zone']==2 and s['fusionMs']==0 and pet(s,aid));event(a,'TRANSFORM','TRANSFORM_COOLDOWN');event(a,'FUSION','FUSION_COOLDOWN')
        print('PASS TCP zone cancellation, companion reappears, no refund',flush=True)
        event(b,'FUSION','FUSION_OK');b.wait(lambda s:s['fusionMs']>0);token=b.token();b.close();time.sleep(.3);r=join('RESUME|'+token);r.wait(lambda s:s['fusionMs']==0 and s['transformReadyMs']>0 and s['ki']==70 and s['petStats']['ki']==28);event(r,'FUSION','FUSION_COOLDOWN')
        print('PASS TCP resume retains both KI debits and cooldown',flush=True)
        event(c,'FUSION','FUSION_OK');c.wait(lambda s:s['fusionMs']>0)
        for _ in range(17):
            c.send('PING');time.sleep(1)
            if c.state.get('fusionMs')==0:break
        c.wait(lambda s:s['fusionMs']==0 and s['transformReadyMs']>0 and pet(s,s['id']));assert c.state['fusionBonus']==0 and c.state['ki']==70 and c.state['petStats']['ki']==28
        print('PASS TCP natural expiry and companion reappearance',flush=True)
    finally:
        for cl in clients:
            try:cl.close()
            except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/FusionHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'FusionHarness',port):run(port)
