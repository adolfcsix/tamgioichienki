/** Immutable server-side combat definitions. All values are original trial balance. */
final class CombatSkills {
    record Skill(String name, int range, int ki, int damage, int heal, long cooldownMs) {}
    private static final Skill BASIC = new Skill("Đánh",65,0,12,0,0);
    private static final Skill[] BOLT = {
        new Skill("Chưởng",190,12,23,0,1800), new Skill("Chưởng",190,12,20,0,1800),
        new Skill("Chưởng",190,12,26,0,1800)
    };
    private static final Skill[] SIGNATURE = {
        new Skill("Liên kích",95,18,34,0,3000),
        new Skill("Sinh lực",135,16,22,18,3000),
        new Skill("Tinh phá",230,25,40,0,3000)
    };
    static Skill get(int race,int id) {
        if(race<0||race>=SIGNATURE.length) return null;
        return switch(id){case 0 -> BASIC;case 1 -> BOLT[race];case 2 -> SIGNATURE[race];default -> null;};
    }
    private CombatSkills() {}
}
