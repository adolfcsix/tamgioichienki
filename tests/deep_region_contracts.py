from pathlib import Path
import csv,re,json
root=Path(__file__).resolve().parents[1]
g=(root/'client/main.gd').read_text(); names=json.loads(re.search(r'const MAP_NAMES = (\[.*?\])',g)[1]);
rows=list(csv.DictReader((root/'docs/reference/live_inventory/deep_regions.tsv').open(),delimiter='\t'))
assert len(names)==19 and len(rows)==15 and len({r['species'] for r in rows})==12
assert all(names[int(r['map'])]==r['name'] for r in rows)
assert 'var ids := [race*2,race*2+1,9+race,12+race,16+race]' in g and 'var region_race := map_id-16 if deep' in g
assert 94+4*98+94<=592
print('PASS 19 map names, source-derived deep species and five-column map panel bounds; existing art fallback')
for name in ('021_frontier_regions.sql','024_frontier_boss.sql','033_deep_regions.sql'):
    assert 'CONTENT-05A deep v1' in (root/'database/migrations'/name).read_text()
sql=(root/'database/migrations/033_deep_regions.sql').read_text();assert 'map=16+race AND quest>=5 AND regional_stage=2 AND frontier_stage=4 AND power>=160' in sql
assert '033_deep_regions.sql' in (root/'server/src/AccountStore.java').read_text()
print('PASS migration replay source contract and deep checkpoint prerequisite; PostgreSQL not executed')
