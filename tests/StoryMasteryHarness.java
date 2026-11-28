/** Test fixtures supply campaign/locations only; production commands credit objectives. */
public final class StoryMasteryHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0,0,0,1);p.power=240;p.story=new StoryCampaign.State(7,0,0);p.attackLevel=20;p.training=new StatTraining.State(20,20,10);p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);p.beans=20;
   if(p.name.startsWith("Forge")){p.storyTrials=4;p.map=p.race*2;p.x=Forge.X;p.gold=20;p.stones=2;p.gloveItems=GloveInventory.buy(p.gloveItems,1);p.gloveItems=GloveInventory.wear(p.gloveItems,p.gloveItems.bag().getFirst());}
   else if(p.name.startsWith("Report")){p.storyTrials=6;p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;}
   else if(p.name.startsWith("Raid")){p.storyTrials=2;p.map=NeutralHub.MAP;p.x=720;}
   else {p.storyTrials=5;p.map=16+p.race;p.x=1380;p.zone=p.name.startsWith("Watch")?1:2;}
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
