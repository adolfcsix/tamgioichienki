import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/** Run also with -Djdk.virtualThreadScheduler.parallelism=2 -Djdk.virtualThreadScheduler.maxPoolSize=2. */
public class VirtualWriterQueueTest {
    public static void main(String[] args) throws Exception {
        int n=64;
        List<OutboundQueue> queues=new ArrayList<>();
        List<Thread> readers=new ArrayList<>();
        CountDownLatch entered=new CountDownLatch(n), received=new CountDownLatch(n);
        AtomicReference<Throwable> failure=new AtomicReference<>();
        try {
            for(int i=0;i<n;i++) {
                var q=new OutboundQueue(4); queues.add(q);
                readers.add(Thread.startVirtualThread(()->{
                    entered.countDown();
                    try {
                        if(!"PONG".equals(q.poll(20,TimeUnit.SECONDS))) throw new AssertionError("missing reliable message");
                        received.countDown();
                    } catch(Throwable e) {failure.compareAndSet(null,e);}
                }));
            }
            if(!entered.await(5,TimeUnit.SECONDS)) throw new AssertionError("idle writers exhausted carrier pool: entered="+(n-entered.getCount()));
            Thread producer=Thread.startVirtualThread(()->queues.forEach(q->q.offer("PONG")));
            producer.join(5000);
            if(producer.isAlive()||!received.await(5,TimeUnit.SECONDS)||failure.get()!=null) throw new AssertionError("writers did not drain",failure.get());
            System.out.println("PASS 64 idle virtual writers wake and drain reliable messages without exhausting scheduler");
        } finally {
            queues.forEach(OutboundQueue::shutdown);
            for(Thread t:readers)t.join(1000);
        }
        var q=new OutboundQueue(2);var waiting=new CountDownLatch(1);var interrupted=new CountDownLatch(1);
        Thread t=Thread.startVirtualThread(()->{waiting.countDown();try{q.poll(20,TimeUnit.SECONDS);}catch(InterruptedException e){interrupted.countDown();}});
        waiting.await();t.interrupt();if(!interrupted.await(5,TimeUnit.SECONDS))throw new AssertionError("interrupt not propagated");
        if(!q.offer("PONG")||!"PONG".equals(q.poll()))throw new AssertionError("lock not released after interruption");
        q.shutdown();if(q.offer("PONG")||q.poll(1,TimeUnit.SECONDS)!=null)throw new AssertionError("shutdown");
        System.out.println("PASS interrupt releases queue lock; shutdown rejects later messages");
    }
}
