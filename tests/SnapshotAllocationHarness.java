import java.net.Socket;
import java.lang.management.ManagementFactory;
/** Isolated broadcast allocation benchmark: no TCP, DB or simulation tick. */
public class SnapshotAllocationHarness {
    public static void main(String[] args){
        Main.initializeRooms();for(int i=0;i<128;i++){
            var peer=new Main.Peer(new Socket());var p=new Main.Player(i+1,"Bench"+i,0,peer);peer.player=p;Main.players.put(p.id,p);
        }
        var bean=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();bean.setThreadAllocatedMemoryEnabled(true);
        long id=Thread.currentThread().threadId();
        for(int i=0;i<160;i++)Main.broadcast();
        long bytes=bean.getThreadAllocatedBytes(id),start=System.nanoTime();
        for(int i=0;i<200;i++)Main.broadcast();
        System.out.printf(java.util.Locale.ROOT,"METRICS broadcasts=200 players=128 allocated_bytes=%d elapsed_ms=%.3f%n",bean.getThreadAllocatedBytes(id)-bytes,(System.nanoTime()-start)/1e6);
    }
}
