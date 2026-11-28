/** Seeds only potential for testing real TRAIN_STAT commands. */
public final class StatTrainingHarness {
    public static void main(String[] args)throws Exception{
        Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Stat")&&seeded.add(p.id))p.potential=100;}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
    }
}
