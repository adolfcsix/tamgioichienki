"""Aggregate local load evidence without conflating a functional pass with a latency SLO."""
import argparse
import json
import math
import re
from pathlib import Path


def numeric_fields(line):
    result = {}
    for token in line.split()[1:]:
        match = re.fullmatch(r'(\w+)=([0-9]+(?:\.[0-9]+)?)', token)
        if not match or match[1] in result:
            raise ValueError(f'invalid or duplicate numeric field: {token}')
        value = float(match[2])
        if not math.isfinite(value):
            raise ValueError('non-finite metric')
        result[match[1]] = value
    return result


def summarize(server, client):
    rows = []
    for line in server.splitlines():
        if line.startswith('LOOP_METRICS '):
            rows.append(numeric_fields(line))
    if not rows:
        raise ValueError('no complete LOOP_METRICS windows')
    result = {'metric_windows': len(rows), 'observed_window_seconds': sum(r['elapsed_ms'] for r in rows) / 1000}
    for loop in ('tick', 'broadcast'):
        count = sum(r[loop + '_count'] for r in rows)
        result[loop] = {'count': int(count), 'weighted_avg_ms': round(sum(r[loop + '_avg_ms'] * r[loop + '_count'] for r in rows) / max(count, 1), 3),
                        'max_ms': max(r[loop + '_max_ms'] for r in rows), 'over_budget': int(sum(r[loop + '_over'] for r in rows)),
                        'late_max_ms': max(r[loop + '_late_max_ms'] for r in rows), 'late_period': int(sum(r[loop + '_late_period'] for r in rows))}
    # Older evidence lacks phase telemetry; do not invent zero measurements.
    for phase in ('broadcast_lock_wait', 'broadcast_locked', 'broadcast_views', 'broadcast_encode', 'broadcast_enqueue'):
        if all(all(phase + '_' + key in row for key in ('count', 'avg_ms', 'max_ms', 'over')) for row in rows):
            count = sum(row[phase + '_count'] for row in rows)
            result[phase] = {'count': int(count),
                             'weighted_avg_ms': round(sum(row[phase + '_avg_ms'] * row[phase + '_count'] for row in rows) / max(count, 1), 3),
                             'max_ms': max(row[phase + '_max_ms'] for row in rows),
                             'over_budget': int(sum(row[phase + '_over'] for row in rows))}
    result['broadcast_skipped'] = int(sum(r['broadcast_skipped'] for r in rows))
    result['sampled_heap_peak_bytes'] = int(max(r['heap_used_bytes'] for r in rows))
    gc = re.findall(r'Pause [^\n]*? ([0-9]+(?:\.[0-9]+)?)ms$', server, re.M)
    result['gc_pause_count'] = len(gc)
    result['gc_pause_max_ms'] = max(map(float, gc), default=0)
    result['gc_pause_total_ms'] = round(sum(map(float, gc)), 3)
    heap = re.findall(r'Pause [^\n]*? (\d+)M->(\d+)M\(', server)
    if heap:
        result['post_gc_heap_mib_first'] = int(heap[0][1]); result['post_gc_heap_mib_last'] = int(heap[-1][1])
        result['post_gc_heap_mib_max'] = max(int(after) for _, after in heap)
    for prefix in ('METRICS ', 'LATENCY '):
        line = next((line for line in client.splitlines() if line.startswith(prefix)), None)
        if line:
            result[prefix.strip().lower()] = numeric_fields(line)
    result['functional_pass_recorded'] = bool(re.search(r'^PASS PONG=', client, re.M)) and 'latency' in result
    result['server_exception_detected'] = any(x in server for x in ('Exception in thread', 'OutOfMemoryError', 'StackOverflowError', '\tat '))
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('server', type=Path); ap.add_argument('client', type=Path); args = ap.parse_args()
    print(json.dumps(summarize(args.server.read_text(), args.client.read_text()), indent=2))
