/** One-time advanced-region quest. Only authoritative kills count. */
final class RegionalQuest {
    static final int NORMAL_TARGET=2, ELITE_TARGET=1, GOLD=25, POTENTIAL=15;
    record State(int stage,int normal,int elite) {
        State { if(stage<0||stage>2||normal<0||normal>NORMAL_TARGET||elite<0||elite>ELITE_TARGET||
            (stage==0&&(normal!=0||elite!=0))||(stage==2&&(normal!=NORMAL_TARGET||elite!=ELITE_TARGET))) throw new IllegalArgumentException("Invalid regional quest"); }
    }
    static State initial(){return new State(0,0,0);}
    static State kill(State s,int map,boolean elite){
        if(s.stage()!=1||!WorldRegions.advanced(map))return s;
        return new State(1,Math.min(NORMAL_TARGET,s.normal()+(elite?0:1)),Math.min(ELITE_TARGET,s.elite()+(elite?1:0)));
    }
    static String interact(Main.Player p,boolean claim){
        if(!QuestProgression.mentorNear(p))return "NEAR_NPC";
        if(!WorldRegions.unlocked(p))return "REGIONAL_LOCKED";
        State s=p.regional;
        if(s.stage()==2)return "REGIONAL_DONE";
        if(!claim){if(s.stage()!=0)return "REGIONAL_ACTIVE";p.regional=new State(1,0,0);return "REGIONAL_ACCEPTED";}
        if(s.stage()!=1||s.normal()!=NORMAL_TARGET||s.elite()!=ELITE_TARGET)return "REGIONAL_INCOMPLETE";
        if(p.gold>Integer.MAX_VALUE-GOLD||p.potential>Integer.MAX_VALUE-POTENTIAL)return "REWARD_LIMIT";
        p.regional=new State(2,s.normal(),s.elite());p.gold+=GOLD;p.potential+=POTENTIAL;return "REGIONAL_REWARDED";
    }
    static String json(State s){return "{\"stage\":"+s.stage()+",\"normal\":"+s.normal()+",\"elite\":"+s.elite()+"}";}
}
