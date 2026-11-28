"""Disposable real PostgreSQL account-mode load; fresh accounts, real TCP writes and restart.
No seeded character data. Never run against a production database.
"""
import argparse
import asyncio
import json
import os
import re
import secrets
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from multiplayer_load import ROOT, Client, wait
from mixed_load import percentile
from summarize_load import summarize


def isolated_config(env):
    match = re.fullmatch(r'jdbc:postgresql://127\.0\.0\.1:(\d+)/mmorpg_test', env.get('MMORPG_DB_URL', ''))
    jar = Path(env.get('MMORPG_JDBC_JAR', ''))
    if (not match or not 1 <= int(match[1]) <= 65535 or env.get('MMORPG_DB_USER') != 'mmorpg_test'
            or not env.get('MMORPG_DB_PASSWORD') or not jar.is_file()):
        raise ValueError('requires disposable loopback mmorpg_test database/role and JDBC jar')
    return jar.resolve()


class AccountClient(Client):
    def __init__(self, r, w):
        self.events = []
        self.last_frame = 0.0
        self.max_gap = 0.0
        self.sent_ping = None
        self.rtt = []
        super().__init__(r, w)

    async def read(self):
        while line := await self.r.readline():
            if line.startswith(b'S|'):
                now = time.monotonic()
                if self.last_frame:
                    self.max_gap = max(self.max_gap, now-self.last_frame)
                self.last_frame = now
                self.state = json.loads(line[2:]); self.frames += 1
            elif line == b'PONG\n':
                if self.sent_ping is None:
                    raise AssertionError('unsolicited PONG')
                self.rtt.append((time.monotonic()-self.sent_ping)*1000)
                self.sent_ping = None; self.pongs += 1
            elif line.startswith(b'E|'):
                self.events.append(line[2:].decode().strip())

    def x(self):
        return next(p[3] for p in self.state['players'] if p[0] == self.state['id'])

    def ping(self):
        assert self.sent_ping is None
        self.sent_ping = time.monotonic(); self.send('PING')


async def connect_all(port, accounts, register, clients):
    # Server has two authentication slots. Keep authenticated sessions open;
    # pace only auth requests, not the subsequent concurrent writes.
    async def connect(account):
        name, password, race = account
        c = AccountClient(*(await asyncio.open_connection('127.0.0.1', port, limit=262144)))
        clients.append(c)
        c.send(f'REGISTER|{name}|{password}|{race}' if register else f'LOGIN|{name}|{password}')
        await wait(lambda: bool(c.state) or bool(c.events) or c.task.done(), 12)
        assert c.state and not c.task.done() and not c.events, 'authentication failed: '+','.join(c.events)
        assert c.state['race'] == race and c.state['map'] == race*2
        return c
    ordered = []
    for i in range(0,len(accounts),2):
        # Early authenticated clients must not hit the 30-second socket read timeout.
        for c in ordered: c.send('INPUT|0|0')
        assert all(not c.task.done() for c in ordered), 'session closed during authentication'
        ordered.extend(await asyncio.gather(*(connect(a) for a in accounts[i:i+2])))
    assert len({c.state['id'] for c in ordered}) == len(accounts)
    return ordered


async def move_all(clients, goal):
    end=time.monotonic()+15
    while True:
        assert all(not c.task.done() for c in clients), 'reader exited'
        done=True
        for c in clients:
            delta=goal-c.x()
            c.send(f'INPUT|{0 if abs(delta)<=20 else (1 if delta>0 else -1)}|0')
            done &= abs(delta)<=20
        if done: break
        if time.monotonic()>end: raise AssertionError('movement timed out')
        await asyncio.sleep(.05)
    await asyncio.sleep(.2)
    assert all(abs(c.x()-goal)<=35 for c in clients)


async def command_all(clients, command, predicate, event=None):
    before=[len(c.events) for c in clients]
    for c in clients: c.send(command)
    await wait(lambda: all(predicate(c.state) and (event is None or event in c.events[n:])
                           for c,n in zip(clients,before)), 20)
    assert all(not c.task.done() for c in clients), 'reader exited'


def ledger(s):
    return (s['race'],s['map'],s['zone'],s['quest'],s['gold'],s['potential'],s['beans'],s['extraQuests']['sideStage'])


def verify_ledger(states, expected):
    assert len(states)==len(expected) and [ledger(s) for s in states]==expected, 'persistent ledger mismatch'


async def workload(port, accounts, seconds, ready_to_stop):
    opened=[]
    try:
        cs=await connect_all(port,accounts,True,opened)
        await move_all(cs,210)
        await command_all(cs,'QUEST',lambda s:s.get('quest')==1,'QUEST_ACCEPTED')
        await command_all(cs,'SIDE_QUEST|ACCEPT',lambda s:s['extraQuests']['sideStage']==1,'EXTRA_ACCEPTED')
        await move_all(cs,120)
        await command_all(cs,'TREE_HARVEST',lambda s:s.get('beans')==6,'TREE_HARVESTED')
        await move_all(cs,210)
        await command_all(cs,'SIDE_QUEST|CLAIM',lambda s:s.get('gold')==8 and s['extraQuests']['sideStage']==2,'EXTRA_REWARDED')
        await move_all(cs,440)
        await command_all(cs,'BUY|1|1',lambda s:s.get('gold')==5 and s.get('beans')==7,'SHOP_BOUGHT')
        await command_all(cs,'SELL_STACK|1|1',lambda s:s.get('gold')==6 and s.get('beans')==6,'SHOP_SOLD')
        start=time.monotonic(); steps=0; zone=1; frames=[c.frames for c in cs]
        for c in cs: c.last_frame=start; c.max_gap=0
        while time.monotonic()-start<seconds:
            zone=3-zone
            for c in cs: c.send(f'ZONE|{zone}'); c.ping()
            steps+=1
            await wait(lambda:all(c.pongs==steps and c.state.get('zone')==zone for c in cs),20)
            await asyncio.sleep(1)
            now=time.monotonic()
            assert all(not c.task.done() and now-c.last_frame<5 and c.max_gap<5 for c in cs), 'stalled account session'
        expected=[(race,2*race,zone,1,6,4,6,2) for _,_,race in accounts]
        verify_ledger([c.state for c in cs],expected)
        elapsed=time.monotonic()-start; samples=[x for c in cs for x in c.rtt]
        assert len(samples)==len(cs)*steps
        max_gap=max(max(c.max_gap,time.monotonic()-c.last_frame) for c in cs)*1000
        assert max_gap<=1000 and percentile(samples,.99)<=100, 'account latency gate failed'
        print(f'PASS account workload: clients={len(cs)} seconds={elapsed:.2f} zone_writes={len(cs)*steps} buys={len(cs)} sells={len(cs)} PONG={len(samples)}/{len(cs)*steps} p99_ms={percentile(samples,.99):.3f} max_gap_ms={max_gap:.3f} min_snapshots={min(c.frames-f for c,f in zip(cs,frames))}',flush=True)
        # Stop while accounts are still online, exercising the shutdown checkpoint.
        ready_to_stop()
        return expected
    finally:
        await asyncio.gather(*(c.close() for c in opened),return_exceptions=True)


async def recover(port,accounts,expected):
    opened=[]
    try:
        cs=await connect_all(port,accounts,False,opened)
        verify_ledger([c.state for c in cs],expected)
        await move_all(cs,210)
        await command_all(cs,'SIDE_QUEST|CLAIM',lambda s:s.get('gold')==6,'EXTRA_DONE')
        verify_ledger([c.state for c in cs],expected)
        print(f'PASS {len(cs)} persisted account ledgers after restart; duplicate reward rejected',flush=True)
    finally:
        await asyncio.gather(*(c.close() for c in opened),return_exceptions=True)


def run(args,jar):
    args.logs.mkdir(parents=True,exist_ok=True)
    prefix='Load'+secrets.token_hex(3)
    accounts=[(f'{prefix}{i:03}',secrets.token_urlsafe(24),i%3) for i in range(args.players)]
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True,cwd=ROOT)
        with socket.socket() as s: s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        env={k:v for k,v in os.environ.items() if k!='MMORPG_HEALTH_FILE'}
        def launch(log):
            with log.open('w') as out:
                p=subprocess.Popen(['java','-Xmx512m','-Xlog:gc',f'-Dmmorpg.maxPlayers={args.players}','-Dmmorpg.loopMetrics=true','-cp',os.pathsep.join((build,str(jar))),'Main',str(port)],cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT)
            deadline=time.monotonic()+45
            try:
                while 'Game server listening' not in log.read_text():
                    if p.poll() is not None or time.monotonic()>deadline: raise RuntimeError('database server failed startup; inspect server log')
                    time.sleep(.1)
                return p
            except BaseException:
                p.kill();p.wait();raise
        def stop(p,log):
            if p.poll() is None: p.terminate()
            try: p.wait(timeout=90)
            except subprocess.TimeoutExpired: p.kill();p.wait();raise
            text=log.read_text()
            assert text.count('SHUTDOWN_COMPLETE checkpoint=OK')==1 and text.count('LOOP_METRICS_COMPLETE')==1, 'unclean shutdown'
            assert not any(x in text for x in ('Exception in thread','OutOfMemoryError','StackOverflowError','Database fenced','Character persistence failed','Account operation failed')), 'server failure'
            return text
        first=args.logs/'account-server.log'; p=launch(first)
        try: expected=asyncio.run(workload(port,accounts,args.seconds,lambda:stop(p,first)))
        finally:
            if p.poll() is None: p.kill();p.wait()
        second=args.logs/'account-restart.log'; p=launch(second)
        try:
            asyncio.run(recover(port,accounts,expected))
            stop(p,second)
        finally:
            if p.poll() is None: p.kill();p.wait()
        summary=summarize(first.read_text(),'')
        (args.logs/'account-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        print('ACCOUNT_LOOP_METRICS '+json.dumps(summary,sort_keys=True),flush=True)
        assert summary['observed_window_seconds']>=args.seconds, 'incomplete timing coverage'
        for loop,budget in (('tick',50),('broadcast',100)):
            assert summary[loop]['count']>0 and summary[loop]['over_budget']==0 and summary[loop]['max_ms']<=budget, f'{loop} exceeds {budget} ms'
        print('PASS account-mode tick/broadcast budgets',flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--isolated-db',action='store_true',required=True)
    ap.add_argument('--players',type=int,choices=(64,128),default=64)
    ap.add_argument('--seconds',type=int,default=60)
    ap.add_argument('--logs',type=Path,required=True)
    args=ap.parse_args()
    if not 15<=args.seconds<=1800: ap.error('seconds must be 15..1800')
    try: jar=isolated_config(os.environ)
    except ValueError as e: raise SystemExit('NOT RUN: '+str(e))
    run(args,jar)

if __name__=='__main__':main()
