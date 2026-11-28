import java.net.Socket;
public class ServerAdmissionTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        var gate=new BroadcastGate();check(gate.allow(0));check(!gate.allow(1));check(!gate.allow(74_999_999));check(gate.allow(75_000_000));check(gate.allow(300_000_000));check(!gate.allow(300_000_001));
        check(Main.playerLimit("64")==64&&Main.playerLimit("128")==128);
        for(String value:new String[]{"0","129","x"}){try{Main.playerLimit(value);throw new AssertionError();}catch(IllegalArgumentException expected){}}
        var peer=new Main.Peer(new Socket());check(!Main.loginExpired(peer,peer.acceptedNanos));check(Main.loginExpired(peer,peer.acceptedNanos+Main.LOGIN_TIMEOUT_NANOS));
        peer.player=new Main.Player(1,"Test",0,peer);check(!Main.loginExpired(peer,peer.acceptedNanos+Main.LOGIN_TIMEOUT_NANOS));
        for(int i=0;i<Main.MAX_PENDING;i++)Main.peers.add(new Main.Peer(new Socket()));check(!Main.canAccept());Main.peers.clear();check(Main.canAccept());
        check(Shop.prices(true).equals(Shop.buildPrices(true))&&Shop.prices(false).equals(Shop.buildPrices(false))&&Items.salePricesJson().equals(Items.buildSalePricesJson()));
        System.out.println("PASS admission bounds, login deadline, broadcast catch-up suppression and immutable catalogue parity");
    }
}
