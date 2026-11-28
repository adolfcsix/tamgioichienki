/** Fixture seeds companion progression only; real commands perform all combat. */
public final class CompanionSignatureHarness {
 public static void main(String[] args)throws Exception{
  var seeded=new java.util.HashSet<Integer>();
  Thread.startVirtualThread(()->{while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(p.name.startsWith("PetSig")&&seeded.add(p.id)){
    p.quest=5;p.map=p.race*2+1;p.x=340;p.petMode=1;p.pet=new CompanionCombat.State(30,44,17,0);
    var m=Main.mobs(p).getFirst();m.x=330;m.hp=m.maxHp;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
