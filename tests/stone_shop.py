"""Focused real TCP gate; only the starting gold/position are fixture-seeded."""
from session_combat import SessionClient, ROOT
import socket,subprocess,tempfile,time

def run(port):
    a=SessionClient(port,'HELLO2|StoneShopHero|0');b=None
    try:
        a.wait(lambda s:s.get('shopNear') and s.get('gold')==32)
        assert a.state['shopBuyPrices'][7]==8
        a.send('BUY|7|3');a.wait(lambda s:s['stones']==3 and s['gold']==8)
        a.send('SELL_STACK|7|1');a.wait(lambda _: 'E|SHOP_INVALID' in a.lines)
        a.send('BUY|7|2');a.wait(lambda _: 'E|SHOP_GOLD_LOW' in a.lines)
        assert a.state['gold']==8 and a.state['stones']==3
        token=a.token();a.close();time.sleep(.5)
        b=SessionClient(port,'RESUME|'+token);b.wait(bool)
        assert b.state['stones']==3 and b.state['gold']==8
        print('PASS real TCP stone purchase, rejection and resume',flush=True)
    finally:
        for c in (a,b):
            if c:
                try:c.close()
                except OSError:pass
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['javac','-encoding','UTF-8','-d',tmp,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/StoneShopHarness.java')],check=True)
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        from integration import guest_server
        with guest_server(tmp,'StoneShopHarness',port):run(port)
