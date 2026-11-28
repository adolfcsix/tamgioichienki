public final class FrontierQuestTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static void event(Main.Player p,boolean claim,int stage,String expected){check(FrontierQuest.interact(p,claim,stage).equals(expected),expected);}
 static void kill(Main.Player p,int map,int id){p.frontierQuest=FrontierQuest.kill(p.frontierQuest,p.race,map,FrontierEcology.profile(map,id));}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Frontier",race,null);p.map=12+race;p.x=160;
   event(p,false,0,"FRONTIER_LOCKED");p.quest=5;p.regional=new RegionalQuest.State(2,2,1);
   p.x=250;event(p,false,0,"FRONTIER_QUEST_FAR");p.x=160;p.hp=0;event(p,false,0,"FRONTIER_QUEST_FAR");p.hp=100;
   kill(p,p.map,1);check(p.frontierQuest.equals(FrontierQuest.initial()),"preaccept");
   event(p,false,0,"FRONTIER_QUEST_ACCEPTED");event(p,false,0,"FRONTIER_QUEST_STALE");event(p,true,1,"FRONTIER_QUEST_INCOMPLETE");
   kill(p,12+(race+1)%3,1);kill(p,9+race,1);kill(p,p.map,4);check(p.frontierQuest.first()==0,"wrong map/role");
   kill(p,p.map,1);kill(p,p.map,3);kill(p,p.map,1);kill(p,p.map,2);check(p.frontierQuest.ready()&&p.frontierQuest.first()==2,"chapter one capped");
   var copy=new Main.Player(p.id,p.name,race,null);copy.restore(p.data());check(copy.frontierQuest.equals(p.frontierQuest),"roundtrip");
   p.gold=Integer.MAX_VALUE;event(p,true,1,"REWARD_LIMIT");check(p.frontierQuest.ready(),"overflow unchanged");p.gold=0;
   event(p,true,1,"FRONTIER_QUEST_REWARDED");event(p,true,1,"FRONTIER_QUEST_STALE");check(p.gold==20&&p.potential==12,"reward once");
   kill(p,p.map,5);check(p.frontierQuest.first()==0&&p.frontierQuest.second()==0,"between chapters");
   event(p,false,2,"FRONTIER_QUEST_ACCEPTED");kill(p,p.map,1);kill(p,p.map,2);check(p.frontierQuest.first()==0,"chapter isolation");
   kill(p,p.map,4);kill(p,p.map,4);kill(p,p.map,5);event(p,true,3,"FRONTIER_QUEST_REWARDED");
   event(p,true,3,"FRONTIER_QUEST_STALE");event(p,false,4,"FRONTIER_QUEST_DONE");check(p.gold==55&&p.potential==32,"final reward");
   copy.restore(p.data());check(copy.frontierQuest.stage()==4&&copy.gold==55,"final roundtrip");
  }
  System.out.println("PASS three race chains, gates, guide distance and death");
  System.out.println("PASS authoritative role/map filters, progress caps and chapter ordering");
  System.out.println("PASS stale requests, incomplete claim, overflow and exact one-time rewards");
  System.out.println("PASS character record roundtrip at active and completed stages");
  try{new FrontierQuest.State(2,1,0);throw new AssertionError("invalid persisted state");}catch(IllegalArgumentException expected){}
  System.out.println("PASS invalid quest state rejection");
 }
}
