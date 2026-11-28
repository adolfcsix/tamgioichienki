"""Strict local workload acceptance; not production certification."""
import argparse, json, re
from pathlib import Path
from summarize_load import summarize, numeric_fields


def evaluate(server, client, players, seconds, workload):
    failures = []
    def check(ok, message):
        if not ok: failures.append(message)
    try:
        r = summarize(server, client)
        lines = server.splitlines()
        windows = [(i, numeric_fields(line)) for i,line in enumerate(lines) if line.startswith('LOOP_METRICS ')]
        check([row.get('seq') for _,row in windows] == list(range(1,len(windows)+1)), 'missing, duplicated or out-of-order timing windows')
        marker = [i for i,line in enumerate(lines) if line=='LOOP_METRICS_COMPLETE']
        shutdown = [i for i,line in enumerate(lines) if line=='SHUTDOWN_COMPLETE checkpoint=OK']
        check(len(marker)==len(shutdown)==1 and windows[-1][0]<marker[0]<shutdown[0], 'invalid completion marker order')
        for _,row in windows:
            check(row['elapsed_ms']>0, 'nonpositive timing window')
            for loop in ('tick','broadcast'):
                count, over = row[loop+'_count'], row[loop+'_over']
                check(count.is_integer() and over.is_integer() and over<=count, 'invalid timing counts')
                check(row[loop+'_avg_ms']<=row[loop+'_max_ms'], 'invalid timing range')
        m, lat = r.get('metrics', {}), r.get('latency', {})
        final = re.findall(r'^PASS PONG=(\d+)/(\d+) (.*)$', client, re.M)
        check(len(final)==1, 'missing or ambiguous final PONG evidence')
        a,b,detail = final[0] if len(final)==1 else ('0','0','')
        a,b = int(a),int(b)
        check(a==b and b>=players and b%players==0, 'PONG mismatch')
        check(m.get('clients')==players and m.get('seconds',0)>=seconds, 'wrong client count or insufficient duration')
        check(r['observed_window_seconds']>=seconds, 'insufficient timing coverage')
        check(server.splitlines().count('LOOP_METRICS_COMPLETE')==1 and 'LOOP_METRICS_INCOMPLETE' not in server, 'final timing flush not confirmed')
        check(all(sum(line.startswith(prefix) for line in client.splitlines())==1 for prefix in ('METRICS ', 'LATENCY ')), 'missing or duplicate client metric record')
        check(lat.get('samples')==a and lat.get('min_snapshots',0)>0 and m.get('snapshots',0)>=players*lat.get('min_snapshots',0), 'incomplete latency/snapshot evidence')
        check(all(k in lat for k in ('p50_ms','p95_ms','p99_ms','max_ms','max_snapshot_gap_ms')) and lat['p50_ms']<=lat['p95_ms']<=lat['p99_ms']<=lat['max_ms'], 'invalid latency distribution')
        check(r['functional_pass_recorded'] and not r['server_exception_detected'], 'missing functional evidence or server exception')
        check(server.count('SHUTDOWN_COMPLETE checkpoint=OK')==1 and 'checkpoint=FAILED' not in server, 'clean shutdown not confirmed')
        if workload=='sustained_combat':
            hits=re.search(r'combat_hits=(\d+) kills=(\d+) fighters_with_hits=(\d+) exact reward ledger',detail)
            check(bool(hits and int(hits[1])>=int(hits[2])>0 and 0<int(hits[3])<=min(players,int(hits[1]))), 'combat ledger missing or inconsistent')
        else:
            trades=re.search(r'buy=(\d+) sell=(\d+) exact balances; combat_hits=(\d+)',detail)
            check(bool(trades and int(trades[1])==int(trades[2])>0 and int(trades[3])>0), 'trade ledger missing')
        functional=not failures
        check(lat.get('p99_ms',float('inf'))<=100,'P99 PING exceeds 100 ms')
        check(lat.get('max_snapshot_gap_ms',float('inf'))<=1000,'snapshot gap exceeds 1000 ms')
        for loop,budget in [('tick',50),('broadcast',100)]:
            check(r[loop]['count']>0 and r[loop]['over_budget']==0 and r[loop]['max_ms']<=budget,f'{loop} exceeds {budget} ms or missing')
        return {'functional_pass':functional,'strict_gate_pass':not failures,'failures':failures,'summary':r}
    except (ValueError,KeyError,TypeError,OverflowError) as exc:
        return {'functional_pass':False,'strict_gate_pass':False,'failures':[f'invalid evidence: {exc}']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('server',type=Path);p.add_argument('client',type=Path)
    p.add_argument('--players',type=int,choices=(64,128),required=True);p.add_argument('--seconds',type=int,required=True)
    p.add_argument('--workload',choices=('mixed_load','sustained_combat'),required=True);a=p.parse_args()
    if not 15<=a.seconds<=1800:p.error('seconds must be 15..1800')
    try:r=evaluate(a.server.read_text(),a.client.read_text(),a.players,a.seconds,a.workload)
    except OSError as exc:r={'functional_pass':False,'strict_gate_pass':False,'failures':[str(exc)]}
    print(json.dumps(r,indent=2));raise SystemExit(0 if r['strict_gate_pass'] else 1)
