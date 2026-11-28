/** Test-only server setup: grants prerequisites to named fixture players, never shipped on production classpath. */
public final class RegionalQuestHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.x=210;p.attackLevel=20;p.beans=20;
   if(p.name.equals("EliteFixture")){p.map=9;p.x=1260;p.regional=new RegionalQuest.State(1,0,0);}
   if(p.name.equals("ClaimFixture"))p.regional=new RegionalQuest.State(1,2,1);
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});
  Main.main(args);
 }
}
