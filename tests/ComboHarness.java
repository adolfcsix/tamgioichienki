/** Fixture only: initial map and skill unlock; no control of damage or combo execution. */
public final class ComboHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.map=1;p.x=p.name.equals("ComboActor")?340:100;p.signatureRank=1;p.quest=1;
   if(p.name.equals("ComboOther"))p.zone=2;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
