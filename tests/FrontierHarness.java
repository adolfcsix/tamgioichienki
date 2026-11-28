/** Test-only seed: no changes to live player progression. */
public final class FrontierHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.map=9+p.race;p.x=1380;p.zone=p.name.equals("FrontierZone")?2:1;
   if(!p.name.equals("FrontierLock"))p.regional=new RegionalQuest.State(2,2,1);
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
