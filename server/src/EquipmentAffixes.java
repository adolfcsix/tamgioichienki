/** Fixed secondary attributes for tier II/III gear. Quality enhances only existing attributes. */
final class EquipmentAffixes {
    record Bonus(int hp,int ki,int critical) {
        Bonus plus(Bonus b){return new Bonus(hp+b.hp,ki+b.ki,critical+b.critical);}
    }
    static final int HP_CAP=48, KI_CAP=26, CRIT_CAP=7;
    static Bonus forItem(int type,int quality){
        var e=EquipmentCatalog.get(type);
        if(e==null||e.tier()<2)return new Bonus(0,0,0);
        int factor=e.tier()-1;
        int q=switch(quality){case ItemQuality.RARE->2;case ItemQuality.EXCEPTIONAL->3;default->0;};
        return switch(e.slot()){
            case 3->new Bonus(12*factor+2*q,0,0);
            case 4->new Bonus(0,10*factor+2*q,0);
            case 5->new Bonus(6*factor+2*q,0,0);
            case 6->new Bonus(0,0,2*factor+q);
            default->new Bonus(0,0,0);
        };
    }
    static Bonus worn(Main.Player p){
        Bonus b=new Bonus(0,0,0);
        for(var g:p.gear)if(g.worn())b=b.plus(forItem(g.type(),ItemQuality.quality(p,g.id())));
        return new Bonus(Math.min(HP_CAP,b.hp()),Math.min(KI_CAP,b.ki()),Math.min(CRIT_CAP,b.critical()));
    }
    static void clampResources(Main.Player p){p.hp=Math.min(p.hp,StatTraining.maxHp(p));p.ki=Math.min(p.ki,StatTraining.maxKi(p));}
    static String json(Main.Player p){var b=worn(p);return "{\"hp\":"+b.hp()+",\"ki\":"+b.ki()+",\"critical\":"+b.critical()+"}";}
    private EquipmentAffixes(){}
}
