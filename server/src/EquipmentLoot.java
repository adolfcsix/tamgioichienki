/** Additive loot table, only invoked by the existing confirmed kill/payout path.
 * Uniform server rolls: 0..99 and one of five equipment slots. No client roll input. */
final class EquipmentLoot {
    record Reward(int item,int quality) {}
    static Reward roll(Main.Player p,Main.Mob m,int roll,int slot){
        if(roll<0||roll>=100||slot<0||slot>=5)throw new IllegalArgumentException("Invalid loot roll");
        if(!WorldRegions.advanced(m.map)||p.map!=m.map||p.power<60)return null;
        boolean elite=m.elite||(m.ecology!=null&&m.ecology.role()==3);
        int tier=2,quality=ItemQuality.COMMON;
        if(m.boss){if(p.power<160||roll>=50)return null;tier=3;quality=ItemQuality.EXCEPTIONAL;}
        else if(elite){if(roll>=25)return null;quality=ItemQuality.RARE;if((WorldRegions.frontier(m.map)||DeepRegions.contains(m.map))&&p.power>=160&&roll<15)tier=3;}
        else if(roll>=8)return null;
        int id=slot==0?(tier==2?24:25+p.race):(tier==2?7+slot:11+p.race*4+slot);
        if(!EquipmentCatalog.eligible(p,id))throw new IllegalStateException("Ineligible loot");
        return new Reward(id,quality);
    }
    private EquipmentLoot(){}
}
