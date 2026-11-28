/** Test-only seed of potential and a fixed valid combat position. */
public final class CriticalTrainingHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Crit")&&seeded.add(p.id)){p.potential=1500;p.map=p.race*2+1;p.x=280;}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
