import java.util.List;

/** CONTENT-05A: late PvE routes, stable IDs, server-owned geometry and ecology. */
final class DeepRegions {
    static final int FIRST=16, COUNT=3, MIN_POWER=160;
    record Region(String name,String habitat,String hint,List<WorldTerrain.Platform> platforms,List<WorldTerrain.Solid> solids,List<Integer> spawns,List<String> species,List<FrontierEcology.Profile> profiles) {}
    private static FrontierEcology.Profile p(int role,int hp,int damage,long respawn,int aggro,double speed,long windup,long interval,boolean climbs){return new FrontierEcology.Profile(role,hp,damage,respawn,aggro,speed,windup,interval,climbs);}
    private static final List<Region> REGIONS=List.of(
        new Region("Hẻm Bão","Vách gió và bậc đá cao","Dực thú áp sát nhanh; dùng các bục để thoát tầm.",
            List.of(new WorldTerrain.Platform(220,350,224),new WorldTerrain.Platform(520,690,192),new WorldTerrain.Platform(1050,1190,216)),
            List.of(new WorldTerrain.Solid(400,480,120,160),new WorldTerrain.Solid(850,970,144,184)),
            List.of(320,560,800,1040,1260),List.of("Bão Dực","Phong Liệp","Bão Dực","Nham Trấn","Bão Vương"),
            List.of(p(0,100,12,7000,48,2.1,320,1150,true),p(1,118,14,8000,70,2.6,280,1050,true),p(0,100,12,7000,48,2.1,320,1150,true),p(2,145,16,10000,36,1.0,600,1700,false),p(3,190,19,16000,64,1.8,520,1500,true))),
        new Region("Đầm Linh Mộc","Rễ cổ thụ và bậc thấp","Hộ vệ rễ chậm nhưng bền; tránh đối đầu sát đất.",
            List.of(new WorldTerrain.Platform(200,330,232),new WorldTerrain.Platform(580,760,216),new WorldTerrain.Platform(1120,1300,192)),
            List.of(new WorldTerrain.Solid(420,560,152,192),new WorldTerrain.Solid(900,1030,112,152)),
            List.of(300,520,780,1020,1250),List.of("Đầm Thiềm","Mộc Liệp","Đầm Thiềm","Rễ Vệ","Linh Mộc Vương"),
            List.of(p(0,110,11,7500,40,1.5,380,1300,true),p(1,125,13,8500,58,2.0,350,1250,true),p(0,110,11,7500,40,1.5,380,1300,true),p(2,165,15,11000,34,.9,650,1800,false),p(3,210,17,17000,55,1.3,580,1650,true))),
        new Region("Mỏ Tinh Uyên","Tầng tinh thể và khe đá","Tinh giáp có đòn mạnh, thời gian báo đòn dài.",
            List.of(new WorldTerrain.Platform(180,300,216),new WorldTerrain.Platform(660,810,232),new WorldTerrain.Platform(1120,1280,200)),
            List.of(new WorldTerrain.Solid(360,490,112,144),new WorldTerrain.Solid(900,1060,152,192)),
            List.of(310,550,820,1060,1260),List.of("Uyên Nham","Tinh Sát","Uyên Nham","Hắc Tinh Vệ","Tinh Uyên Vương"),
            List.of(p(0,95,14,7000,42,1.8,360,1250,true),p(1,112,17,8000,64,2.2,330,1200,true),p(0,95,14,7000,42,1.8,360,1250,true),p(2,150,20,10500,35,1.0,680,1850,false),p(3,180,24,16500,60,1.5,650,1750,true)))
    );
    static boolean contains(int map){return map>=FIRST&&map<FIRST+COUNT;}
    static int map(int race){return FIRST+race;}
    static Region region(int map){return REGIONS.get(map-FIRST);}
    static boolean unlocked(Main.Player p){return WorldRegions.frontierUnlocked(p)&&p.frontierQuest.stage()==4&&p.power>=MIN_POWER;}
    static FrontierEcology.Profile profile(int map,int id){return id>=1&&id<=5?region(map).profiles().get(id-1):null;}
    static CombatReward.Amount reward(int role){return switch(role){case 0->new CombatReward.Amount(20,10,6);case 1->new CombatReward.Amount(24,12,8);case 2->new CombatReward.Amount(29,15,10);case 3->new CombatReward.Amount(38,20,14);default->throw new IllegalArgumentException("Unknown deep role");};}
    static String ecologyJson(int map){var r=region(map);var b=new StringBuilder("{\"habitat\":\"").append(r.habitat()).append("\",\"hint\":\"").append(r.hint()).append("\",\"species\":{");for(int i=0;i<5;i++){if(i>0)b.append(',');var t=DeepMobTactics.profile(map,i+1);var e=DeepMobEffects.profile(map,i+1);b.append('"').append(i+1).append("\":{\"role\":").append(r.profiles().get(i).role()).append(",\"name\":\"").append(r.species().get(i)).append("\",\"tactic\":\"").append(t.tactic()).append("\",\"range\":").append(t.range()).append(",\"passive\":").append(t.passive()).append(",\"slowMs\":").append(e.slowMs()).append(",\"drainKi\":").append(e.drainKi()).append(",\"stunPercent\":").append(e.stunPercent()).append('}');}return b.append("}}").toString();}
    private DeepRegions(){}
}
