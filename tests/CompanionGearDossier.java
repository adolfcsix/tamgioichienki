/** Read-only dossier generated directly from the server formulas. */
public final class CompanionGearDossier {
 public static void main(String[] args){
  System.out.println("slot\trank\tlevel_required\tgold_upgrade\tstones_upgrade\tattack_worn\tdefense_worn\tbound\tsource");
  for(String slot:new String[]{"Hộ uyển","Hộ giáp"})for(int rank=1;rank<=CompanionTraining.MAX_BRACER;rank++){
   boolean b=slot.equals("Hộ uyển");System.out.printf("%s\t%d\t%d\t%d\t%d\t%d\t%d\ttrue\tVõ sư%n",slot,rank,CompanionTraining.requiredLevel(rank),b?CompanionTraining.goldCost(rank-1):CompanionTraining.guardCost(rank-1),CompanionTraining.stoneCost(rank-1),b?2*rank:0,b?0:rank);
  }
 }
}
