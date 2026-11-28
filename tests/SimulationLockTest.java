import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Model a parked lock owner (e.g. slow persistence); unrelated virtual work must still run. */
public class SimulationLockTest {
    public static void main(String[] args) throws Exception {
        var held=new CountDownLatch(1); var release=new CountDownLatch(1);
        var ready=new CountDownLatch(64); var complete=new CountDownLatch(64);
        var independent=new CountDownLatch(1); var inside=new AtomicInteger();
        Thread owner=Thread.startVirtualThread(()->{
            Main.LOCK.lock();
            try {held.countDown();release.await();}
            catch(InterruptedException e){Thread.currentThread().interrupt();}
            finally{Main.LOCK.unlock();}
        });
        try {
            if(!held.await(5,TimeUnit.SECONDS))throw new AssertionError("owner did not enter");
            for(int i=0;i<64;i++)Thread.startVirtualThread(()->{
                ready.countDown(); Main.LOCK.lock();
                try{inside.incrementAndGet();}finally{Main.LOCK.unlock();complete.countDown();}
            });
            if(!ready.await(5,TimeUnit.SECONDS))throw new AssertionError("contenders starved carriers");
            Thread.startVirtualThread(independent::countDown);
            if(!independent.await(5,TimeUnit.SECONDS))throw new AssertionError("unrelated work starved");
            if(inside.get()!=0)throw new AssertionError("mutual exclusion violated");
        } finally {release.countDown();owner.join(5000);}
        if(!complete.await(5,TimeUnit.SECONDS)||inside.get()!=64)throw new AssertionError("lock did not drain");
        Main.LOCK.lock();try{Main.LOCK.lock();try{if(Main.LOCK.getHoldCount()!=2)throw new AssertionError("reentry");}finally{Main.LOCK.unlock();}}finally{Main.LOCK.unlock();}
        System.out.println("PASS 64 simulation contenders park without starving independent virtual work; lock drains and supports reentry");
    }
}
