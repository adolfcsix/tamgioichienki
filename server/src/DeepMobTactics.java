/** Species-specific late PvE tactics. Values are trial balance, not NRO source data. */
final class DeepMobTactics {
    record Profile(String tactic, boolean passive, int range, int leash, int patrol, int chase, int rageDamage, long rageWindupReduction) {
        boolean enraged(Main.Mob m){return rageDamage>0 && m.hp>0 && (long)m.hp*2<=m.maxHp;}
    }
    private static final Profile[][] PROFILES={
        {new Profile("Gió cắt",false,60,96,18,130,0,0),new Profile("Truy phong",false,38,120,18,155,0,0),new Profile("Trấn địa",false,42,48,6,90,0,0),new Profile("Cuồng phong",false,44,96,12,130,5,100)},
        {new Profile("Phản kích",true,38,72,10,110,0,0),new Profile("Săn rễ",false,38,110,14,145,0,0),new Profile("Giữ rễ",false,42,40,4,85,0,0),new Profile("Mộc nộ",false,44,96,12,130,4,80)},
        {new Profile("Tinh tiễn",false,64,90,12,130,0,0),new Profile("Truy sát",false,38,115,16,150,0,0),new Profile("Chấn giáp",false,46,48,5,95,0,0),new Profile("Tinh nộ",false,46,96,12,130,6,120)}
    };
    static Profile profile(int map,int id){var ecology=DeepRegions.contains(map)?DeepRegions.profile(map,id):null;return ecology==null?null:PROFILES[map-DeepRegions.FIRST][ecology.role()];}
    static Profile profile(Main.Mob m){return profile(m.map,m.id);}
    static int range(Main.Mob m){var p=profile(m);return p==null?MobBrain.STRIKE_RANGE:p.range();}
    static int leash(Main.Mob m){if(m.boss)return BossEncounter.profile(m).leash();var p=profile(m);return p==null?MobBrain.LEASH:p.leash();}
    static int chase(Main.Mob m){var p=profile(m);return p==null?MobBrain.CHASE_RANGE:p.chase();}
    static int patrol(Main.Mob m){var p=profile(m);return p==null?MobBrain.PATROL_RADIUS:p.patrol();}
    static boolean passive(Main.Mob m){var p=profile(m);return p!=null&&p.passive();}
    static int damage(Main.Mob m){var p=profile(m);return m.damage+(p!=null&&p.enraged(m)?p.rageDamage():0);}
    static long windup(Main.Mob m){long base=m.ecology==null?MobBrain.WINDUP_MS:m.ecology.windup();var p=profile(m);return base-(p!=null&&p.enraged(m)?p.rageWindupReduction():0);}
    private DeepMobTactics(){}
}
