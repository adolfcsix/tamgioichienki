/** One-time racial campaign built on existing durable quest milestones. */
final class StoryCampaign {
    static final int TOTAL=7, HUNT=5, GUARDS=2, ELITES=1;
    record State(int chapter,int guards,int elites){
        State {if(chapter<0||chapter>TOTAL||guards<0||guards>GUARDS||elites<0||elites>ELITES||chapter!=HUNT&&(guards!=0||elites!=0))throw new IllegalArgumentException("Invalid story state");}
    }
    record Chapter(String title,String lore,String goal,int gold,int potential){}
    private static final String[][] TITLES={
        {"Khởi đầu võ đạo","Người bạn đồng hành","Thử thách gió","Dấu chân Phong Hành","Lời thề ba vùng","Trấn giữ Hẻm Bão","Truyền nhân Võ Tâm"},
        {"Mầm sống linh mộc","Chăm sóc truyền nhân","Thử thách rừng sâu","Dấu chân Mộc Dẫn","Lời thề ba vùng","Bảo vệ Đầm Linh Mộc","Truyền nhân Mộc Linh"},
        {"Ánh sao đầu tiên","Cộng hưởng đồng hành","Thử thách tinh thạch","Dấu chân Tinh Hành","Lời thề ba vùng","Ổn định Mỏ Tinh Uyên","Truyền nhân Tinh Hạch"}};
    private static final String[][] LORE={
        {"Trưởng làng muốn bạn làm chủ võ thuật trước khi rời quê.","Sức mạnh đến từ sự tin tưởng giữa hai người.","Học cách đối đầu tinh anh để mở đường gió.","Theo chân Phong Hành tìm nguồn gió bất thường.","Dấu vết chỉ về Hộ Vệ Cổ Thạch.","Hộ vệ đá và Bão Vương đang đe dọa đường núi.","Hãy truyền lại tinh hoa võ đạo cho đệ tử."},
        {"Trưởng làng giao nhiệm vụ bảo vệ mầm sống quê nhà.","Nuôi dưỡng một đệ tử để gìn giữ linh mạch.","Tinh anh rừng sâu chặn lối về biên giới.","Theo Mộc Dẫn tìm nguồn nhiễu của cổ mộc.","Ba linh mạch cùng hướng về Hộ Vệ Cổ Thạch.","Rễ Vệ và Linh Mộc Vương làm mất cân bằng đầm lầy.","Hai nguồn sinh lực phải cùng trưởng thành."},
        {"Trưởng làng yêu cầu ổn định năng lượng tinh thạch.","Luyện cộng hưởng với một đệ tử.","Vượt tinh anh để tiến vào đường hang.","Theo Tinh Hành khảo sát dao động tinh thể.","Tín hiệu ba vùng hội tụ tại Hộ Vệ Cổ Thạch.","Hắc Tinh Vệ và Tinh Uyên Vương làm nhiễu mỏ sâu.","Hoàn thiện khả năng cộng hưởng Tinh Hạch."}};
    private static final int[] GOLD={0,8,0,0,0,20,12}, POTENTIAL={0,4,0,0,0,10,6};
    static State initial(){return new State(0,0,0);}
    static boolean near(Main.Player p){return p.hp>0&&!Dungeon.inside(p)&&QuestProgression.mentorNear(p);}
    static Chapter chapter(Main.Player p){int c=p.story.chapter();if(c==TOTAL)return new Chapter("Hoàn thành chính tuyến","Ba vùng đã có người kế thừa.","Tiếp tục tu luyện và khám phá thế giới.",0,0);
        String goal=switch(c){
            case 0->"Hoàn thành tân thủ ("+p.quest+"/5).";
            case 1->"Chiêu riêng cấp 1, tuyển đệ tử và đạt cấp 3 ("+(p.petMode==Companion.NONE?0:CompanionCombat.level(p.pet))+"/3).";
            case 2->"Nhận thưởng thử thách vùng nâng cao ("+p.regional.stage()+"/2).";
            case 3->"Hoàn thành hai chương biên giới ("+p.frontierQuest.stage()/2+"/2).";
            case 4->"Nhận thưởng viễn chinh Hộ Vệ Cổ Thạch ("+p.frontierQuest.bossStage()+"/3).";
            case HUNT->{var r=DeepRegions.region(DeepRegions.map(p.race));yield "Sức mạnh 160; "+r.species().get(3)+" "+p.story.guards()+"/2; "+r.species().get(4)+" "+p.story.elites()+"/1.";}
            case 6->"Sức mạnh "+Math.min(p.power,240)+"/240; chiêu "+Math.min(p.signatureRank,2)+"/2; đệ tử "+(p.petMode==Companion.NONE?0:CompanionCombat.level(p.pet))+"/8; vòng tay "+p.petTraining.bracer()+"/4; linh cầu "+p.petTraining.orb()+"/1.";
            default->throw new IllegalStateException();};
        return new Chapter(TITLES[p.race][c],LORE[p.race][c],goal,GOLD[c],POTENTIAL[c]);}
    static boolean ready(Main.Player p){return switch(p.story.chapter()){
        case 0->p.quest>=QuestProgression.MAX_STAGE;
        case 1->p.petMode!=Companion.NONE&&CompanionCombat.level(p.pet)>=3&&p.signatureRank>=1;
        case 2->p.regional.stage()==2;
        case 3->p.frontierQuest.stage()==4;
        case 4->p.frontierQuest.bossStage()==3;
        case HUNT->DeepRegions.unlocked(p)&&p.story.guards()==GUARDS&&p.story.elites()==ELITES;
        case 6->p.power>=Fusion.ADVANCED_POWER&&p.signatureRank>=Fusion.ADVANCED_RANK&&p.petMode!=Companion.NONE&&CompanionCombat.level(p.pet)>=Fusion.ADVANCED_LEVEL&&p.petTraining.bracer()>=4&&p.petTraining.orb()>=1;
        default->false;};}
    // Invoked only by Main.hit on a confirmed non-boss kill outside a dungeon.
    static void credit(Main.Player p,Main.Mob m){
        if(p.story.chapter()!=HUNT||p.hp<=0||Dungeon.inside(p)||m.boss||p.map!=DeepRegions.map(p.race)||m.map!=p.map||!DeepRegions.unlocked(p)||m.ecology==null)return;
        int role=m.ecology.role();p.story=new State(HUNT,Math.min(GUARDS,p.story.guards()+(role==2?1:0)),Math.min(ELITES,p.story.elites()+(role==3?1:0)));
    }
    static String claim(Main.Player p,int expected){
        if(!near(p))return "STORY_FAR";
        if(expected!=p.story.chapter())return "STORY_STALE";
        if(expected==TOTAL)return "STORY_DONE";
        if(!ready(p))return "STORY_INCOMPLETE";
        var c=chapter(p);if(p.gold>Integer.MAX_VALUE-c.gold()||p.potential>Integer.MAX_VALUE-c.potential())return "REWARD_LIMIT";
        p.gold+=c.gold();p.potential+=c.potential();p.story=new State(expected+1,0,0);return "STORY_REWARDED";
    }
    static String json(Main.Player p){var c=chapter(p);var s=p.story;return "{\"chapter\":"+s.chapter()+",\"total\":"+TOTAL+",\"guards\":"+s.guards()+",\"elites\":"+s.elites()+",\"title\":\""+c.title()+"\",\"lore\":\""+c.lore()+"\",\"goal\":\""+c.goal()+"\",\"gold\":"+c.gold()+",\"potential\":"+c.potential()+",\"ready\":"+ready(p)+",\"near\":"+near(p)+"}";}
    private StoryCampaign(){}
}
