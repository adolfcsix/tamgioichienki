"""Real PostgreSQL integration. Requires an isolated test DB and JDBC jar; no substitute.
Set MMORPG_DB_URL/USER/PASSWORD and MMORPG_JDBC_JAR. Creates a unique account and leaves it
in the test database. Never point at a production DB. No reset/drop commands are used.
"""
from session_combat import SessionClient
from integration import ROOT, wait_for_listening
import os, socket, subprocess, tempfile, secrets, time


def run(build,jar):
    with tempfile.TemporaryDirectory(prefix="pg-integration-") as logs:
        run_with_logs(build,jar,logs)

def run_with_logs(build,jar,logs):
    env=os.environ.copy();name='Test'+secrets.token_hex(5);password=secrets.token_urlsafe(20)
    clients=[]
    def start():
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        from pathlib import Path
        log=Path(logs)/f"server-{port}.log"
        with log.open('w',encoding='utf-8') as out:
            proc=subprocess.Popen(['java','-cp',os.pathsep.join([build,jar]),'Main',str(port)],cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT)
        try:wait_for_listening(proc,log,port,timeout=30)
        except BaseException:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            raise
        return proc,port
    def connect(port,line):
        c=SessionClient(port,line);clients.append(c);return c
    def stop(proc):
        proc.terminate();proc.wait(timeout=10)
    p,port=start()
    try:
        guest=connect(port,'HELLO|Guest01|0');guest.wait(lambda _: 'E|AUTH_REQUIRED' in guest.lines)
        a=connect(port,f'REGISTER|{name}|{password}|1');a.wait(bool,10)
        assert a.state['map']==2 and a.state['signatureRank']==0
        duplicate=connect(port,f'REGISTER|{name.lower()}|{password}|0');duplicate.wait(lambda _: 'E|NAME_TAKEN' in duplicate.lines,10)
        wrong=connect(port,f'LOGIN|{name}|{password}x');wrong.wait(lambda _: 'E|AUTH_FAILED' in wrong.lines,10)
        simultaneous=connect(port,f'LOGIN|{name}|{password}');simultaneous.wait(lambda _: 'E|ALREADY_LOGGED_IN' in simultaneous.lines,10)
        print('PASS real PostgreSQL registration, normalized uniqueness, password and concurrent session guards',flush=True)
        a.move(210);a.send('QUEST');a.wait(lambda s:s.get('quest')==1)
        day=a.state['extraQuests']['day'];a.send('SIDE_QUEST|ACCEPT');a.wait(lambda s:s['extraQuests']['sideStage']==1)
        a.send(f'DAILY_QUEST|ACCEPT|{day}');a.wait(lambda s:s['extraQuests']['dailyStage']==1)
        a.move(120);a.send('TREE_HARVEST');a.wait(lambda s:s['beans']==6 and s['tree']['stock']==0 and s['extraQuests']['harvested']==3)
        a.move(210);a.send('SIDE_QUEST|CLAIM');a.wait(lambda s:s['extraQuests']['sideStage']==2 and s['gold']==8 and s['potential']==4)
        a.send('TRAIN_SKILL');a.wait(lambda s:s.get('signatureRank')==1)
        a.send('INPUT|0|-1');time.sleep(.55);a.send('INPUT|0|0');a.wait(lambda s:s.get('ki',100)<100)
        a.send('BEAN');a.wait(lambda s:s.get('beans')==5 and s.get('ki')==100)
        a.send('ZONE|2');a.wait(lambda s:s.get('zone')==2)
        # Consequential writes acknowledged prior to forced process stop (no graceful logout).
        print('PASS quest, item consumption and zone change acknowledged by persistent server',flush=True)
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name.lower()}|{password}');a.wait(bool,10)
        assert a.state['quest']==1 and a.state['beans']==5 and a.state['tree']['level']==1 and a.state['zone']==2 and a.state['map']==2 and a.state['signatureRank']==1,a.state
        assert a.state['tree']['stock']<3 and a.state['tree']['nextMs']>0
        assert a.state['extraQuests']['sideStage']==2 and a.state['gold']==8 and a.state['potential']==4
        # This test expects no Vietnam midnight boundary between accept and restart.
        assert a.state['extraQuests']['day']==day and a.state['extraQuests']['dailyStage']==1
        a.send('SIDE_QUEST|CLAIM');a.wait(lambda _: 'E|EXTRA_DONE' in a.lines);assert a.state['gold']==8
        print('PASS character, tree and optional quest state survived process restart; reward replay rejected',flush=True)
        # Obtain and equip a real drop, then force a second process restart.
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==3)
        a.move(340);a.send('ATTACK|1|1');a.wait(lambda s:s['mobs'][0][2]==25)
        for hp in (13,1,0):
            time.sleep(.68);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==hp)
        a.wait(lambda s:len(s['drops'])==1);d=a.state['drops'][0]
        a.move(d[3]);a.send(f'PICKUP|{d[0]}');a.wait(lambda s:s['inventory'][1][1]==1)
        glove_id=a.state['gloveItems'][0][0];a.send('WEAR|'+glove_id);a.wait(lambda s:s['gloveItems']==[[glove_id,2,True]])
    finally:
        stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['extraQuests']['day']==day and a.state['extraQuests']['kills']==1 and a.state['extraQuests']['dailyStage']==1
        assert a.state['gloveEquipped'] and a.state['equipmentBonus']==4 and a.state['inventory'][1][1]==0 and a.state['gloveItems']==[[glove_id,2,True]]
        a.send('REMOVE_GEAR|'+glove_id);a.wait(lambda s:s['gloveItems']==[[glove_id,2,False]])
        print('PASS equipped item survived restart, unequip persisted before acknowledgement',flush=True)
        # New per-instance gear: region 1 mob 3 drops trousers; use the existing glove-free stats.
        a.send('BEAN');a.move(820);a.send('ATTACK|3|1');a.wait(lambda s:s['mobs'][2][2]==25)
        for hp in (13,1,0):
            time.sleep(.70);a.send('ATTACK|3|0');a.wait(lambda s:s['mobs'][2][2]==hp)
        a.wait(lambda s:any(d[1]==4 for d in s['drops']));d=next(d for d in a.state['drops'] if d[1]==4)
        a.move(d[3]);a.send('PICKUP|'+str(d[0]));a.wait(lambda s:len(s['gear'])==1)
        gear_id=a.state['gear'][0][0];a.send('WEAR|'+gear_id);a.wait(lambda s:s['defense']==1)
    finally:
        stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['gear']==[[gear_id,4,True]] and a.state['defense']==1
        a.send('REMOVE_GEAR|'+gear_id);a.wait(lambda s:s['defense']==0 and not s['gear'][0][2])
        print('PASS new gear UUID and equipped state survived PostgreSQL process restart',flush=True)
        # Sell one UUID and verify that the gold and item removal survive a real restart.
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==2)
        a.move(120);a.send('HOME');a.wait(lambda s:s['warehouseNear'])
        a.send('STORE|'+glove_id);a.wait(lambda s:s['warehouse']['gloveItems']==[[glove_id,2,False]])
        a.send('STORE|'+gear_id);a.wait(lambda s:not s['gear'] and s['warehouse']['gear']==[[gear_id,4,False]])
        beans=a.state['beans'];assert beans>=1
        a.send('STORE|1|1');a.wait(lambda s:s['beans']==beans-1 and s['warehouse']['beans']==1)
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert not a.state['gear'] and a.state['warehouse']['gear']==[[gear_id,4,False]] and a.state['warehouse']['gloveItems']==[[glove_id,2,False]]
        assert a.state['beans']==beans-1 and a.state['warehouse']['beans']==1
        a.move(120);a.send('HOME');a.wait(lambda s:s['warehouseNear'])
        a.send('WITHDRAW|'+glove_id);a.wait(lambda s:s['gloveItems']==[[glove_id,2,False]])
        a.send('WITHDRAW|'+gear_id);a.wait(lambda s:s['gear']==[[gear_id,4,False]] and not s['warehouse']['gear'])
        a.send('WITHDRAW|1|1');a.wait(lambda s:s['beans']==beans and s['warehouse']['beans']==0)
        a.send('HOME');a.wait(lambda s:not s['privateHome'])
        print('PASS PostgreSQL warehouse stack and UUID survive restart and withdraw',flush=True)
        a.move(210);gold=a.state['gold'];a.send('SELL_GEAR|'+gear_id)
        a.wait(lambda s:not s['gear'] and s['gold']==gold+4)
        a.send('LOGOUT')
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert not a.state['gear'] and a.state['gold']==gold+4
        a.send('SELL_GEAR|'+gear_id);a.wait(lambda _: 'E|GEAR_DISPOSE_UNAVAILABLE' in a.lines)
        assert a.state['gold']==gold+4
        print('PASS real PostgreSQL sale removal and gold survived restart; replay rejected',flush=True)
        a.move(120);a.send('HOME');a.wait(lambda s:s['privateHome'] and s['map']==7)
        # Save public return point while inside; force stop without logout.
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['map']==2 and a.state['zone']==2 and not a.state['privateHome']
        assert abs(a.x()-120)<=30 and a.state['gold']==gold+4 and not a.state['gear']
        print('PASS PostgreSQL public return checkpoint after restart inside private home',flush=True)
        a.move(440);a.wait(lambda s:s['shopNear']);before_gold=a.state['gold'];before_beans=a.state['beans']
        assert before_beans>=3 and before_gold>=10
        a.send('SELL_STACK|1|3');a.wait(lambda s:s['gold']==before_gold+3 and s['beans']==before_beans-3)
        a.send('BUY|1|1');a.wait(lambda s:s['gold']==before_gold and s['beans']==before_beans-2)
        a.send('BUY|4|1');a.wait(lambda s:len(s['gear'])==1 and s['gold']==before_gold-10)
        bought_id=a.state['gear'][0][0]
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['beans']==before_beans-2 and a.state['gold']==before_gold-10
        assert a.state['gear']==[[bought_id,4,False]]
        print('PASS PostgreSQL shop stack and purchased gear survive restart',flush=True)
        # Finish the remaining tutorial kill via actual combat; no injected state.
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==3)
        a.move(340);a.send('BEAN');time.sleep(.3);a.wait(lambda s:s['skillReadyMs']==0,5)
        a.send('ATTACK|1|2');a.wait(lambda s:s['mobs'][0][2]==23)
        for hp in (11,0):
            time.sleep(.74);a.send('ATTACK|1|0');a.wait(lambda s:s['mobs'][0][2]==hp)
        a.wait(lambda s:s['quest']==2);a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==2)
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==3)
        a.move(120);a.send('TREE_UPGRADE');a.wait(lambda s:s['tree']['level']==2)
        a.move(210);a.send('QUEST');a.wait(lambda s:s['quest']==4)
        a.send('WEAR|'+bought_id);a.wait(lambda s:s['questGearReady'])
        a.send('QUEST');a.wait(lambda s:s['quest']==5)
        a.send('REGIONAL_QUEST|ACCEPT');a.wait(lambda s:s['regionalQuest']['stage']==1)
        a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==3);a.move(1380);a.send('PORTAL');a.wait(lambda s:s['map']==10)
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['map']==10 and a.state['zone']==2 and a.state['quest']==5 and len(a.state['mobs'])==5 and all(m[6]==75 for m in a.state['mobs'][:4]) and a.state['mobs'][4][6:]==[120,True] and a.state['regionalQuest']=={'stage':1,'normal':0,'elite':0}
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==3)
        print('PASS PostgreSQL advanced region checkpoint and return after restart',flush=True)
        a.move(65);a.send('PORTAL');a.wait(lambda s:s['map']==2)
        a.move(850);a.wait(lambda s:s['forgeNear']);forge_gold=a.state['gold'];assert forge_gold>=5
        a.send(f'FORGE|{bought_id}|0');a.wait(lambda s:s['refinements'].get(bought_id)==1 and s['gold']==forge_gold-5 and s['defense']==2)
    finally:stop(p)
    p,port=start()
    try:
        a=connect(port,f'LOGIN|{name}|{password}');a.wait(bool,10)
        assert a.state['refinements']=={bought_id:1} and a.state['gold']==forge_gold-5 and a.state['defense']==2 and a.state['stones']==0
        a.send(f'FORGE|{bought_id}|0');a.wait(lambda _: 'E|FORGE_STALE' in a.lines);assert a.state['gold']==forge_gold-5
        print('PASS PostgreSQL refinement and gold persisted atomically across restart; stale upgrade rejected',flush=True)
        a.send('LOGOUT')
    finally:
        stop(p)
        for c in clients:
            try:c.close()
            except OSError:pass

if __name__=='__main__':
    required=['MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR']
    if not all(os.getenv(k) for k in required):raise SystemExit('NOT RUN: set isolated PostgreSQL connection and JDBC jar environment variables')
    jar=os.path.abspath(os.environ['MMORPG_JDBC_JAR'])
    if not os.path.isfile(jar):raise SystemExit('NOT RUN: JDBC jar missing')
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        run(tmp,jar)
