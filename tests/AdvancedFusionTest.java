import java.util.UUID;
public final class AdvancedFusionTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 static Main.Player player(int race){var p=FusionTest.player(race);p.power=240;p.signatureRank=2;p.pet=new CompanionCombat.State(85,60,47,0);p.petTraining=new CompanionTraining.State(6,2,UUID.randomUUID(),true,6,UUID.randomUUID(),true);return p;}
 public static void main(String[] args){long now=100000;int[] attack={24,19,27},guard={3,8,3};
 for(int r=0;r<3;r++){
  var p=player(r);var f=Fusion.spec(p,2);check(f.attack()==attack[r]&&f.defense()==guard[r]);p.power=239;check(Fusion.start(p,2,now).equals("FUSION_LOCKED"));p.power=240;p.signatureRank=1;check(Fusion.start(p,2,now).equals("FUSION_LOCKED"));p.signatureRank=2;p.pet=new CompanionCombat.State(60,40,29,0);check(Fusion.start(p,2,now).equals("FUSION_LOCKED"));p.pet=new CompanionCombat.State(85,60,47,0);p.ki=f.ki()-1;check(Fusion.start(p,2,now).equals("FUSION_LOW_KI"));p.ki=100;p.pet=new CompanionCombat.State(85,f.petKi()-1,47,0);check(Fusion.start(p,2,now).equals("FUSION_LOW_KI")&&p.ki==100);p.pet=new CompanionCombat.State(85,60,47,0);
  check(Fusion.start(p,3,now).equals("FUSION_INVALID"));check(Fusion.start(p,2,now).equals("FUSION_ADVANCED_OK"));check(Fusion.tier(p,now)==2&&Fusion.bonus(p,now)==attack[r]&&Fusion.defense(p,now)==guard[r]&&p.ki==100-f.ki()&&p.pet.ki()==60-f.petKi());check(Fusion.start(p,2,now).equals("FORM_ACTIVE")&&Transformation.start(p,2,now).equals("FORM_ACTIVE")&&CompanionCombat.allowed(p,null,now).equals("PET_FUSED"));check(Fusion.bonus(p,now+f.duration()-1)==attack[r]&&Fusion.defense(p,now+f.duration())==0&&Fusion.tier(p,now+f.duration())==0);check(Fusion.start(p,now+f.duration()).equals("FUSION_COOLDOWN"));var q=player(r);q.restore(p.data());check(q.fusionTier==1&&q.fusionUntil==0&&q.transformReadyAt==now+f.cooldown()&&q.ki==100-f.ki()&&q.pet.ki()==60-f.petKi());p.hp=0;check(Fusion.bonus(p,now)==0&&Fusion.defense(p,now)==0);
 }
 System.out.println("PASS advanced fusion three races, unlock, KI, exclusion, expiry and restore");
 for(int r=0;r<3;r++){var p=player(r);p.petTraining=CompanionTraining.initial();check(Fusion.spec(p,2).attack()==attack[r]-6&&Fusion.spec(p,2).defense()==guard[r]-3);p.pet=new CompanionCombat.State(75,52,30,0);check(Fusion.spec(p,2).attack()==attack[r]-8);check(Fusion.start(p,now).equals("FUSION_OK")&&Fusion.bonus(p,now)==10&&Fusion.defense(p,now)==0);}
 System.out.println("PASS worn gear and level inheritance, unchanged basic fusion");
 }
}
