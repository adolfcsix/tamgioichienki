from operation_gate import evaluate
from summarize_load_test import window
client=('PASS PONG=128/128 combat_hits=20 kills=5 fighters_with_hits=8 exact reward ledger\n'
        'METRICS seconds=15.01 snapshots=128 clients=128\n'
        'LATENCY samples=128 p50_ms=1 p95_ms=2 p99_ms=3 max_ms=4 max_snapshot_gap_ms=100 min_snapshots=1')
server='\n'.join([window.replace('LOOP_METRICS ',f'LOOP_METRICS seq={i} ').replace('broadcast_max_ms=101.000 broadcast_over=1','broadcast_max_ms=90.000 broadcast_over=0') for i in range(1,4)]+['LOOP_METRICS_COMPLETE','SHUTDOWN_COMPLETE checkpoint=OK'])
def gate(s=server,c=client,seconds=15):return evaluate(s,c,128,seconds,'sustained_combat')
assert gate()['strict_gate_pass']
assert not gate(seconds=1800)['functional_pass']
for old,new in [('128/128','127/128'),('samples=128','samples=127'),('clients=128','clients=64'),('kills=5','kills=0')]:assert not gate(c=client.replace(old,new))['functional_pass']
assert not gate(s=server.replace('checkpoint=OK','checkpoint=FAILED'))['functional_pass']
assert not gate(s='')['strict_gate_pass']
assert not gate(s=server+'\nException in thread "main"')['functional_pass']
r=gate(s=server.replace('broadcast_max_ms=90.000 broadcast_over=0','broadcast_max_ms=101.000 broadcast_over=1'));assert r['functional_pass'] and not r['strict_gate_pass']
assert not gate(c=client.replace('p99_ms=3 max_ms=4','p99_ms=101 max_ms=102'))['strict_gate_pass']
assert not gate(c=client.replace('max_snapshot_gap_ms=100','max_snapshot_gap_ms=1001'))['strict_gate_pass']
assert not gate(s=server.replace('tick_max_ms=40.000 tick_over=0','tick_max_ms=60.000 tick_over=1'))['strict_gate_pass']
mixed=client.replace('combat_hits=20 kills=5 fighters_with_hits=8 exact reward ledger','buy=4 sell=4 exact balances; combat_hits=1')
assert evaluate(server,mixed,128,15,'mixed_load')['strict_gate_pass']
assert not evaluate(server,mixed.replace('sell=4','sell=3'),128,15,'mixed_load')['functional_pass']
print('PASS strict operational gate: duration, ledger, shutdown, exceptions and latency budgets')

assert not gate(s=server.replace("LOOP_METRICS_COMPLETE", "LOOP_METRICS_INCOMPLETE"))["functional_pass"]
assert not gate(s=server.replace("elapsed_ms=5000", "elapsed_ms=4999"))["functional_pass"]
assert not gate(c=client+"\n"+client.splitlines()[1])["functional_pass"]
print("PASS complete timing coverage and unique final evidence")

for bad in (server.replace('seq=2','seq=1'),server.replace('seq=2','seq=4'),server.replace('seq=2','seq=2 seq=2'),server.replace('elapsed_ms=5000','elapsed_ms=-5000'),server.replace('tick_count=100','tick_count=100.5'),server.replace('tick_avg_ms=2.000','tick_avg_ms=41'),server.replace('LOOP_METRICS_COMPLETE\nSHUTDOWN_COMPLETE checkpoint=OK','SHUTDOWN_COMPLETE checkpoint=OK\nLOOP_METRICS_COMPLETE')):
    assert not gate(s=bad)['functional_pass'],bad
for bad in (client.replace('p99_ms=3','p99_ms=NaN'),client.replace('p99_ms=3','p99_ms=3 p99_ms=3'),client.replace('p99_ms=3','p99_ms=0'),client.replace('min_snapshots=1','min_snapshots=2'),client.replace('fighters_with_hits=8','fighters_with_hits=129')):
    assert not gate(c=bad)['functional_pass'],bad
print('PASS malformed, duplicated, missing, reordered and inconsistent evidence rejected')
