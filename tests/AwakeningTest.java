public final class AwakeningTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 static Main.Player player(int race){var p=new Main.Player(1,"Awaken",race,null);p.quest=5;p.signatureRank=2;p.power=240;p.map=WorldRegions.combatMap(race);p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(60,40,6,0);return p;}
 public static void main(String[] args){long now=100000;int[] costs={45,40,50}, attacks={12,9,14}, guards={0,3,0};long[] durations={18000,20000,14000}, cooldowns={60000,60000,65000};
  for(int race=0;race<3;race++){
   var p=player(race);p.power=239;check(Transformation.start(p,2,now).equals("AWAKEN_LOCKED"));p.power=240;p.signatureRank=1;check(Transformation.start(p,2,now).equals("AWAKEN_LOCKED"));p.signatureRank=2;p.quest=4;check(Transformation.start(p,2,now).equals("AWAKEN_LOCKED"));p.quest=5;p.map=race*2;check(Transformation.start(p,2,now).equals("AWAKEN_LOCKED"));p.map=WorldRegions.combatMap(race);
   p.ki=costs[race]-1;check(Transformation.start(p,2,now).equals("AWAKEN_LOW_KI"));check(p.ki==costs[race]-1);p.ki=100;check(Transformation.start(p,3,now).equals("TRANSFORM_INVALID"));
   check(Transformation.start(p,2,now).equals("AWAKEN_OK"));check(p.ki==100-costs[race]&&Transformation.tier(p,now)==2&&Transformation.bonus(p,now)==attacks[race]&&Transformation.defense(p,now)==guards[race]);check(CompanionTraining.damage(p,0)==12);check(!Transformation.available(p,now));
   check(Transformation.start(p,now+1).equals("TRANSFORM_ACTIVE"));check(Transformation.start(p,2,now+1).equals("TRANSFORM_ACTIVE"));check(Fusion.start(p,now+1).equals("FORM_ACTIVE"));check(p.ki==100-costs[race]);
   check(Transformation.bonus(p,now+durations[race]-1)==attacks[race]);check(Transformation.tier(p,now+durations[race])==0&&Transformation.bonus(p,now+durations[race])==0&&Transformation.defense(p,now+durations[race])==0);check(Transformation.start(p,now+durations[race]).equals("TRANSFORM_COOLDOWN"));check(Fusion.start(p,now+durations[race]).equals("FUSION_COOLDOWN"));
   var q=player(race);q.restore(p.data());check(q.transformTier==1&&q.transformUntil==0&&q.ki==100-costs[race]&&q.transformReadyAt==now+cooldowns[race]);check(Transformation.start(q,now+cooldowns[race]).equals("TRANSFORM_OK"));check(Transformation.bonus(q,now+cooldowns[race])==6&&Transformation.defense(q,now+cooldowns[race])==0);
   p.hp=0;check(Transformation.tier(p,now)==0);p.hp=100;Transformation.cancel(p);check(Transformation.tier(p,now)==0&&p.transformReadyAt==now+cooldowns[race]);
  }
  System.out.println("PASS three awakenings: unlock boundaries, KI, attack/defense, expiry, shared cooldown, restore and legacy basic");
  var p=player(0);p.burstUntil=now+1000;check(Transformation.start(p,2,now).equals("FORM_ACTIVE"));p.burstUntil=0;p.combo=new CombatCombo.Pending(new Main.Mob(1,300),1,1,0,95,34,2,200);check(Transformation.start(p,2,now).equals("COMBO_BUSY"));p.combo=null;check(Fusion.start(p,now).equals("FUSION_OK"));check(Transformation.start(p,2,now).equals("FORM_ACTIVE"));check(p.ki==70);System.out.println("PASS awakening mutual exclusion, combo and companion resource isolation");
 }
}
