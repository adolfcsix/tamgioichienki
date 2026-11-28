public final class FrontierSamplesTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static void event(Main.Player p,boolean claim,int stage,String expected){check(FrontierQuest.sideInteract(p,claim,stage).equals(expected),expected);}
 static void kill(Main.Player p,int map,int id){p.frontierQuest=FrontierQuest.kill(p.frontierQuest,p.race,map,FrontierEcology.profile(map,id));}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Samples",race,null);p.map=12+race;p.x=160;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);
   event(p,false,0,"FRONTIER_SIDE_LOCKED");p.frontierQuest=new FrontierQuest.State(2,0,0);
   kill(p,p.map,2);check(p.frontierQuest.samples()==0,"preaccept");p.x=300;event(p,false,0,"FRONTIER_QUEST_FAR");p.x=160;p.hp=0;event(p,false,0,"FRONTIER_QUEST_FAR");p.hp=100;
   event(p,false,0,"FRONTIER_SIDE_ACCEPTED");event(p,false,0,"FRONTIER_QUEST_STALE");event(p,true,1,"FRONTIER_QUEST_INCOMPLETE");
   check(FrontierQuest.interact(p,false,2).equals("FRONTIER_QUEST_ACCEPTED"),"chapter accept");
   kill(p,12+(race+1)%3,2);kill(p,9+race,2);kill(p,p.map,1);kill(p,p.map,4);check(p.frontierQuest.samples()==0&&p.frontierQuest.first()==1,"wrong objectives");
   for(int i=0;i<4;i++)kill(p,p.map,2);check(p.frontierQuest.sideReady()&&p.frontierQuest.samples()==3&&p.frontierQuest.first()==1,"cap and independent progress");
   var copy=new Main.Player(p.id,p.name,race,null);copy.restore(p.data());check(copy.frontierQuest.equals(p.frontierQuest),"roundtrip");
   p.gold=Integer.MAX_VALUE;event(p,true,1,"REWARD_LIMIT");check(p.frontierQuest.sideReady(),"overflow unchanged");p.gold=0;
   event(p,true,1,"FRONTIER_SIDE_REWARDED");event(p,true,1,"FRONTIER_QUEST_STALE");event(p,false,2,"FRONTIER_SIDE_DONE");check(p.gold==12&&p.potential==6,"once");
   kill(p,p.map,4);kill(p,p.map,5);check(FrontierQuest.interact(p,true,3).equals("FRONTIER_QUEST_REWARDED"),"chapter claim");check(p.frontierQuest.sideStage()==2&&p.gold==47&&p.potential==26,"chapter preserves side");
   copy.restore(p.data());check(copy.frontierQuest.equals(p.frontierQuest),"final roundtrip");
   check(!FrontierQuest.dialogue(new FrontierQuest.State(0,0,0),race).equals(FrontierQuest.dialogue(p.frontierQuest,race)),"dialogue changes");
  }
  System.out.println("PASS sample gating, race/map/role filters and distance/death checks");
  System.out.println("PASS capped samples, parallel chapters and persisted record roundtrip");
  System.out.println("PASS stale replay, incomplete claim, overflow and one-time reward");
  System.out.println("PASS stage-based dialogue and completed chapter preserves samples");
  for(int[] a:new int[][]{{1,0,0,1,0},{2,0,0,0,1},{2,0,0,2,2},{2,0,0,1,4}}){try{new FrontierQuest.State(a[0],a[1],a[2],a[3],a[4]);throw new AssertionError("invalid sample state");}catch(IllegalArgumentException expected){}}
  System.out.println("PASS malformed side state rejected");
 }
}
