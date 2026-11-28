/** Original trial balance for the race signature skill; rank zero is locked. */
final class SkillProgression {
    static final int MAX_RANK=5;
    static int cost(int rank){return rank==0?0:15*rank;}
    static int requiredPower(int rank){return rank==0?0:20*rank;}
    static CombatSkills.Skill effective(int race,int rank){
        CombatSkills.Skill base=CombatSkills.get(race,2);
        int extra=Math.max(0,rank-1);
        return new CombatSkills.Skill(base.name(),base.range(),base.ki()+extra*2,
                base.damage()+extra*5,base.heal()==0?0:base.heal()+extra*3,base.cooldownMs());
    }
    private SkillProgression(){}
}
