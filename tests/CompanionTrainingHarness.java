/** Test-only seed of progression and resources, never exposed by production server. */
public final class CompanionTrainingHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.equals("PetTraining")&&seeded.add(p.id)){p.quest=5;p.gold=50;p.potential=30;p.pet=new CompanionCombat.State(60,40,3,0);}}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
