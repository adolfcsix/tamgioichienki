/** Read-only navigation projection; it grants no travel permission and records no visit history. */
final class WorldNavigation {
    static final int FOREIGN=0, LOCKED=1, OPEN=2, EXPEDITION=3;
    static boolean expeditionAvailable(Main.Player p){
        int stage=p.frontierQuest.bossStage();
        return FrontierBossQuest.unlocked(p)&&(stage==1||stage==2);
    }
    static int access(Main.Player p,int map){
        if(map<0||map>=WorldRegions.MAP_COUNT)return FOREIGN;
        if(map==NeutralHub.MAP)return NeutralHub.unlocked(p)?OPEN:LOCKED;
        if(PrivateHome.isHomeMap(map))return map==PrivateHome.FIRST_MAP+p.race?OPEN:FOREIGN;
        if(WorldRegions.race(map)!=p.race){
            return map==BossEncounter.MAP&&(expeditionAvailable(p)||FrontierBossQuest.validVisit(p))?EXPEDITION:FOREIGN;
        }
        if(DeepRegions.contains(map))return DeepRegions.unlocked(p)?OPEN:LOCKED;
        if(WorldRegions.frontier(map))return WorldRegions.frontierUnlocked(p)?OPEN:LOCKED;
        if(WorldRegions.firstAdvanced(map))return WorldRegions.unlocked(p)?OPEN:LOCKED;
        return OPEN;
    }
    static String gateJson(Main.Player p,boolean right){
        var gate=WorldRegions.gate(p,right);
        if(gate==null)return "null";
        return "{\"map\":"+gate.target()+",\"locked\":"+(gate.lock()!=null)+",\"near\":"+WorldRegions.nearGate(p,right)+"}";
    }
    static String json(Main.Player p){return appendJson(new StringBuilder(),p).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p){
        b.append("{\"race\":").append(p.race).append(",\"access\":[");
        for(int map=0;map<WorldRegions.MAP_COUNT;map++){
            if(map!=0)b.append(',');b.append(access(p,map));
        }
        return b.append("],\"left\":").append(gateJson(p,false)).append(",\"right\":").append(gateJson(p,true))
            .append(",\"home\":").append(PrivateHome.FIRST_MAP+p.race)
            .append(",\"homeNear\":").append(p.hp>0&&PrivateHome.nearDoor(p))
            .append(",\"expedition\":").append(expeditionAvailable(p))
            .append(",\"expeditionNear\":").append(expeditionAvailable(p)&&FrontierEcology.guideNear(p))
            .append(",\"returnNear\":").append(FrontierBossQuest.canReturn(p)).append('}');
    }
    private WorldNavigation(){}
}
