/** Test-only placement and low HP targets; normal ATTACK, kill credit, zone and resume paths. */
public final class StoryHuntHarness {
 public static void main(String[] args)throws Exception{
  Thread.startVirtualThread(()->{var seeded=new java.util.HashSet<Integer>();while(true){{Main.LOCK.lock();try{for(var p:Main.players.values())if(seeded.add(p.id)){
   p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.frontierQuest=new FrontierQuest.State(4,0,0);p.power=160;p.story=new StoryCampaign.State(5,0,0);p.map=DeepRegions.map(p.race);p.x=1100;
   for(int z=1;z<=2;z++)for(var m:Main.rooms.get(Main.room(p.map,z)))if(m.id==1||m.id==4||m.id==5){m.x=1100;m.y=Main.GROUND;m.hp=1;}
  }}finally{Main.LOCK.unlock();}}try{Thread.sleep(5);}catch(InterruptedException e){return;}}});Main.main(args);
 }
}
