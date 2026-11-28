/** Test-only seed: rank 3 and max-level companion; production commands perform all upgrades. */
public final class CompanionGearProgressionHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("GearHero")&&seeded.add(p.id)){p.quest=5;p.gold=1000;p.stones=12;p.petMode=1;p.pet=new CompanionCombat.State(60,40,47,0);p.petTraining=new CompanionTraining.State(3,0,java.util.UUID.randomUUID(),true,3,java.util.UUID.randomUUID(),true);}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
