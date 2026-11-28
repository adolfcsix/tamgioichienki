/** Level-six innate skills, derived from the companion's existing owner-race identity. */
final class CompanionSignature {
    static final int UNLOCK_LEVEL=6, SKILL=2;
    record Profile(String name,int bonus,int range,int ki,long cooldown,int heal){}
    private static final Profile[] PROFILES={
        new Profile("Liên Võ",14,75,10,2200,0),
        new Profile("Sinh Mộc",6,100,10,2400,8),
        new Profile("Tinh Tiễn",10,190,12,2600,0)
    };
    static Profile profile(Main.Player p){return PROFILES[p.race];}
    static boolean unlocked(Main.Player p){return p.petMode!=Companion.NONE&&CompanionCombat.level(p.pet)>=UNLOCK_LEVEL;}
    static CompanionCombat.State spend(Main.Player p,long now,int earned){
        var s=p.pet;var spec=profile(p);int xp=Math.min(CompanionCombat.MAX_XP,s.xp()+earned);
        // Healing is capped by the pre-hit maximum; leveling itself does not heal.
        return new CompanionCombat.State(Math.min(CompanionCombat.maxHp(s.xp()),s.hp()+spec.heal()),s.ki()-spec.ki(),xp,now+spec.cooldown());
    }
    static String json(Main.Player p){var s=profile(p);return "{\"name\":\""+s.name()+"\",\"unlocked\":"+unlocked(p)+",\"level\":"+UNLOCK_LEVEL+",\"damage\":"+CompanionTraining.damage(p,SKILL)+",\"range\":"+s.range()+",\"ki\":"+s.ki()+",\"cooldownMs\":"+s.cooldown()+",\"heal\":"+s.heal()+"}";}
}
