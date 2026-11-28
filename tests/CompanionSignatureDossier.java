public final class CompanionSignatureDossier {
 public static void main(String[] args){
  System.out.println("race\tname\tunlock_level\tbonus_damage\tdamage_at_unlock\trange_px\tki\tcooldown_ms\tself_heal");
  for(int race=0;race<3;race++){
   var p=new Main.Player(1,"Dossier",race,null);p.petMode=1;p.pet=new CompanionCombat.State(65,44,17,0);var s=CompanionSignature.profile(p);
   System.out.printf("%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d%n",race,s.name(),CompanionSignature.UNLOCK_LEVEL,s.bonus(),CompanionTraining.damage(p,2),s.range(),s.ki(),s.cooldown(),s.heal());
  }
 }
}
