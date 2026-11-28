from summarize_load import summarize
from mixed_load import percentile

window = ('LOOP_METRICS elapsed_ms=5000 tick_count=100 tick_avg_ms=2.000 tick_max_ms=40.000 tick_over=0 '
          'broadcast_count=50 broadcast_avg_ms=6.000 broadcast_max_ms=101.000 broadcast_over=1 '
          'tick_late_max_ms=3.000 tick_late_period=0 broadcast_late_max_ms=105.000 broadcast_late_period=1 '
          'broadcast_skipped=2 heap_used_bytes=10000000')
server = '\n'.join([window, window.replace('tick_avg_ms=2.000', 'tick_avg_ms=4.000'),
                    '[1.0s][info][gc] GC(0) Pause Young (Normal) 50M->9M(80M) 2.0ms'])
client = 'PASS PONG=128/128\nMETRICS seconds=10.01 snapshots=128 clients=128\nLATENCY samples=128 p50_ms=1 p95_ms=2 p99_ms=3 max_ms=4 max_snapshot_gap_ms=100 min_snapshots=1'
r = summarize(server, client)
assert r['tick']['count'] == 200 and r['tick']['weighted_avg_ms'] == 3
assert r['broadcast']['over_budget'] == 2 and r['broadcast_skipped'] == 4
assert r['gc_pause_count'] == 1 and r['post_gc_heap_mib_last'] == 9
assert r['functional_pass_recorded'] and not r['server_exception_detected']
assert summarize(server + '\nException in thread "main"', '')['server_exception_detected']
assert not summarize(server, 'PASS PONG=128/128')['functional_pass_recorded']
assert percentile([5, 1, 2, 4, 3], .50) == 3 and percentile([5, 1, 2, 4, 3], .99) == 5
print('PASS load summary aggregation, incomplete evidence, exception detection and percentile')

phase = (' broadcast_lock_wait_count=48 broadcast_lock_wait_avg_ms=0.5 broadcast_lock_wait_max_ms=1 broadcast_lock_wait_over=0'
         ' broadcast_locked_count=48 broadcast_locked_avg_ms=6 broadcast_locked_max_ms=90 broadcast_locked_over=0')
assert 'broadcast_lock_wait' not in r
with_phases = summarize(window + phase, client)
assert with_phases['broadcast_lock_wait']['count'] == 48 and with_phases['broadcast_locked']['max_ms'] == 90
assert 'broadcast_locked' not in summarize(window + phase + '\n' + window, client)
print('PASS optional phase telemetry preserves compatibility with older and partial logs')
