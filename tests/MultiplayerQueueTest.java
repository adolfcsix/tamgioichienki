import java.net.Socket;
import java.util.concurrent.TimeUnit;

public final class MultiplayerQueueTest {
    static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
    static Main.Player add(int id,String name,int map,int zone){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,name,0,peer);p.map=map;p.zone=zone;peer.player=p;Main.players.put(id,p);return p;}
    static String state(Main.Player p){return p.peer.out.poll();}
    public static void main(String[] args)throws Exception{
        var q=new OutboundQueue(4);
        for(int i=0;i<10000;i++)check(q.offer("S|"+i),"snapshot burst");
        check(q.size()==1&&"S|9999".equals(q.poll()),"latest only");
        System.out.println("PASS 10000 queued snapshots collapse to latest frame");
        q.offer("WELCOME|1");q.offer("S|old");q.offer("S|new");q.offer("FX|hit");q.offer("S|after");
        check(q.size()==4&&"WELCOME|1".equals(q.poll())&&"S|new".equals(q.poll())&&"FX|hit".equals(q.poll())&&"S|after".equals(q.poll()),"event barriers");
        q.offer("S|old");q.offer("E|1");q.offer("E|2");q.offer("E|3");check(q.offer("E|4"),"evict snapshot");check(q.offer("S|dropped")&&q.size()==4&&!q.offer("E|overflow"),"bounded reliable overflow");
        for(int i=1;i<=4;i++)check(("E|"+i).equals(q.poll()),"reliable FIFO");
        System.out.println("PASS event order, reliable priority and bounded overflow");
        var ready=new java.util.concurrent.CountDownLatch(1);var received=new java.util.concurrent.atomic.AtomicReference<String>();
        var reader=Thread.startVirtualThread(()->{try{ready.countDown();received.set(q.poll(2,TimeUnit.SECONDS));}catch(InterruptedException e){Thread.currentThread().interrupt();}});
        ready.await();q.offer("PONG");reader.join(3000);check(!reader.isAlive()&&"PONG".equals(received.get()),"writer wakeup");check(q.poll(5,TimeUnit.MILLISECONDS)==null,"timeout");
        System.out.println("PASS concurrent writer wakeup and timeout");
        var a=add(1,"Alpha",0,1);var b=add(2,"Bravo",0,1);var c=add(3,"Charlie",0,2);var d=add(4,"Delta",6,1);var e=add(5,"Echo",6,1);
        a.gold=31337;b.gold=41;a.petMode=Companion.FOLLOW;d.petMode=Companion.REST;e.petMode=Companion.REST;
        Main.broadcast();String sa=state(a),sb=state(b),sc=state(c),sd=state(d),se=state(e);
        check(sa.contains("\"Bravo\"")&&sb.contains("\"Alpha\"")&&!sc.contains("\"Alpha\""),"zones");
        check(sa.contains("\"gold\":31337")&&sb.contains("\"gold\":41")&&!sb.contains("31337"),"private currency");
        check(sd.contains("\"Delta\"")&&!sd.contains("\"Echo\"")&&se.contains("\"Echo\"")&&!se.contains("\"Delta\""),"private homes");
        check(sd.contains("\"companions\":[[4,")&&se.contains("\"companions\":[[5,")&&!sc.contains("\"companions\":[[1,"),"companion isolation");
        b.zone=2;Main.broadcast();check(!state(a).contains("\"Bravo\"")&&state(b).contains("\"Charlie\""),"fresh scope");
        Main.players.clear();System.out.println("PASS shared room snapshot, isolated personal fields, zones, homes and fresh transitions");
    }
}
