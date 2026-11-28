/** Suppress closely spaced catch-up broadcasts; full snapshots are replaceable. */
final class BroadcastGate {
    static final long MIN_GAP=75_000_000L;
    private long last;
    private boolean started;
    boolean allow(long now){
        if(started&&now-last<MIN_GAP)return false;
        started=true;last=now;return true;
    }
}
