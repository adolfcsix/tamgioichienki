/** WORLD-02B: server-owned profiles for existing frontier spawns only.
 * Repeatable currency rewards are defined by CombatReward; loot remains unchanged.
 */
final class FrontierEcology {
    static final int GUIDE_X=160, GUIDE_RANGE=48;
    record Profile(int role,int hp,int damage,long respawn,int aggro,double speed,long windup,long interval,boolean climbs) {}
    private static final Profile SCOUT=new Profile(0,75,10,6000,38,1.7,350,1200,true);
    private static final Profile HUNTER=new Profile(1,85,11,6500,62,2.3,300,1100,true);
    private static final Profile GUARD=new Profile(2,105,13,8000,34,1.1,550,1550,false);
    private static final Profile ELITE=new Profile(3,120,14,12000,55,1.5,500,1500,true);
    private static final String[][] NAMES={
        {"Phong Dực","Liệp Dực","Nham Vệ","Phong Vương"},
        {"Lá Thiềm","Lâm Thiềm","Cổ Mộc Vệ","Mộc Linh Vương"},
        {"Tinh Nham","Tinh Liệp","Thạch Giáp","Tinh Thạch Vương"}};
    private static final String[] GUIDES={"Phong Hành","Mộc Dẫn","Tinh Hành"};
    private static final String[] HINTS={"Thợ săn áp sát nhanh — hãy né khi báo đòn.","Hộ vệ không leo tầng — hãy tận dụng bục.","Tinh anh đánh chậm nhưng mạnh — hãy lùi xa."};
    static Profile profile(int map,int id){
        if(DeepRegions.contains(map))return DeepRegions.profile(map,id);
        if(!WorldRegions.frontier(map))return null;
        return switch(id){case 1,3->SCOUT;case 2->HUNTER;case 4->GUARD;case 5->ELITE;default->null;};
    }
    static boolean guideNear(Main.Player p){return WorldRegions.frontier(p.map)&&p.map==WorldRegions.frontierMap(p.race)&&p.hp>0&&Math.hypot(p.x-GUIDE_X,p.y-Main.GROUND)<=GUIDE_RANGE;}
    static String json(Main.Player p){
        if(DeepRegions.contains(p.map))return DeepRegions.ecologyJson(p.map);
        if(!WorldRegions.frontier(p.map))return "{}";
        int race=WorldRegions.race(p.map);var b=new StringBuilder("{\"guide\":{\"name\":\"").append(GUIDES[race]).append("\",\"x\":").append(GUIDE_X).append(",\"near\":").append(guideNear(p)).append(",\"hint\":\"").append(HINTS[race]).append("\"},\"species\":{");
        for(int id=1;id<=5;id++){var f=profile(p.map,id);if(id>1)b.append(',');b.append('"').append(id).append("\":{\"role\":").append(f.role()).append(",\"name\":\"").append(NAMES[race][f.role()]).append("\"}");}
        return b.append("}}").toString();
    }
    private FrontierEcology(){}
}
