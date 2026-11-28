/** Test-only seeded milestones and owned drops; no production command grants progress. */
public final class StoryTrialsHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=240;p.story=new StoryCampaign.State(7,0,0);p.gold=20;
   if(p.name.startsWith("Report")){p.storyTrials=3;p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;}
   else {p.map=DeepRegions.map(p.race);p.x=120;int b=StoryTrials.base(p);for(int i=0;i<4;i++)Main.addDrop(p,b,120,System.currentTimeMillis(),0);for(int i=0;i<2;i++)Main.addDrop(p,b+1,120,System.currentTimeMillis(),0);Main.addDrop(p,b+2,120,System.currentTimeMillis(),0);}
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
