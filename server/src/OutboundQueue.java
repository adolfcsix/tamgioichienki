import java.util.ArrayDeque;
import java.util.Iterator;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.Condition;
import java.util.concurrent.locks.ReentrantLock;

/** Bounded FIFO for reliable messages; full state snapshots are replaceable.
 * Condition waits park Java 21 virtual writers without occupying a carrier.
 * Never call socket IO or simulation code while holding this lock.
 */
final class OutboundQueue {
    private final int capacity;
    private final ArrayDeque<String> pending = new ArrayDeque<>();
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition available = lock.newCondition();
    private boolean stopped;
    OutboundQueue(int capacity) {
        if (capacity < 1) throw new IllegalArgumentException("capacity");
        this.capacity = capacity;
    }
    private static boolean snapshot(String msg) { return msg != null && msg.startsWith("S|"); }
    boolean offer(String msg) {
        lock.lock();
        try {
            if (stopped) return false;
            if (snapshot(msg)) {
                if (snapshot(pending.peekLast())) pending.removeLast();
                else if (pending.size() == capacity) return true;
            } else if (pending.size() == capacity) {
                Iterator<String> it = pending.iterator();
                boolean removed = false;
                while (it.hasNext()) {
                    if (snapshot(it.next())) { it.remove(); removed = true; break; }
                }
                if (!removed) return false;
            }
            pending.addLast(msg);
            available.signal();
            return true;
        } finally { lock.unlock(); }
    }
    String poll() { lock.lock(); try { return pending.pollFirst(); } finally { lock.unlock(); } }
    String poll(long timeout, TimeUnit unit) throws InterruptedException {
        long remaining = unit.toNanos(timeout);
        lock.lockInterruptibly();
        try {
            while (!stopped && pending.isEmpty() && remaining > 0) remaining = available.awaitNanos(remaining);
            return pending.pollFirst();
        } finally { lock.unlock(); }
    }
    void shutdown() { lock.lock(); try { stopped = true; pending.clear(); available.signalAll(); } finally { lock.unlock(); } }
    void clear() { lock.lock(); try { pending.clear(); } finally { lock.unlock(); } }
    int size() { lock.lock(); try { return pending.size(); } finally { lock.unlock(); } }
    boolean contains(String msg) { lock.lock(); try { return pending.contains(msg); } finally { lock.unlock(); } }
}
