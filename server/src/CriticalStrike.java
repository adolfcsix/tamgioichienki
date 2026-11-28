/** Opt-in direct attack criticals. No training or secondary gear preserves legacy combat. */
final class CriticalStrike {
    record Result(int damage,boolean critical) {}
    static int gain(int race){return race==2?2:1;}
    static int cost(int rank){return 40+20*rank;}
    static int chance(Main.Player p){return Math.min(30,p.training.critical()*gain(p.race)+EquipmentAffixes.worn(p).critical()+EquipmentSets.worn(p).critical());}
    static Result resolve(Main.Player p,int skill,int damage,int roll){
        if(roll<0||roll>=100||damage<0)throw new IllegalArgumentException("invalid strike");
        boolean critical=(skill==0||skill==1)&&roll<chance(p);
        return new Result(critical?(int)Math.min(Integer.MAX_VALUE,3L*damage/2):damage,critical);
    }
    private CriticalStrike(){}
}
