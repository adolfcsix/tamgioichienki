/** Test-only: place guests in the two actual advanced rooms. */
public class CombatModelHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.map=WorldRegions.advancedMap(p.race);p.zone=1;p.x=p.name.startsWith("Watcher")?100:335;p.attackLevel=20;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
