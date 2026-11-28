/** Generates the progression reference table from authoritative formulas. */
public final class CompanionProgressionDossier {
 public static void main(String[] args){
  System.out.println("level\tminimum_xp\tmax_hp\tmax_ki\tbase_damage\tnext_xp");
  int previous=0;
  for(int xp=0;xp<=CompanionCombat.MAX_XP;xp++){
   var s=new CompanionCombat.State(0,0,xp,0);int level=CompanionCombat.level(s);if(level==previous)continue;previous=level;
   System.out.printf("%d\t%d\t%d\t%d\t%d\t%d%n",level,xp,CompanionCombat.maxHp(xp),CompanionCombat.maxKi(xp),CompanionCombat.damage(s),CompanionCombat.nextXp(s));
  }
 }
}
