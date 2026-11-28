import java.util.List;

/** Server-owned encounter definitions. Legacy expedition IDs and balance remain stable. */
final class BossEncounter {
    static final int MAP=9, ZONE=2, ID=6, X=180, HP=240;
    static final long RESPAWN_MS=60000;
    static final int POWER=40,POTENTIAL=20,GOLD=20;
    record Phase(int range,int damage,long windup,long interval,boolean area) {}
    record Profile(int map,int x,String name,String lore,int hp,long respawn,int aggro,int leash,
                   int power,int potential,int gold,List<Phase> phases) {
        int minimum(){return hp/10;}
    }
    private static final Profile OLD=new Profile(MAP,X,"Hộ Vệ Cổ Thạch","Hộ vệ viễn chinh",HP,RESPAWN_MS,80,96,POWER,POTENTIAL,GOLD,
        List.of(new Phase(52,16,700,1800,false),new Phase(76,22,550,1400,true)));
    private static final List<Profile> ALL=List.of(OLD,
        new Profile(16,1380,"Phong Bạo Long","Cổ thú giữ cửa gió tại cuối Hẻm Bão",420,120000,110,100,90,48,40,
            List.of(new Phase(66,22,650,1600,false),new Phase(90,27,800,1750,true),new Phase(100,32,650,1450,true))),
        new Profile(17,1380,"Cổ Mộc Thần","Linh thể bảo vệ mạch rễ cuối đầm",500,150000,100,80,100,55,45,
            List.of(new Phase(58,21,750,1800,false),new Phase(76,29,900,2000,true),new Phase(94,34,800,1700,true))),
        new Profile(18,1380,"Tinh Uyên Ma Giáp","Giáp thể trỗi dậy từ lõi mỏ tinh thể",400,135000,115,96,95,50,45,
            List.of(new Phase(72,25,700,1650,false),new Phase(85,34,600,1500,false),new Phase(98,40,850,1800,true))));
    static List<Profile> profiles(){return ALL;}
    static Profile profile(int map,int id){if(id!=ID)return null;for(var p:ALL)if(p.map()==map)return p;return null;}
    static Profile profile(Main.Mob m){return m.bossProfile;}
    static boolean isBoss(int map,int id){return profile(map,id)!=null;}
    static int phase(Main.Mob m){if(profile(m).phases().size()==2)return m.hp>m.maxHp/2?1:2;return (long)m.hp*100>m.maxHp*65L?1:(long)m.hp*100>m.maxHp*30L?2:3;}
    static Phase current(Main.Mob m){return profile(m).phases().get(phase(m)-1);}
    static int range(Main.Mob m){return current(m).range();}
    static int damage(Main.Mob m){return current(m).damage();}
    static long windup(Main.Mob m){return current(m).windup();}
    static long interval(Main.Mob m){return current(m).interval();}
    static boolean area(Main.Mob m){return current(m).area();}
    static int minimum(Main.Mob m){return profile(m).minimum();}
    static int maxRange(Main.Mob m){return profile(m).phases().stream().mapToInt(Phase::range).max().orElseThrow();}
    static boolean expedition(Main.Mob m){return m.bossProfile==OLD;}
    private BossEncounter(){}
}
