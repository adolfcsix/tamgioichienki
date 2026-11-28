/** One shared expedition, credited only from the existing boss payout eligibility. */
final class FrontierBossQuest {
    static final int GOLD=40,POTENTIAL=25;
    static boolean unlocked(Main.Player p){return WorldRegions.frontierUnlocked(p)&&p.frontierQuest.stage()==4;}
    static boolean active(Main.Player p){return unlocked(p)&&p.frontierQuest.bossStage()==1;}
    static boolean foreignMap(Main.Player p){return !Dungeon.inside(p)&&p.race!=0&&p.map==BossEncounter.MAP;}
    static boolean validVisit(Main.Player p){return foreignMap(p)&&unlocked(p)&&p.frontierQuest.bossStage()>=1&&p.zone==BossEncounter.ZONE;}
    static boolean canReturn(Main.Player p){return !Dungeon.inside(p)&&unlocked(p)&&p.frontierQuest.bossStage()>=1&&p.map==BossEncounter.MAP&&p.zone==BossEncounter.ZONE&&p.hp>0&&p.x<=80&&p.y>=Main.GROUND-60;}
    static void credit(Main.Player p){if(active(p))p.frontierQuest=p.frontierQuest.boss(2);}
    static String interact(Main.Player p,String action,int expected){
        if(!action.equals("ACCEPT")&&!action.equals("CLAIM")&&!action.equals("TRAVEL")&&!action.equals("RETURN"))return "BAD_COMMAND";
        if(action.equals("RETURN")){
            if(p.frontierQuest.bossStage()!=expected)return "FRONTIER_QUEST_STALE";
            if(!canReturn(p))return "NEAR_PORTAL";
            p.map=WorldRegions.frontierMap(p.race);p.x=FrontierEcology.GUIDE_X;p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;
            return "FRONTIER_BOSS_TRAVEL";
        }
        if(!FrontierEcology.guideNear(p))return "FRONTIER_QUEST_FAR";
        if(!unlocked(p))return "FRONTIER_BOSS_LOCKED";
        int stage=p.frontierQuest.bossStage();
        if(stage!=expected)return "FRONTIER_QUEST_STALE";
        if(action.equals("TRAVEL")){
            if(stage!=1&&stage!=2)return "FRONTIER_BOSS_LOCKED";
            p.map=BossEncounter.MAP;p.zone=BossEncounter.ZONE;p.x=70;p.y=Main.GROUND;p.dx=p.dy=0;p.jumping=false;p.vy=0;
            return "FRONTIER_BOSS_TRAVEL";
        }
        if(stage==3)return "FRONTIER_BOSS_DONE";
        if(action.equals("ACCEPT")){
            if(stage!=0)return "FRONTIER_BOSS_ACTIVE";
            p.frontierQuest=p.frontierQuest.boss(1);return "FRONTIER_BOSS_ACCEPTED";
        }
        if(stage!=2)return "FRONTIER_QUEST_INCOMPLETE";
        if(p.gold>Integer.MAX_VALUE-GOLD||p.potential>Integer.MAX_VALUE-POTENTIAL)return "REWARD_LIMIT";
        p.frontierQuest=p.frontierQuest.boss(3);p.gold+=GOLD;p.potential+=POTENTIAL;return "FRONTIER_BOSS_REWARDED";
    }
    static String json(Main.Player p){return "{\"stage\":"+p.frontierQuest.bossStage()+",\"unlocked\":"+unlocked(p)+",\"minDamage\":"+BossContribution.MIN_DAMAGE+",\"gold\":"+GOLD+",\"potential\":"+POTENTIAL+",\"visitor\":"+validVisit(p)+",\"returnNear\":"+canReturn(p)+"}";}
    private FrontierBossQuest(){}
}
