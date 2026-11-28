import java.net.Socket;
import java.util.List;
public class SnapshotScratchTest {
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] args){
        Main.initializeRooms();long now=System.currentTimeMillis();var scratch=new StringBuilder(16);
        for(int r=0;r<3;r++){
            var a=new Main.Player(1,"Alpha",r,new Main.Peer(new Socket()));a.peer.player=a;
            var b=new Main.Player(2,"Bravo",r,new Main.Peer(new Socket()));b.peer.player=b;
            a.gold=21;b.gold=93;a.map=b.map=DeepRegions.map(r);a.zone=b.zone=2;
            var room=Main.roomView(List.of(a,b),now);
            String expectedA="S|"+Main.snapshot(a,now,room),expectedB="S|"+Main.snapshot(b,now,room);
            String first=Main.appendSnapshot(a,now,room,scratch.append("S|"));scratch.setLength(0);
            String second=Main.appendSnapshot(b,now,room,scratch.append("S|"));scratch.setLength(0);
            check(first.equals(expectedA)&&second.equals(expectedB),"wire equality");
            check(first.contains("\"gold\":21")&&!first.contains("\"gold\":93")&&second.contains("\"gold\":93"),"private data isolation");
            a.peer.send(first);b.peer.send(second);scratch.append("garbage");scratch.setLength(0);
            check(a.peer.out.poll().equals(expectedA)&&b.peer.out.poll().equals(expectedB),"queued immutable snapshots");
        }
        System.out.println("PASS snapshot scratch reuse preserves protocol and private state across all races and queued messages");
    }
}
