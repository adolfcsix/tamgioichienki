"""Safety and ledger policy tests; does not simulate PostgreSQL acceptance."""
import tempfile
from pathlib import Path
from account_load_postgres import isolated_config, verify_ledger

with tempfile.TemporaryDirectory() as tmp:
    jar=Path(tmp)/'test.jar';jar.touch()
    valid={'MMORPG_DB_URL':'jdbc:postgresql://127.0.0.1:5432/mmorpg_test','MMORPG_DB_USER':'mmorpg_test','MMORPG_DB_PASSWORD':'test-only','MMORPG_JDBC_JAR':str(jar)}
    assert isolated_config(valid)==jar.resolve()
    for patch in ({'MMORPG_DB_URL':'jdbc:postgresql://localhost:5432/mmorpg_test'}, {'MMORPG_DB_URL':'jdbc:postgresql://127.0.0.1:5432/mmorpg'}, {'MMORPG_DB_URL':'jdbc:postgresql://127.0.0.1:5432/mmorpg_test?ssl=true'}, {'MMORPG_DB_URL':'jdbc:postgresql://127.0.0.1:99999/mmorpg_test'}, {'MMORPG_DB_USER':'postgres'}, {'MMORPG_DB_PASSWORD':''}, {'MMORPG_JDBC_JAR':tmp}):
        try:isolated_config(valid|patch)
        except ValueError:pass
        else:raise AssertionError('unsafe config accepted')
print('PASS account load refuses non-disposable database configuration or missing driver')
s={'race':0,'map':0,'zone':2,'quest':1,'gold':6,'potential':4,'beans':6,'extraQuests':{'sideStage':2}}
expected=[(0,0,2,1,6,4,6,2)]
verify_ledger([s],expected)
for patch in ({'gold':8},{'zone':1},{'beans':7},{'extraQuests':{'sideStage':1}}):
    try:verify_ledger([s|patch],expected)
    except AssertionError:pass
    else:raise AssertionError('ledger mismatch accepted')
try:verify_ledger([],expected)
except AssertionError:pass
else:raise AssertionError('missing account accepted')
print('PASS account recovery ledger detects lost, duplicated or changed resources/progress')
