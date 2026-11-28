"""Guest TCP verification of legacy milestone catch-up, reward replay and resume."""
from session_combat import SessionClient, ROOT
import socket, subprocess, tempfile, time

def run(port):
    for race in range(3):
        c=SessionClient(port,f'HELLO2|Story{race}|{race}')
        try:
            c.wait(lambda s:s.get('quest')==5 and s.get('story',{}).get('near'))
            def event(cmd, expected):
                msg='E|'+expected;n=c.lines.count(msg);c.send(cmd);c.wait(lambda _:c.lines.count(msg)>n)
            assert c.state['story']['chapter']==0 and c.state['story']['ready']
            gold=c.state['gold'];potential=c.state['potential']
            for chapter in range(5):
                event(f'STORY|CLAIM|{chapter}','STORY_REWARDED')
                c.wait(lambda s:s['story']['chapter']==chapter+1)
                event(f'STORY|CLAIM|{chapter}','STORY_STALE')
            assert c.state['gold']==gold+8 and c.state['potential']==potential+4
            event('STORY|CLAIM|5','STORY_INCOMPLETE')
            event('STORY|ACCEPT|5','BAD_COMMAND')
            old=c.token();c.close();time.sleep(.4)
            c=SessionClient(port,'RESUME|'+old)
            c.wait(lambda s:s.get('story',{}).get('chapter')==5)
            assert c.state['gold']==gold+8 and c.state['story']['guards']==0 and c.state['story']['elites']==0
            c.send('LOGOUT')
            print(f'PASS TCP race {race}: ordered claims, replay, hunt gate, resume',flush=True)
        finally:c.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoryCampaignHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(build,'StoryCampaignHarness',port):run(port)
