/** Test-only unlock, positioning and deterministic target HP. */
public final class AwakeningHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Awaken")&&seeded.add(p.id)){p.quest=5;p.signatureRank=2;p.power=p.name.endsWith("Lock")?239:240;p.map=WorldRegions.combatMap(p.race);p.x=340;}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
