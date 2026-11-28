public final class StoryTrialsTest {
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
 static void claim(Main.Player p,int stage,String result){check(StoryTrials.claim(p,stage).equals(result),"claim "+stage+": "+result);}
 static void fill(Main.Player p){int b=StoryTrials.base(p);p.materials=DeepMaterials.initial().add(b,6).add(b+1,2).add(b+2,1).add(b+3,1);}
 public static void main(String[] args)throws Exception{
  for(int race=0;race<3;race++){
   var p=new Main.Player(race+1,"Trial",race,null);claim(p,0,"TRIAL_LOCKED");p.story=new StoryCampaign.State(7,0,0);p.quest=5;p.power=240;p.frontierQuest=new FrontierQuest.State(4,0,0);p.regional=new RegionalQuest.State(2,2,1);p.gold=20;
   fill(p);claim(p,0,"TRIAL_FAR");p.map=DeepRegions.map(race);p.x=120;p.hp=0;claim(p,0,"TRIAL_FAR");p.hp=100;
   var materials=p.materials;p.materials=DeepMaterials.initial();claim(p,0,"TRIAL_MATERIAL_LOW");p.materials=materials;int b=StoryTrials.base(p);
   var t=p.materialTicket;check(DeepMaterials.craft(p,"BEAN",t).equals("CRAFT_OK")&&p.storyTrials==0,"early craft");
   claim(p,0,"TRIAL_DELIVERED");check(p.materials.count(b)==2&&p.materials.count(b+1)==1,"consume exact");claim(p,0,"TRIAL_STALE");claim(p,1,"TRIAL_ACTION_REQUIRED");
   t=p.materialTicket;p.stones=99;check(DeepMaterials.craft(p,"STONE",t).equals("BAG_FULL")&&p.storyTrials==1,"failed craft");p.stones=0;
   check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_OK")&&p.storyTrials==2&&p.stones==2&&p.gold==18,"successful craft");check(DeepMaterials.craft(p,"STONE",t).equals("CRAFT_STALE"),"replayed craft");
   var saved=p.data();var copy=new Main.Player(p.id,p.name,p.race,null);copy.restore(saved);check(copy.storyTrials==2&&copy.story.chapter()==7&&copy.materials.equals(p.materials),"record restore");claim(copy,2,"TRIAL_ACTION_REQUIRED");
   check(StoryTrials.json(copy).contains("Hòa Ước"),"projection");
  }
  System.out.println("PASS three races, original campaign lock, exact turn-in, failure, stale replay, real crafting and character roundtrip");
  Main.initializeRooms();var a=DungeonTest.p(1,0);var b=DungeonTest.p(2,1);a.power=b.power=240;a.story=b.story=new StoryCampaign.State(7,0,0);a.storyTrials=b.storyTrials=2;DungeonTest.team(a,b);
  long now=System.currentTimeMillis();a.dungeonRewards=new DungeonRewards.State(ExtraQuests.day(now),3,0);
  DungeonRewardsTest.clear(a,b,now,Dungeon.Difficulty.NORMAL);
  check(a.storyTrials==2&&b.storyTrials==3,"only eligible payout advances");claim(a,2,"TRIAL_ACTION_REQUIRED");
  b.x=0;claim(b,3,"TRIAL_FAR");b.x=NeutralHub.GUIDE_X;int g=b.gold,tn=b.potential;b.gold=Integer.MAX_VALUE;claim(b,3,"REWARD_LIMIT");check(b.storyTrials==3,"overflow");b.gold=g;
  claim(b,3,"TRIAL_REWARDED");claim(b,3,"TRIAL_STALE");claim(b,4,"TRIAL_ACTION_REQUIRED");check(b.gold==g+12&&b.potential==tn+6,"reward exact");
  var c=new Main.Player(2,"Trial",1,null);c.restore(b.data());check(c.storyTrials==4&&c.gold==b.gold,"terminal restore");
  System.out.println("PASS real dungeon hit/payout path, capped player excluded, NPC gate, overflow and one-time reward");
  try{StoryTrials.validate(8,a.story);throw new AssertionError("stage overflow");}catch(IllegalArgumentException expected){}
  try{StoryTrials.validate(1,StoryCampaign.initial());throw new AssertionError("locked stage");}catch(IllegalArgumentException expected){}
  System.out.println("PASS invalid persisted stages rejected");
 }
}
