/** Test-only seed; clients use production movement/attack/transform commands. */
public final class TransformationHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Ascend")&&seeded.add(p.id)){p.quest=5;p.signatureRank=1;p.map=WorldRegions.combatMap(p.race);p.x=340;}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
