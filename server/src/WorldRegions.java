/** Public world routes and trial advanced-area balance. Existing map IDs remain stable. */
final class WorldRegions {
    static final int FIRST_ADVANCED=9;
    static final int FIRST_FRONTIER=12, MAP_COUNT=DeepRegions.FIRST+DeepRegions.COUNT;
    static final int REQUIRED_QUEST=5;
    static boolean frontier(int map){return map>=FIRST_FRONTIER&&map<NeutralHub.MAP;}
    static boolean firstAdvanced(int map){return map>=FIRST_ADVANCED&&map<FIRST_FRONTIER;}
    static int frontierMap(int race){return FIRST_FRONTIER+race;}
    static boolean frontierUnlocked(Main.Player p){return unlocked(p)&&p.regional.stage()==2;}
    static boolean advanced(int map){return firstAdvanced(map)||frontier(map)||DeepRegions.contains(map);}
    static int race(int map){return map==NeutralHub.MAP?-1:DeepRegions.contains(map)?map-DeepRegions.FIRST:frontier(map)?map-FIRST_FRONTIER:firstAdvanced(map)?map-FIRST_ADVANCED:PrivateHome.isHomeMap(map)?map-PrivateHome.FIRST_MAP:map/2;}
    static int advancedMap(int race){return FIRST_ADVANCED+race;}
    static int combatMap(int race){return race*2+1;}
    static boolean unlocked(Main.Player p){return p.quest>=REQUIRED_QUEST;}
    static int health(int map){return advanced(map)?75:45;}
    static int damage(int map){return advanced(map)?10:7;}
    static int power(int map){return advanced(map)?15:10;}
    static int potential(int map){return advanced(map)?8:5;}
    static int gold(int map){return advanced(map)?5:3;}
    static long respawn(int map){return advanced(map)?6000:4500;}
    /** One source of truth for the physical gates and the read-only world guide. */
    record Gate(int target,double arrivalX,String lock){}
    static Gate gate(Main.Player p,boolean right){
        if(PrivateHome.inside(p)||Dungeon.inside(p))return null;
        if(NeutralHub.inside(p))return right?new Gate(p.race*2,90,null):null;
        if(!right&&p.map==p.race*2)return new Gate(NeutralHub.MAP,120,NeutralHub.unlocked(p)?null:"HUB_LOCKED");
        if(!right){
            if(FrontierBossQuest.validVisit(p))return new Gate(frontierMap(p.race),FrontierEcology.GUIDE_X,null);
            if(p.map==combatMap(p.race))return new Gate(p.race*2,Main.WIDTH-90,null);
            if(p.map==advancedMap(p.race))return new Gate(combatMap(p.race),Main.WIDTH-90,null);
            if(p.map==frontierMap(p.race))return new Gate(advancedMap(p.race),Main.WIDTH-90,null);
            if(p.map==DeepRegions.map(p.race))return new Gate(frontierMap(p.race),Main.WIDTH-90,null);
        }else{
            if(p.map==p.race*2)return new Gate(combatMap(p.race),70,null);
            if(p.map==combatMap(p.race))return new Gate(advancedMap(p.race),70,unlocked(p)?null:"ADVANCED_LOCKED");
            if(p.map==advancedMap(p.race))return new Gate(frontierMap(p.race),90,frontierUnlocked(p)?null:"FRONTIER_LOCKED");
            if(p.map==frontierMap(p.race))return new Gate(DeepRegions.map(p.race),90,DeepRegions.unlocked(p)?null:"DEEP_LOCKED");
        }
        return null;
    }
    static boolean nearGate(Main.Player p,boolean right){return p.hp>0&&p.y>=Main.GROUND-60&&(right?p.x>=Main.WIDTH-80:p.x<=80);}
    /** No target map is accepted from the client. Both edges are unambiguous. */
    static String portal(Main.Player p){
        if(PrivateHome.inside(p))return "HOME_USE_DOOR";
        Gate edge=nearGate(p,false)?gate(p,false):nearGate(p,true)?gate(p,true):null;
        if(edge==null)return "NEAR_PORTAL";
        if(edge.lock()!=null)return edge.lock();
        if(edge.target()==NeutralHub.MAP){p.hubReturnZone=p.zone;p.zone=NeutralHub.ZONE;}
        else if(NeutralHub.inside(p))p.zone=p.hubReturnZone;
        p.map=edge.target();p.x=edge.arrivalX();p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;
        return null;
    }
}
