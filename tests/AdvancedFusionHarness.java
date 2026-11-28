/** Test-only seed of eligible owner and equipped companion. */
public final class AdvancedFusionHarness {
 public static void main(String[] args)throws Exception{
 Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("Merge")&&seeded.add(p.id)){p.quest=5;p.signatureRank=2;p.power=p.name.endsWith("Lock")?239:240;p.map=WorldRegions.combatMap(p.race);p.x=340;p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(85,60,47,0);p.petTraining=new CompanionTraining.State(6,2,java.util.UUID.randomUUID(),true,6,java.util.UUID.randomUUID(),true);}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
