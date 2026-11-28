/** Export representative eligible levels and worn gear combinations, from production formulas. */
public final class AdvancedFusionDossier {
 public static void main(String[] args){
  System.out.println("race\tlevel\tbracer_worn_rank\tguard_worn_rank\tname\tki\tpet_ki\tattack\tdefense\tduration_ms\tcooldown_ms\tpower_required\tsignature_rank_required");
  for(int r=0;r<3;r++)for(int xp:new int[]{30,38,47})for(int b=0;b<=CompanionTraining.MAX_BRACER;b++)for(int g=0;g<=CompanionTraining.MAX_GUARD;g++){
   int level=CompanionCombat.levelForXp(xp);if(CompanionTraining.requiredLevel(Math.max(b,g))>level)continue;
   var p=new Main.Player(1,"Dossier",r,null);p.petMode=Companion.FOLLOW;p.pet=new CompanionCombat.State(CompanionCombat.maxHp(xp),CompanionCombat.maxKi(xp),xp,0);p.petTraining=new CompanionTraining.State(b,0,b==0?null:new java.util.UUID(0,1),b>0,g,g==0?null:new java.util.UUID(0,2),g>0);var f=Fusion.spec(p,2);
   System.out.printf("%d\t%d\t%d\t%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d%n",r,level,b,g,f.name(),f.ki(),f.petKi(),f.attack(),f.defense(),f.duration(),f.cooldown(),Fusion.ADVANCED_POWER,Fusion.ADVANCED_RANK);
  }
 }
}
