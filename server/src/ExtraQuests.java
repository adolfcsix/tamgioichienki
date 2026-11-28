import java.time.Instant;
import java.time.ZoneId;

/** Independent optional quest progress. Only authoritative gameplay events advance it. */
final class ExtraQuests {
    static final int SIDE_TARGET=3, DAILY_TARGET=3;
    static final int SIDE_GOLD=8, SIDE_POTENTIAL=4, DAILY_GOLD=12, DAILY_POTENTIAL=6;
    static final ZoneId ZONE=ZoneId.of("Asia/Ho_Chi_Minh");
    // stage 0 available, 1 active (including ready), 2 claimed.
    record State(int sideStage,int harvested,long day,int dailyStage,int kills,FieldContracts.State contract) {
        State(int sideStage,int harvested,long day,int dailyStage,int kills){this(sideStage,harvested,day,dailyStage,kills,FieldContracts.initial());}
        State withContract(FieldContracts.State c){return new State(sideStage,harvested,day,dailyStage,kills,c);}
        State {
            if(contract==null||sideStage<0||sideStage>2||harvested<0||harvested>SIDE_TARGET||day<0||dailyStage<0||dailyStage>2||kills<0||kills>DAILY_TARGET
                ||(sideStage==0&&harvested!=0)||(sideStage==2&&harvested!=SIDE_TARGET)
                ||(dailyStage==0&&kills!=0)||(dailyStage==2&&kills!=DAILY_TARGET)||(day==0&&dailyStage!=0))throw new IllegalArgumentException("Invalid optional quest state");
        }
    }
    static State initial(){return new State(0,0,0,0,0);}
    static long day(long now){return Instant.ofEpochMilli(now).atZone(ZONE).toLocalDate().toEpochDay();}
    static State current(State s,long now){long today=day(now);return today>s.day()?new State(s.sideStage(),s.harvested(),today,0,0,s.contract()):s;}
    static State harvest(State s,int amount){return s.sideStage()==1&&amount>0?new State(1,Math.min(SIDE_TARGET,s.harvested()+amount),s.day(),s.dailyStage(),s.kills(),s.contract()):s;}
    static State kill(State s,long now){s=current(s,now);return s.dailyStage()==1&&s.day()==day(now)?new State(s.sideStage(),s.harvested(),s.day(),1,Math.min(DAILY_TARGET,s.kills()+1),s.contract()):s;}
    static String interact(Main.Player p,boolean daily,boolean claim,long expectedDay,long now){
        if(!QuestProgression.mentorNear(p))return "NEAR_NPC";
        if(p.quest<1)return "EXTRA_LOCKED";
        State s=current(p.extra,now);
        if(daily&&(expectedDay!=s.day()||day(now)!=s.day()))return "DAILY_STALE";
        int stage=daily?s.dailyStage():s.sideStage(), progress=daily?s.kills():s.harvested();
        if(!claim){
            if(stage!=0)return stage==2?"EXTRA_DONE":"EXTRA_ACTIVE";
            p.extra=daily?new State(s.sideStage(),s.harvested(),s.day(),1,0,s.contract()):new State(1,0,s.day(),s.dailyStage(),s.kills(),s.contract());
            return "EXTRA_ACCEPTED";
        }
        if(stage==2)return "EXTRA_DONE";
        if(stage!=1||progress<(daily?DAILY_TARGET:SIDE_TARGET))return "EXTRA_INCOMPLETE";
        int gold=daily?DAILY_GOLD:SIDE_GOLD,potential=daily?DAILY_POTENTIAL:SIDE_POTENTIAL;
        if(p.gold>Integer.MAX_VALUE-gold||p.potential>Integer.MAX_VALUE-potential)return "REWARD_LIMIT";
        p.extra=daily?new State(s.sideStage(),s.harvested(),s.day(),2,s.kills(),s.contract()):new State(2,s.harvested(),s.day(),s.dailyStage(),s.kills(),s.contract());
        p.gold+=gold;p.potential+=potential;return "EXTRA_REWARDED";
    }
    static String json(State s,long now){s=current(s,now);return "{\"sideStage\":"+s.sideStage()+",\"harvested\":"+s.harvested()+",\"day\":"+s.day()+",\"dailyStage\":"+s.dailyStage()+",\"kills\":"+s.kills()+",\"dailyAvailable\":"+(s.day()==day(now))+"}";}
}
