import java.net.Socket;
import java.util.concurrent.*;
public final class ConnectionLifecycleTest {
    static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
    public static void main(String[] args)throws Exception{
        var q=new OutboundQueue(32);q.offer("S|old");q.shutdown();check(q.size()==0&&!q.offer("PONG")&&q.poll()==null,"discard closed queue");
        var empty=new OutboundQueue(32);var started=new CountDownLatch(1);var result=new java.util.concurrent.atomic.AtomicBoolean();
        var waiting=Thread.startVirtualThread(()->{try{started.countDown();result.set(empty.poll(30,TimeUnit.SECONDS)==null);}catch(InterruptedException e){throw new AssertionError(e);}});
        started.await();empty.shutdown();waiting.join(1000);check(!waiting.isAlive()&&result.get(),"writer awakened");
        System.out.println("PASS closed queue rejects new frames, releases pending frames and wakes writer");
        var peer=new Main.Peer(new Socket());var p=new Main.Player(1,"Slow",0,peer);peer.player=p;p.resumeToken="token";Main.players.put(p.id,p);Main.peers.add(peer);peer.out.offer("S|old");
        long now=System.nanoTime();peer.writeStartedNanos=now-TimeUnit.SECONDS.toNanos(5)+1;check(!peer.writeExpired(now),"before deadline");peer.writeStartedNanos--;check(peer.writeExpired(now),"at deadline");peer.writeStartedNanos=0;check(!peer.writeExpired(now),"idle");
        peer.writeStartedNanos=System.nanoTime()-TimeUnit.SECONDS.toNanos(6);Main.tick(System.currentTimeMillis());
        check(peer.closed&&peer.socket.isClosed()&&peer.out.size()==0&&!Main.peers.contains(peer)&&!Main.players.containsKey(1)&&Main.suspended.get("token")==p,"watchdog cleanup");
        peer.close();check(Main.suspended.size()==1,"idempotent close");Main.tick(p.expires);check(Main.suspended.isEmpty(),"expiry cleanup");
        System.out.println("PASS write deadline, disconnect cleanup, idempotent close and suspended expiry");
        var d=new LoopMetrics.Deadline();d.arm(100);d.sample(100,50);d.sample(170,50);d.sample(251,50);check(d.next==250&&d.max==51&&d.missed==1,"scheduler deadline");d.clear();check(d.next==250&&d.max==0&&d.missed==0,"preserve cadence across windows");
        System.out.println("PASS fixed-rate lateness independent of execution duration");
    }
}
