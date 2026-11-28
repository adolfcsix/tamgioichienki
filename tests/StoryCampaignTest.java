import java.util.UUID;
public final class StoryCampaignTest {
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
 static void claim(Main.Player p,int c,String expected){check(StoryCampaign.claim(p,c).equals(expected),"chapter "+c+" expected "+expected);}
 static Main.Player restore(Main.Player p){var copy=new Main.Player(p.id,p.name,p.race,null);copy.restore(p.data());return copy;}
 public static void main(String[] args){
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Story",race,null);p.x=210;
   claim(p,0,"STORY_INCOMPLETE");p.quest=5;p.signatureRank=1;
   claim(p,0,"STORY_REWARDED");claim(p,0,"STORY_STALE");claim(p,1,"STORY_INCOMPLETE");
   p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(60,40,6,0);
   p.x=400;claim(p,1,"STORY_FAR");p.x=210;p.hp=0;claim(p,1,"STORY_FAR");p.hp=100;
   p.gold=Integer.MAX_VALUE;claim(p,1,"REWARD_LIMIT");check(p.story.chapter()==1,"overflow advances");p.gold=0;
   claim(p,1,"STORY_REWARDED");claim(p,2,"STORY_INCOMPLETE");
   p.regional=new RegionalQuest.State(2,2,1);claim(p,2,"STORY_REWARDED");
   claim(p,3,"STORY_INCOMPLETE");p.frontierQuest=new FrontierQuest.State(4,0,0);claim(p,3,"STORY_REWARDED");
   claim(p,4,"STORY_INCOMPLETE");p.frontierQuest=p.frontierQuest.boss(3);claim(p,4,"STORY_REWARDED");
   int deep=DeepRegions.map(race);p.power=160;p.map=deep;
   StoryCampaign.credit(p,new Main.Mob(4,1040,DeepRegions.map((race+1)%3)));
   StoryCampaign.credit(p,new Main.Mob(1,320,deep));StoryCampaign.credit(p,new Main.Mob(6,1380,deep));
   check(p.story.guards()==0&&p.story.elites()==0,"wrong target credited");
   StoryCampaign.credit(p,new Main.Mob(4,1040,deep));p=restore(p);check(p.story.guards()==1,"active record lost");
   StoryCampaign.credit(p,new Main.Mob(4,1040,deep));StoryCampaign.credit(p,new Main.Mob(4,1040,deep));
   StoryCampaign.credit(p,new Main.Mob(5,1260,deep));StoryCampaign.credit(p,new Main.Mob(5,1260,deep));
   check(p.story.guards()==2&&p.story.elites()==1,"caps");claim(p,5,"STORY_FAR");p.map=race*2;p.x=210;claim(p,5,"STORY_REWARDED");
   check(p.story.guards()==0&&p.story.elites()==0,"hunt reset");
   claim(p,6,"STORY_INCOMPLETE");p.power=240;p.signatureRank=2;p.pet=new CompanionCombat.State(60,40,30,0);
   claim(p,6,"STORY_INCOMPLETE");p.petTraining=new CompanionTraining.State(4,1,UUID.randomUUID(),true,0,null,false);
   claim(p,6,"STORY_REWARDED");claim(p,6,"STORY_STALE");claim(p,7,"STORY_DONE");
   p=restore(p);check(p.story.chapter()==7&&p.gold==40&&p.potential==20,"final roundtrip and reward cap");
   check(StoryCampaign.json(p).contains("Hoàn thành chính tuyến"),"snapshot");
  }
  try{new StoryCampaign.State(4,1,0);throw new AssertionError("invalid state");}catch(IllegalArgumentException ok){}
  try{new StoryCampaign.State(5,3,0);throw new AssertionError("invalid state");}catch(IllegalArgumentException ok){}
  System.out.println("PASS three racial seven-chapter chains and legacy milestones");
  System.out.println("PASS mentor distance, death, incomplete objectives, stale replay and overflow");
  System.out.println("PASS scoped deep hunt, wrong roles/maps/boss rejected and counts capped");
  System.out.println("PASS active/completed character record restore and capped one-time 40 gold / 20 potential");
  System.out.println("PASS invalid state rejection and finished snapshot");
 }
}
