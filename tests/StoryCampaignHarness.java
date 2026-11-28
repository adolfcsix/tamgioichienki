/** Test-only fixture. Production server never seeds progression. */
public final class StoryCampaignHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.signatureRank=2;p.power=240;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0,0,0,3);p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(60,40,30,0);p.petTraining=new CompanionTraining.State(4,1,java.util.UUID.randomUUID(),true,0,null,false);p.x=210;
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
