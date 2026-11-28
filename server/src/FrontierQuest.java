/** Two one-time frontier chapters and one independent collection quest per race. */
final class FrontierQuest {
    private static final String[][] TITLES={{"Dấu vết trên cao nguyên","Trấn giữ đường gió"},{"Dấu vết cổ mộc","Bảo vệ linh mạch"},{"Dấu vết tinh thạch","Ổn định hang sâu"}};
    private static final String[] LORE={"Phong Hành cần khảo sát đường gió.","Mộc Dẫn cần tìm nguồn nhiễu linh mạch.","Tinh Hành cần xác định nguồn dao động tinh thạch."};
    private static final String[] SAMPLES={"Lông Liệp Dực","Tinh chất Lâm Thiềm","Mảnh Tinh Liệp"};
    static final int SAMPLE_GOAL=3,SIDE_GOLD=12,SIDE_POTENTIAL=6;
    record State(int stage,int first,int second,int sideStage,int samples,int bossStage){
        State(int stage,int first,int second,int sideStage,int samples){this(stage,first,second,sideStage,samples,0);}
        State(int stage,int first,int second){this(stage,first,second,0,0);}
        State {if(stage<0||stage>4||first<0||first>2||second<0||second>1||(stage%2==0&&(first!=0||second!=0))||sideStage<0||sideStage>2||samples<0||samples>SAMPLE_GOAL||(sideStage==0&&samples!=0)||(sideStage==2&&samples!=SAMPLE_GOAL)||(stage<2&&sideStage!=0)||bossStage<0||bossStage>3||(stage<4&&bossStage!=0))throw new IllegalArgumentException("Invalid frontier quest");}
        boolean ready(){return stage%2==1&&first==2&&second==1;}
        boolean sideReady(){return sideStage==1&&samples==SAMPLE_GOAL;}
        State chapter(int next,int a,int b){return new State(next,a,b,sideStage,samples,bossStage);}
        State side(int next,int count){return new State(stage,first,second,next,count,bossStage);}
        State boss(int next){return new State(stage,first,second,sideStage,samples,next);}
    }
    static State initial(){return new State(0,0,0);}
    static State kill(State s,int race,int map,FrontierEcology.Profile profile){
        if(map!=WorldRegions.frontierMap(race)||profile==null)return s;
        int role=profile.role();
        if(s.stage()%2==1){int target=s.stage()==1?0:2;s=s.chapter(s.stage(),Math.min(2,s.first()+(role==target?1:0)),Math.min(1,s.second()+(role==target+1?1:0)));}
        if(s.sideStage()==1&&role==1)s=s.side(1,Math.min(SAMPLE_GOAL,s.samples()+1));
        return s;
    }
    static String interact(Main.Player p,boolean claim,int expected){
        if(!FrontierEcology.guideNear(p))return "FRONTIER_QUEST_FAR";
        if(!WorldRegions.frontierUnlocked(p))return "FRONTIER_LOCKED";
        var s=p.frontierQuest;
        if(expected!=s.stage())return "FRONTIER_QUEST_STALE";
        if(s.stage()==4)return "FRONTIER_QUEST_DONE";
        if(!claim){if(s.stage()%2==1)return "FRONTIER_QUEST_ACTIVE";p.frontierQuest=s.chapter(s.stage()+1,0,0);return "FRONTIER_QUEST_ACCEPTED";}
        if(!s.ready())return "FRONTIER_QUEST_INCOMPLETE";
        int gold=s.stage()==1?20:35, potential=s.stage()==1?12:20;
        if(p.gold>Integer.MAX_VALUE-gold||p.potential>Integer.MAX_VALUE-potential)return "REWARD_LIMIT";
        p.frontierQuest=s.chapter(s.stage()+1,0,0);p.gold+=gold;p.potential+=potential;return "FRONTIER_QUEST_REWARDED";
    }
    static String sideInteract(Main.Player p,boolean claim,int expected){
        if(!FrontierEcology.guideNear(p))return "FRONTIER_QUEST_FAR";
        var s=p.frontierQuest;
        if(!WorldRegions.frontierUnlocked(p)||s.stage()<2)return "FRONTIER_SIDE_LOCKED";
        if(expected!=s.sideStage())return "FRONTIER_QUEST_STALE";
        if(s.sideStage()==2)return "FRONTIER_SIDE_DONE";
        if(!claim){if(s.sideStage()==1)return "FRONTIER_SIDE_ACTIVE";p.frontierQuest=s.side(1,0);return "FRONTIER_SIDE_ACCEPTED";}
        if(!s.sideReady())return "FRONTIER_QUEST_INCOMPLETE";
        if(p.gold>Integer.MAX_VALUE-SIDE_GOLD||p.potential>Integer.MAX_VALUE-SIDE_POTENTIAL)return "REWARD_LIMIT";
        p.frontierQuest=s.side(2,SAMPLE_GOAL);p.gold+=SIDE_GOLD;p.potential+=SIDE_POTENTIAL;return "FRONTIER_SIDE_REWARDED";
    }
    static String dialogue(State s,int race){return switch(s.stage()){
        case 0->LORE[race];case 1->s.ready()?"Đã đủ dấu vết. Hãy báo cáo cho tôi.":"Hãy khảo sát trinh sát và thợ săn, rồi quay lại.";
        case 2->"Dấu vết đã rõ. Hãy đối mặt hộ vệ và tinh anh. Bạn cũng có thể thu thập mẫu.";
        case 3->s.ready()?"Khu vực đã yên ổn. Hãy quay lại nhận thưởng.":"Hãy thận trọng khi đối đầu hộ vệ và tinh anh.";
        default->s.bossStage()==3?"Ba vùng đã liên kết, cảm ơn bạn.":"Dấu vết của ba vùng cùng dẫn đến Hộ Vệ Cổ Thạch.";};}
    static String json(Main.Player p){var s=p.frontierQuest;int chapter=s.stage()<2?0:1;
        return "{\"stage\":"+s.stage()+",\"first\":"+s.first()+",\"second\":"+s.second()+",\"ready\":"+s.ready()+",\"unlocked\":"+WorldRegions.frontierUnlocked(p)+",\"title\":\""+TITLES[p.race][chapter]+"\",\"lore\":\""+dialogue(s,p.race)+"\",\"side\":{\"stage\":"+s.sideStage()+",\"samples\":"+s.samples()+",\"goal\":"+SAMPLE_GOAL+",\"ready\":"+s.sideReady()+",\"unlocked\":"+(WorldRegions.frontierUnlocked(p)&&s.stage()>=2)+",\"sample\":\""+SAMPLES[p.race]+"\",\"gold\":"+SIDE_GOLD+",\"potential\":"+SIDE_POTENTIAL+"},\"boss\":"+FrontierBossQuest.json(p)+"}";
    }
    private FrontierQuest(){}
}
