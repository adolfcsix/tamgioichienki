/** Read-only export of server form definitions. */
public final class AwakeningDossier {
 public static void main(String[] args){
  System.out.println("race\ttier\tname\tki\tattack\tdefense\tduration_ms\tcooldown_ms\tpower_required\tquest_required\tsignature_rank_required");
  for(int race=0;race<3;race++)for(int tier=1;tier<=2;tier++){
   var f=Transformation.spec(race,tier);
   System.out.printf("%d\t%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t5\t%d%n",race,tier,f.name(),f.ki(),f.attack(),f.defense(),f.duration(),f.cooldown(),tier==1?0:Transformation.AWAKEN_POWER,tier==1?1:Transformation.AWAKEN_RANK);
  }
 }
}
