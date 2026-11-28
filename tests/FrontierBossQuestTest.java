import java.net.Socket;
import java.util.*;
public final class FrontierBossQuestTest {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static Main.Player p(int id,int race){var peer=new Main.Peer(new Socket());var p=new Main.Player(id,"Quest"+id,race,peer);peer.player=p;p.quest=5;p.regional=new RegionalQuest.State(2,2,1);p.map=12+race;p.x=160;return p;}
 static void act(Main.Player p,String action,int stage,String expected){check(FrontierBossQuest.interact(p,action,stage).equals(expected),expected);}
 static void accept(Main.Player p){p.frontierQuest=new FrontierQuest.State(4,0,0,2,3);act(p,"ACCEPT",0,"FRONTIER_BOSS_ACCEPTED");act(p,"TRAVEL",1,"FRONTIER_BOSS_TRAVEL");p.x=180;}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=p(race+1,race);act(p,"ACCEPT",0,"FRONTIER_BOSS_LOCKED");p.frontierQuest=new FrontierQuest.State(4,0,0,2,3);p.x=300;act(p,"ACCEPT",0,"FRONTIER_QUEST_FAR");p.x=160;
   act(p,"TRAVEL",0,"FRONTIER_BOSS_LOCKED");accept(p);check(p.map==9&&p.zone==2,"shared zone");act(p,"RETURN",1,"NEAR_PORTAL");p.x=70;act(p,"RETURN",1,"FRONTIER_BOSS_TRAVEL");check(p.map==12+race&&p.x==160,"return own guide");act(p,"CLAIM",1,"FRONTIER_QUEST_INCOMPLETE");act(p,"TRAVEL",1,"FRONTIER_BOSS_TRAVEL");
   var copy=p(20+race,race);copy.restore(p.data());check(copy.map==9&&copy.frontierQuest.bossStage()==1,"checkpoint roundtrip");if(race!=0){check(WorldRegions.portal(copy)==null&&copy.map==12+race,"foreign portal return");}
  }
  System.out.println("PASS all race gates, shared zone, return routes and checkpoint roundtrip");
  var a=p(10,0);var b=p(11,1);var c=p(12,2);var d=p(13,0);var e=p(14,0);
  for(var p:List.of(a,b,c,d,e)){accept(p);Main.players.put(p.id,p);}d.zone=1;e.hp=0;
  // Only count damage after acceptance; pre-accept damage can still receive the original payout.
  c.frontierQuest=c.frontierQuest.boss(0);var m=new Main.Mob(6,180,9);m.contribution.record(c,240,50);c.frontierQuest=c.frontierQuest.boss(1);
  check(Main.hit(a,m,-1,80,0,1000,0),"owner pet damage");check(Main.hit(b,m,0,60,0,1100,0),"b damage");check(Main.hit(c,m,0,10,0,1200,0),"insufficient postaccept damage");m.contribution.record(d,90,24);m.contribution.record(e,90,24);
  check(Main.hit(a,m,0,90,0,1300,0),"finish");check(a.frontierQuest.bossStage()==2&&b.frontierQuest.bossStage()==2&&c.frontierQuest.bossStage()==1&&d.frontierQuest.bossStage()==1&&e.frontierQuest.bossStage()==1,"eligibility");check(m.contribution.questDamageOf(a)==0&&!Main.hit(a,m,0,10,0,1400,0),"consume once");
  System.out.println("PASS lethal path credits post-accept eligible contributors only, companion damage, zone/death exclusion and reset");
  a.x=70;act(a,"RETURN",2,"FRONTIER_BOSS_TRAVEL");int before=a.gold;int potential=a.potential;a.gold=Integer.MAX_VALUE;act(a,"CLAIM",2,"REWARD_LIMIT");a.gold=before;act(a,"CLAIM",2,"FRONTIER_BOSS_REWARDED");act(a,"CLAIM",2,"FRONTIER_QUEST_STALE");check(a.gold==before+40&&a.potential==potential+25&&a.frontierQuest.sideStage()==2,"once and side preserved");var copy=p(30,0);copy.restore(a.data());check(copy.frontierQuest.bossStage()==3,"save roundtrip");
  System.out.println("PASS one-time reward, overflow, replay protection and independent side state");
  try{new FrontierQuest.State(2,0,0,0,0,1);throw new AssertionError("invalid boss stage");}catch(IllegalArgumentException expected){}
  System.out.println("PASS malformed boss progress rejected");
 }
}
