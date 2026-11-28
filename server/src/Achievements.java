/** Durable, cosmetic-only achievement ledger. Only confirmed server events add progress. */
final class Achievements {
    enum Event { KILL, PET_KILL, CRAFT, FORGE, BOSS, DUNGEON, CONTRACT }
    static final int[] CAPS={100,30,20,20,10,10,14};
    record State(int kills,int petKills,int crafts,int forges,int bosses,int dungeons,int contracts,int title){
        State {
            int[] a={kills,petKills,crafts,forges,bosses,dungeons,contracts};
            for(int i=0;i<a.length;i++)if(a[i]<0||a[i]>CAPS[i])throw new IllegalArgumentException("Invalid achievement counter");
            if(title<0||title>18)throw new IllegalArgumentException("Invalid title ID");
        }
        int[] counts(){return new int[]{kills,petKills,crafts,forges,bosses,dungeons,contracts};}
    }
    record Milestone(int id,String category,String name,int progress,int target,int points){boolean done(){return progress>=target;}}
    static State initial(){return new State(0,0,0,0,0,0,0,0);}
    static String encode(State s){return s.kills()+","+s.petKills()+","+s.crafts()+","+s.forges()+","+s.bosses()+","+s.dungeons()+","+s.contracts()+","+s.title();}
    static State decode(String raw){
        if(raw==null||!raw.matches("[0-9]{1,3}(,[0-9]{1,3}){7}"))throw new IllegalArgumentException("Invalid achievement encoding");
        int[] a=java.util.Arrays.stream(raw.split(",")).mapToInt(Integer::parseInt).toArray();return new State(a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7]);
    }
    static void credit(Main.Player p,Event event){
        State s=p.achievements;int[] a=s.counts();int i=event.ordinal();a[i]=Math.min(CAPS[i],a[i]+1);
        p.achievements=new State(a[0],a[1],a[2],a[3],a[4],a[5],a[6],s.title());
    }
    static Milestone m(int id,String cat,String name,int progress,int target,int points){return new Milestone(id,cat,name,Math.min(progress,target),target,points);}
    static java.util.List<Milestone> catalog(Main.Player p){
        State s=p.achievements;String[] racial={"Võ Tâm","Mộc Linh","Tinh Hạch"};String r=racial[p.race];
        return java.util.List.of(
            m(1,"Hành trình","Tân tinh "+r,p.quest,5,10),
            m(2,"Hành trình","Truyền nhân "+r,p.story.chapter(),7,30),
            m(3,"Hành trình","Ấn chứng "+r,p.storyTrials,7,50),
            m(4,"Tu luyện","Khí lực tinh tiến",p.power,160,10),
            m(5,"Tu luyện","Bậc thầy chiêu thức",p.signatureRank,5,30),
            m(6,"Tu luyện","Võ đạo viên mãn",p.attackLevel,20,30),
            m(7,"Đệ tử","Sư phụ tận tâm",p.petMode==Companion.NONE?0:CompanionCombat.level(p.pet),8,20),
            m(8,"Đệ tử","Truyền thừa viên mãn",p.petMode==Companion.NONE?0:CompanionCombat.level(p.pet),10,30),
            m(9,"Chiến đấu","Thợ săn tập sự",s.kills(),20,10),
            m(10,"Chiến đấu","Bách chiến",s.kills(),100,30),
            m(11,"Đệ tử","Song hành chiến đấu",s.petKills(),30,20),
            m(12,"Chế tạo","Nghệ nhân đá rèn",s.crafts(),5,10),
            m(13,"Chế tạo","Thợ chế tác kỳ tài",s.crafts(),20,30),
            m(14,"Cường hóa","Bậc thầy lò rèn",s.forges(),20,30),
            m(15,"Boss","Khắc tinh cổ thú",s.bosses(),10,30),
            m(16,"Phó bản","Đồng minh Hòa Ước",s.dungeons(),10,30),
            m(17,"Danh vọng","Người giữ vùng",s.contracts(),7,20),
            m(18,"Danh vọng","Hộ quốc "+r,s.contracts(),14,40));
    }
    static String select(Main.Player p,int id){
        if(id<0||id>18)return "TITLE_INVALID";
        if(id!=0&&!catalog(p).get(id-1).done())return "TITLE_LOCKED";
        State s=p.achievements;if(s.title()==id)return "TITLE_UNCHANGED";
        p.achievements=new State(s.kills(),s.petKills(),s.crafts(),s.forges(),s.bosses(),s.dungeons(),s.contracts(),id);return "TITLE_SELECTED";
    }
    // One immutable projection per live player. Key includes every input to catalog(); no time-dependent fields.
    record ProjectionKey(int race,int quest,int chapter,int trials,int power,int signature,int attack,int petLevel,State state){}
    record Projection(ProjectionKey key,int selected,String title,String json){}
    static Projection projection(Main.Player p){
        var key=new ProjectionKey(p.race,p.quest,p.story.chapter(),p.storyTrials,p.power,p.signatureRank,p.attackLevel,p.petMode==Companion.NONE?0:CompanionCombat.level(p.pet),p.achievements);
        var cached=p.achievementProjection;if(cached!=null&&cached.key().equals(key))return cached;
        var list=catalog(p);int id=p.achievements.title();int selected=id>0&&list.get(id-1).done()?id:0;
        String title=selected==0?"":list.get(selected-1).name();int fame=list.stream().filter(Milestone::done).mapToInt(Milestone::points).sum();
        String rank=fame>=300?"Hộ quốc":fame>=180?"Tinh anh":fame>=80?"Hiệp sĩ":fame>=20?"Lữ khách":"Tân nhân";
        StringBuilder b=new StringBuilder("{\"fame\":").append(fame).append(",\"rank\":\"").append(rank).append("\",\"titleId\":").append(selected).append(",\"title\":\"").append(title).append("\",\"entries\":[");
        boolean comma=false;for(var m:list){if(comma)b.append(',');comma=true;b.append("{\"id\":").append(m.id()).append(",\"category\":\"").append(m.category()).append("\",\"name\":\"").append(m.name()).append("\",\"progress\":").append(m.progress()).append(",\"target\":").append(m.target()).append(",\"points\":").append(m.points()).append(",\"unlocked\":").append(m.done()).append('}');}
        return p.achievementProjection=new Projection(key,selected,title,b.append("]}").toString());
    }
    static int selected(Main.Player p){return projection(p).selected();}
    static String title(Main.Player p){return projection(p).title();}
    static String json(Main.Player p){return projection(p).json();}
    private Achievements(){}
}
