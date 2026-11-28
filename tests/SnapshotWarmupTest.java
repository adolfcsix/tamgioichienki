import java.util.*;
public final class SnapshotWarmupTest {
    public static void main(String[] args){
        Main.initializeRooms();
        var rooms=new HashMap<>(Main.rooms); int nextId=Main.nextId;long nextDropId=Main.nextDropId;
        var drops=new HashMap<>(Main.drops);
        if(SnapshotWarmup.run(24,3)!=72)throw new AssertionError("wrong sample count");
        if(!Main.players.isEmpty()||!Main.peers.isEmpty()||!Main.suspended.isEmpty()||!Main.rooms.equals(rooms)||!Main.drops.equals(drops)||Main.nextId!=nextId||Main.nextDropId!=nextDropId)throw new AssertionError("warmup mutated live state");
        var p=new Main.Player(1,"Live",0,null);Main.players.put(1,p);
        try{SnapshotWarmup.run(1,1);throw new AssertionError("warmup admitted live state");}catch(IllegalStateException expected){}
        try{SnapshotWarmup.run(129,1);throw new AssertionError("warmup bounds");}catch(IllegalArgumentException expected){}
        System.out.println("PASS detached bounded warmup preserves player registry, room/drop state and IDs");
    }
}
