/** Optional local diagnostics; fixed storage, no wire or simulation changes. One scheduler thread. */
final class LoopMetrics {
    static final long MS=1_000_000L;
    private final boolean enabled;
    private final Window ticks=new Window(), broadcasts=new Window();
    private long skippedBroadcasts, sequence;
    private final Window broadcastWait=new Window(), broadcastLocked=new Window();
    private final Window roomViews=new Window(), snapshotEncode=new Window(), snapshotEnqueue=new Window();
    void snapshotPhases(long views,long encode,long enqueue){if(enabled){roomViews.add(views,100*MS);snapshotEncode.add(encode,100*MS);snapshotEnqueue.add(enqueue,100*MS);}}
    boolean enabled(){return enabled;}
    void broadcastPhases(long wait,long locked){if(enabled){broadcastWait.add(wait,100*MS);broadcastLocked.add(locked,100*MS);}}
    void skippedBroadcast(){if(enabled)skippedBroadcasts++;}
    private long started=System.nanoTime();
    private final Deadline tickDeadline=new Deadline(), broadcastDeadline=new Deadline();
    static final class Deadline {
        long next, max, missed;
        void arm(long now){next=now;}
        void sample(long now,long period){long late=Math.max(0,now-next);max=Math.max(max,late);if(late>=period)missed++;next+=period;}
        void clear(){max=missed=0;}
        String fields(String prefix){return String.format(java.util.Locale.ROOT,"%s_late_max_ms=%.3f %s_late_period=%d",prefix,max/(double)MS,prefix,missed);}
    }
    void armTick(long now){tickDeadline.arm(now);}
    void armBroadcast(long now){broadcastDeadline.arm(now);}
    LoopMetrics(boolean enabled){this.enabled=enabled;}
    static final class Window {
        long count,sum,max,overBudget;
        void add(long nanos,long budget){count++;sum+=nanos;max=Math.max(max,nanos);if(nanos>budget)overBudget++;}
        String fields(String prefix){return String.format(java.util.Locale.ROOT,"%s_count=%d %s_avg_ms=%.3f %s_max_ms=%.3f %s_over=%d",prefix,count,prefix,count==0?0:sum/(double)count/MS,prefix,max/(double)MS,prefix,overBudget);}
        void clear(){count=sum=max=overBudget=0;}
    }
    void runTick(Runnable task){run(task,ticks,tickDeadline,50*MS);}
    void runBroadcast(Runnable task){run(task,broadcasts,broadcastDeadline,100*MS);}
    private void run(Runnable task,Window window,Deadline deadline,long budget){
        long start=enabled?System.nanoTime():0;
        if(enabled)deadline.sample(start,budget);
        try{task.run();}catch(Exception e){e.printStackTrace();}
        finally{if(enabled){long now=System.nanoTime();window.add(now-start,budget);if(now-started>=5000*MS)emit(now);}}
    }
    // Called only after the scheduler has terminated; never races a sample.
    void finish(){if(enabled){if(ticks.count>0||broadcasts.count>0)emit(System.nanoTime());System.out.println("LOOP_METRICS_COMPLETE");}}
    private void emit(long now){
            Runtime r=Runtime.getRuntime();
            System.out.println("LOOP_METRICS seq="+(++sequence)+" elapsed_ms="+(now-started)/MS+" "+ticks.fields("tick")+" "+broadcasts.fields("broadcast")+" "+tickDeadline.fields("tick")+" "+broadcastDeadline.fields("broadcast")+" "+broadcastWait.fields("broadcast_lock_wait")+" "+broadcastLocked.fields("broadcast_locked")+" "+roomViews.fields("broadcast_views")+" "+snapshotEncode.fields("broadcast_encode")+" "+snapshotEnqueue.fields("broadcast_enqueue")+" broadcast_skipped="+skippedBroadcasts+" heap_used_bytes="+(r.totalMemory()-r.freeMemory()));
            skippedBroadcasts=0;roomViews.clear();snapshotEncode.clear();snapshotEnqueue.clear();broadcastWait.clear();broadcastLocked.clear();ticks.clear();broadcasts.clear();tickDeadline.clear();broadcastDeadline.clear();started=now;
    }
}
