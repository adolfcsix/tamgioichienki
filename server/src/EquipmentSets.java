/** Derived tier III race set effects; no persisted or client-supplied bonus state. */
final class EquipmentSets {
    record Bonus(int pieces,int attack,int defense,int critical) {}
    private record SetSpec(String name,int attack,int defense,int critical) {}
    private static final SetSpec[] SPECS={
        new SetSpec("Võ tâm",2,1,2),
        new SetSpec("Sinh mộc",1,2,1),
        new SetSpec("Tinh chiến",3,1,3)
    };
    static Bonus worn(Main.Player p){
        int mask=0;
        for(var g:p.gear){
            var e=EquipmentCatalog.get(g.type());
            if(g.worn()&&e!=null&&e.tier()==3&&e.race()==p.race&&e.eligible(p))mask|=1<<(e.slot()-2);
        }
        int n=Integer.bitCount(mask);var s=SPECS[p.race];
        return new Bonus(n,n>=3?s.attack():0,n>=2?s.defense():0,n>=5?s.critical():0);
    }
    static String json(Main.Player p){
        var b=worn(p);var s=SPECS[p.race];
        return "{\"name\":\""+s.name()+"\",\"pieces\":"+b.pieces()+",\"attack\":"+b.attack()+",\"defense\":"+b.defense()+",\"critical\":"+b.critical()+",\"attackAt3\":"+s.attack()+",\"defenseAt2\":"+s.defense()+",\"criticalAt5\":"+s.critical()+"}";
    }
    private EquipmentSets(){}
}
