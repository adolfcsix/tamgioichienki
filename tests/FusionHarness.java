/** Test-only seed; clients use production movement/attack/transform commands. */
public final class FusionHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Fuse")&&seeded.add(p.id)){p.quest=5;p.signatureRank=1;p.map=WorldRegions.combatMap(p.race);p.x=340;p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(60,40,6,0);}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
