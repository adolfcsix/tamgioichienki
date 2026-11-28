/** Server-owned repeatable mob rewards. Boss pools and quest rewards are separate. */
final class CombatReward {
    record Amount(int power,int potential,int gold) {
        String event(){return "MOB_REWARD|"+power+"|"+potential+"|"+gold;}
    }
    static Amount nominal(Main.Mob m){
        if(m.boss)throw new IllegalArgumentException("Boss uses contribution pool");
        if(DeepRegions.contains(m.map))return DeepRegions.reward(m.ecology.role());
        if(m.ecology!=null)return switch(m.ecology.role()){
            case 0 -> new Amount(15,8,5);
            case 1 -> new Amount(19,10,6);
            case 2 -> new Amount(23,12,8);
            case 3 -> new Amount(30,16,11);
            default -> throw new IllegalArgumentException("Unknown ecology role");
        };
        return m.elite?new Amount(25,12,9):new Amount(WorldRegions.power(m.map),WorldRegions.potential(m.map),WorldRegions.gold(m.map));
    }
    /** Ordinary kills still progress at the storage cap. Excess currency is discarded, never wrapped. */
    static Amount grant(Main.Player p,Amount n){
        var actual=new Amount(Math.min(n.power(),Integer.MAX_VALUE-p.power),Math.min(n.potential(),Integer.MAX_VALUE-p.potential),Math.min(n.gold(),Integer.MAX_VALUE-p.gold));
        p.power+=actual.power();p.potential+=actual.potential();p.gold+=actual.gold();return actual;
    }
    private CombatReward(){}
}
