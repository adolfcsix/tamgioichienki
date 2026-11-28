/** Post-campaign expedition. Only confirmed server-side actions can advance stages.
 * All changes are made under Main.LOCK and persisted with their underlying action. */
final class StoryTrials {
    static final int TOTAL=7, GOLD=12, POTENTIAL=6, FINAL_GOLD=8, FINAL_POTENTIAL=4;
    private static final String[][] TITLES={
        {"Tiếp tế Hẻm Bão","Đá rèn Phong Nham","Thử thách đồng minh","Lời thề Võ Tâm","Rèn võ khí","Phong Bạo Long","Ấn chứng Võ Tâm"},
        {"Tiếp tế Đầm Linh Mộc","Đá rèn Cổ Mộc","Thử thách đồng minh","Lời thề Mộc Linh","Rèn linh giáp","Cổ Mộc Thần","Ấn chứng Mộc Linh"},
        {"Tiếp tế Mỏ Tinh Uyên","Đá rèn Tinh Thạch","Thử thách đồng minh","Lời thề Tinh Hạch","Rèn tinh khí","Tinh Uyên Ma Giáp","Ấn chứng Tinh Hạch"}};
    private static final String[][] LORE={
        {"Người giữ trạm cần lông và nanh để sửa tuyến vận tải.","Chế tạo đá rèn để tiếp tục bảo vệ đường núi.","Hãy cùng đồng đội vượt ba đợt thủ vệ Hòa Ước.","Sứ giả sẽ ghi nhận lời thề bảo vệ ba vùng.","Võ khí phải chịu được bão trước khi vào trận.","Cổ thú cuối Hẻm Bão cần được trấn áp.","Hãy mang chiến tích trở về sứ giả."},
        {"Người giữ trạm cần da và rễ để phục hồi lối đi.","Chế tạo đá rèn để củng cố trang bị bảo vệ linh mạch.","Hãy cùng đồng đội vượt ba đợt thủ vệ Hòa Ước.","Sứ giả sẽ ghi nhận lời thề gìn giữ sinh mệnh.","Củng cố trang bị trước khi bảo vệ linh mạch.","Hãy trấn áp linh thể cổ thụ cuối đầm.","Hãy mang chiến tích trở về sứ giả."},
        {"Người giữ trạm cần mảnh nham và nanh để sửa giàn khai thác.","Chế tạo đá rèn để bảo vệ đường vận chuyển tinh thạch.","Hãy cùng đồng đội vượt ba đợt thủ vệ Hòa Ước.","Sứ giả sẽ ghi nhận lời thề ổn định tinh hạch.","Rèn trang bị để chịu được năng lượng tinh thạch.","Hãy đánh bại giáp thể tại lõi mỏ.","Hãy mang chiến tích trở về sứ giả."}};
    static int validate(int stage,StoryCampaign.State story){
        if(stage<0||stage>TOTAL||stage>0&&story.chapter()!=StoryCampaign.TOTAL)throw new IllegalArgumentException("Invalid story trials stage");
        return stage;
    }
    static boolean unlocked(Main.Player p){return p.story.chapter()==StoryCampaign.TOTAL;}
    static int base(Main.Player p){return DeepMaterials.FIRST+p.race*4;}
    static boolean near(Main.Player p){return p.hp>0&&!Dungeon.inside(p)&&(p.storyTrials==0?FieldServices.near(p):(p.storyTrials==3||p.storyTrials==6)&&NeutralHub.guideNear(p));}
    static boolean ready(Main.Player p){return unlocked(p)&&switch(p.storyTrials){case 0->p.materials.count(base(p))>=2&&p.materials.count(base(p)+1)>=1;case 3,6->true;default->false;};}
    static String claim(Main.Player p,int expected){
        if(!unlocked(p))return "TRIAL_LOCKED";
        if(expected!=p.storyTrials)return "TRIAL_STALE";
        if(expected==TOTAL)return "TRIAL_DONE";
        if(expected!=0&&expected!=3&&expected!=6)return "TRIAL_ACTION_REQUIRED";
        if(!near(p))return "TRIAL_FAR";
        if(!ready(p))return "TRIAL_MATERIAL_LOW";
        if(expected==0){p.materials=p.materials.add(base(p),-2).add(base(p)+1,-1);p.storyTrials=1;return "TRIAL_DELIVERED";}
        int gold=expected==3?GOLD:FINAL_GOLD, potential=expected==3?POTENTIAL:FINAL_POTENTIAL;
        if(p.gold>Integer.MAX_VALUE-gold||p.potential>Integer.MAX_VALUE-potential)return "REWARD_LIMIT";
        p.gold+=gold;p.potential+=potential;p.storyTrials++;return expected==3?"TRIAL_REWARDED":"TRIAL_MASTER_REWARDED";
    }
    // Call only from successful craft and eligible dungeon payout, before persistence.
    static void crafted(Main.Player p,String recipe){if(unlocked(p)&&p.storyTrials==1&&recipe.equals("STONE"))p.storyTrials=2;}
    static void paidDungeon(Main.Player p){if(unlocked(p)&&p.storyTrials==2)p.storyTrials=3;}
    // A new successful refinement on currently worn equipment, at least +2.
    static void forged(Main.Player p,java.util.UUID id,int rank){
        if(unlocked(p)&&p.storyTrials==4&&rank>=2&&(id.equals(p.gloveItems.worn())||p.gear.stream().anyMatch(g->g.worn()&&g.id().equals(id))))p.storyTrials=5;
    }
    static boolean bossActive(Main.Player p){return unlocked(p)&&p.storyTrials==5;}
    static void paidBoss(Main.Player p,Main.Mob boss){
        if(bossActive(p)&&boss.map==DeepRegions.map(p.race)&&!BossEncounter.expedition(boss)&&boss.contribution.trialDamageOf(p)>=BossEncounter.minimum(boss))p.storyTrials=6;
    }
    static String json(Main.Player p){
        int stage=p.storyTrials,base=base(p);boolean done=stage==TOTAL;
        String title=done?"Hoàn thành hậu chính tuyến":TITLES[p.race][stage];
        String lore=done?"Ba vùng đã công nhận chiến tích của bạn.":LORE[p.race][stage];
        String goal=switch(stage){case 0->DeepMaterials.name(base)+" "+Math.min(2,p.materials.count(base))+"/2; "+DeepMaterials.name(base+1)+" "+Math.min(1,p.materials.count(base+1))+"/1. Nộp tại trạm tiếp tế.";case 1->"Chế tạo STONE (đá rèn) tại trạm, sau khi nộp nguyên liệu.";case 2->"Nhận thưởng một lượt phó bản Hòa Ước (thường hoặc khó).";case 3->"Gặp sứ giả ở Thành Hòa Ước để báo cáo.";case 4->"Cường hóa thành công một trang bị đang mặc lên +2 hoặc cao hơn tại thợ rèn.";case 5->"Hạ "+BossEncounter.profile(DeepRegions.map(p.race),BossEncounter.ID).name()+" ở khu 2; góp ít nhất "+BossEncounter.profile(DeepRegions.map(p.race),BossEncounter.ID).minimum()+" sát thương mới và đủ điều kiện nhận thưởng.";case 6->"Gặp sứ giả ở Thành Hòa Ước để nhận ấn chứng.";default->"Tiếp tục tu luyện và khám phá.";};
        return "{\"unlocked\":"+unlocked(p)+",\"stage\":"+stage+",\"total\":"+TOTAL+",\"title\":\""+title+"\",\"lore\":\""+lore+"\",\"goal\":\""+goal+"\",\"near\":"+near(p)+",\"ready\":"+ready(p)+",\"gold\":"+(stage==3?GOLD:stage==6?FINAL_GOLD:0)+",\"potential\":"+(stage==3?POTENTIAL:stage==6?FINAL_POTENTIAL:0)+"}";
    }
    private StoryTrials(){}
}
