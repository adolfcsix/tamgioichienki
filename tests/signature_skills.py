"""Live TCP: distinct class skill, heal, per-skill cooldown, range, KI and room isolation."""
from session_combat import SessionClient
from integration import ROOT
import concurrent.futures, socket, subprocess, tempfile, time


def scenario(port, race):
    names=['Liên kích','Sinh lực','Tinh phá']; costs=[18,16,25]; damage=[34,22,40]
    a=SessionClient(port,f'HELLO2|Skill{race}|{race}'); a.wait(bool)
    spectator=SessionClient(port,f'HELLO|Watch{race}|{race}'); spectator.wait(bool)
    try:
        spectator.send('ZONE|2');spectator.wait(lambda s:s['zone']==2)
        a.move(210);a.send("QUEST");a.wait(lambda s:s["quest"]==1)
        a.send("TRAIN_SKILL");a.wait(lambda s:s["signatureRank"]==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==race*2+1)
        assert a.state['skillName']==names[race] and a.state['skillCost']==costs[race]
        a.send('ATTACK|1|999');a.wait(lambda _: 'E|BAD_SKILL' in a.lines)
        a.send('ATTACK|4|2');a.wait(lambda _: 'E|OUT_OF_RANGE' in a.lines)
        assert a.state['ki']==100 and a.state['mobs'][3][2]==45
        if race==1:
            a.move(340);a.wait(lambda s:s['hp']<100,timeout=3)
            a.move(270)
            hp=a.state['hp'];assert hp<100
        else:
            a.move(300 if race==0 else 200);hp=a.state['hp']
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==45-damage[race] and s['ki']==100-costs[race])
        if race==0:
            events=[x.split('|') for x in a.lines if x.startswith(f"FX|{a.state['id']}|1|2|")]
            assert [int(e[4]) for e in events]==[12,11,11] and [e[8:] for e in events]==[['0','0',str(i),'3'] for i in (1,2,3)]
        else:
            fx=f"FX|{a.state['id']}|1|2|{damage[race]}|"
            a.wait(lambda _:any(x.startswith(fx) for x in a.lines))
            event=next(x.split('|') for x in a.lines if x.startswith(fx))
            assert event[8:]==[str(race),str(min(100-hp,18) if race==1 else 0)]
        if race==1:assert a.state['hp']==min(100,hp+18)
        a.send('ATTACK|1|2');a.wait(lambda _: 'E|SKILL_COOLDOWN' in a.lines)
        time.sleep(.7);a.send('ATTACK|1|2');time.sleep(.2)
        assert a.state['ki']==100-costs[race] and a.state['mobs'][0][2]==45-damage[race]
        # resume must preserve the same cooldown and KI
        token=a.token();a.close();time.sleep(.2)
        a=SessionClient(port,'RESUME|'+token);a.wait(bool)
        assert a.state['skillReadyMs']>0 and a.state['ki']==100-costs[race]
        a.send('ATTACK|1|2');a.wait(lambda _: 'E|SKILL_COOLDOWN' in a.lines)
        a.wait(lambda s:s['skillReadyMs']==0,timeout=4)
        a.send('ATTACK|1|1');a.wait(lambda s:s['ki']==88-costs[race])
        time.sleep(.7);a.send('ATTACK|2|2') # out of range, must not consume KI
        time.sleep(.2);assert a.state['ki']==88-costs[race]
        # A different-zone observer enters the same combat map without inheriting events.
        spectator.move(1380);spectator.send('PORTAL');spectator.wait(lambda s:s['map']==race*2+1)
        assert spectator.state['mobs'][0][2]==45 and not any(x.startswith('FX|') for x in spectator.lines)
        print(f'PASS race {race}: signature damage/KI, heal, invalid skill/range, cooldown and resume, zone isolation',flush=True)
        if race==2:
            # Spend remaining KI on untouched targets, then reject a valid in-range cast.
            a.move(460);a.wait(lambda s:s['skillReadyMs']==0,timeout=4)
            a.send('ATTACK|2|2');a.wait(lambda s:s['ki']==38)
            a.move(720);a.wait(lambda s:s['skillReadyMs']==0,timeout=4)
            a.send('ATTACK|3|2');a.wait(lambda s:s['ki']==13)
            a.move(1000);a.wait(lambda s:s['skillReadyMs']==0,timeout=4)
            a.send('ATTACK|4|2');a.wait(lambda _: 'E|SKILL_LOW_KI' in a.lines)
            assert a.state['ki']==13 and a.state['mobs'][3][2]==45
            print('PASS low KI does not damage target or spend resources',flush=True)
    finally:
        for c in (a,spectator):
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'Main',port):
            with concurrent.futures.ThreadPoolExecutor(3) as pool:
                jobs=[pool.submit(scenario,port,race) for race in range(3)]
                for job in jobs:job.result()
