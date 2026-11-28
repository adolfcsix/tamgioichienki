/** Test fixture only: one late-level companion and one weakened public mob. */
public final class CompanionProgressionHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.equals("PetGrowth")&&seeded.add(p.id)){
    p.quest=5;p.map=1;p.x=340;p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(50,40,16,0);var m=Main.mobs(p).getFirst();m.x=340;m.hp=10;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
