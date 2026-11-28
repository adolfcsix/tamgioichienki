public final class StoryMasteryTest {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 public static void main(String[] args){
  Main.initializeRooms();
  for(int race=0;race<3;race++){
   var boss=Main.rooms.get(Main.room(16+race,2)).stream().filter(m->m.boss).findFirst().orElseThrow();
   var p=DeepBossTest.ready(1,race,2,boss.x-10);var helper=DeepBossTest.ready(2,race,2,boss.x-20);
   p.story=new StoryCampaign.State(7,0,0);p.storyTrials=4;p.gold=100;p.stones=10;p.map=race*2;p.x=Forge.X;
   p.gloveItems=GloveInventory.buy(p.gloveItems,2);var id=p.gloveItems.bag().getFirst();var spare=p.gloveItems.bag().getLast();
   check(Forge.upgrade(p,spare,0).equals("FORGE_OK")&&Forge.upgrade(p,spare,1).equals("FORGE_OK")&&p.storyTrials==4,"unworn excluded");
   p.gloveItems=GloveInventory.wear(p.gloveItems,id);
   check(Forge.upgrade(p,id,0).equals("FORGE_OK")&&p.storyTrials==4,"+1 insufficient");
   check(Forge.upgrade(p,id,0).equals("FORGE_STALE")&&p.storyTrials==4,"stale");
   var prior=p.gold;p.gold=0;check(Forge.upgrade(p,id,1).equals("FORGE_GOLD_LOW")&&p.storyTrials==4,"failure no progress");p.gold=prior;
   // Prior encounter contribution cannot satisfy the fresh objective.
   boss.contribution.record(p,boss.hp,BossEncounter.minimum(boss));
   check(Forge.upgrade(p,id,1).equals("FORGE_OK")&&p.storyTrials==5,"worn +2");
   check(boss.contribution.trialDamageOf(p)==0,"old damage excluded");check(p.achievements.forges()==4,"only successful refinements counted");
   var copy=new Main.Player(p.id,p.name,p.race,null);copy.restore(p.data());check(copy.storyTrials==5&&Forge.rank(copy,id)==2,"restore upgrade");
   p.map=16+race;p.zone=2;p.x=boss.x-10;Main.players.clear();Main.players.put(p.id,p);Main.players.put(helper.id,helper);
   var foreign=Main.rooms.get(Main.room(16+(race+1)%3,2)).stream().filter(m->m.boss).findFirst().orElseThrow();foreign.contribution.record(p,foreign.hp,BossEncounter.minimum(foreign));StoryTrials.paidBoss(p,foreign);check(p.storyTrials==5,"wrong race boss");foreign.contribution.clear();
   int min=BossEncounter.minimum(boss);check(Main.hit(p,boss,0,min,0,1000,0),"fresh hit");check(p.storyTrials==5,"not before payout");
   check(Main.hit(helper,boss,0,boss.hp,0,1100,0)&&p.storyTrials==6,"real eligible boss payout");check(boss.contribution.trialDamageOf(p)==0,"ledger reset");check(p.achievements.bosses()==1&&helper.achievements.bosses()==1,"eligible boss achievements");
   check(StoryTrials.claim(p,6).equals("TRIAL_FAR"),"report range");p.map=NeutralHub.MAP;p.x=NeutralHub.GUIDE_X;p.gold=Integer.MAX_VALUE;check(StoryTrials.claim(p,6).equals("REWARD_LIMIT")&&p.storyTrials==6,"overflow");p.gold=10;int tn=p.potential;
   check(StoryTrials.claim(p,6).equals("TRIAL_MASTER_REWARDED")&&p.storyTrials==7&&p.gold==18&&p.potential==tn+4,"final exact");check(StoryTrials.claim(p,6).equals("TRIAL_STALE")&&StoryTrials.claim(p,7).equals("TRIAL_DONE"),"replay");copy.restore(p.data());check(copy.storyTrials==7&&copy.gold==18,"terminal restore");
   System.out.println("PASS race "+race+": unworn, +1, failure, replay, +2, restore, fresh damage, foreign boss, payout, exact final reward");
  }
  Main.players.clear();Main.rooms.clear();Main.drops.clear();
 }
}
