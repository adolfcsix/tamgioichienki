/** One chosen field contract per character per Vietnam calendar day. Authoritative events only. */
final class FieldContracts {
    static final int GOLD=6, POTENTIAL=3;
    enum Kind {
        NONE(0), HUNT(2), GATHER(3), CRAFT(1), COMPANION(2);
        final int target;
        Kind(int target){this.target=target;}
    }
    record State(long day,Kind kind,int progress,boolean claimed){
        State {
            if(day<0||kind==null||progress<0||progress>kind.target||
                (kind==Kind.NONE&&(progress!=0||claimed))||(day==0&&kind!=Kind.NONE)||
                (claimed&&progress!=kind.target))throw new IllegalArgumentException("Invalid field contract");
        }
    }
    static State initial(){return new State(0,Kind.NONE,0,false);}
    static State current(State s,long now){long day=ExtraQuests.day(now);return day>s.day()?new State(day,Kind.NONE,0,false):s;}
    static String encode(State s){return s.day()+","+s.kind().ordinal()+","+s.progress()+","+(s.claimed()?1:0);}
    static State decode(String raw){
        if(raw==null||!raw.matches("[0-9]{1,19},[0-4],[0-3],[01]"))throw new IllegalArgumentException("Invalid contract encoding");
        var a=raw.split(",");return new State(Long.parseLong(a[0]),Kind.values()[Integer.parseInt(a[1])],Integer.parseInt(a[2]),a[3].equals("1"));
    }
    static boolean unlocked(Main.Player p){return DeepRegions.unlocked(p);}
    static String interact(Main.Player p,String action,long expectedDay,int kind,long now){
        if(!unlocked(p))return "CONTRACT_LOCKED";
        if(!FieldServices.near(p)||Dungeon.inside(p))return "CONTRACT_FAR";
        State s=current(p.extra.contract(),now);
        if(s.day()!=expectedDay||s.day()!=ExtraQuests.day(now))return "CONTRACT_STALE";
        if(kind<1||kind>=Kind.values().length)return "CONTRACT_INVALID";
        Kind k=Kind.values()[kind];
        if(s.claimed())return "CONTRACT_DONE";
        if(action.equals("ACCEPT")){
            if(s.kind()!=Kind.NONE)return "CONTRACT_ACTIVE";
            if(k==Kind.COMPANION&&p.petMode==Companion.NONE)return "CONTRACT_PET_REQUIRED";
            p.extra=p.extra.withContract(new State(s.day(),k,0,false));return "CONTRACT_ACCEPTED";
        }
        if(!action.equals("CLAIM"))return "CONTRACT_INVALID";
        if(s.kind()!=k||s.progress()!=k.target)return "CONTRACT_INCOMPLETE";
        if(p.gold>Integer.MAX_VALUE-GOLD||p.potential>Integer.MAX_VALUE-POTENTIAL)return "REWARD_LIMIT";
        p.extra=p.extra.withContract(new State(s.day(),k,s.progress(),true));p.gold+=GOLD;p.potential+=POTENTIAL;Achievements.credit(p,Achievements.Event.CONTRACT);
        return "CONTRACT_REWARDED";
    }
    private static void credit(Main.Player p,Kind k,long now){
        State s=current(p.extra.contract(),now);
        if(unlocked(p)&&s.day()==ExtraQuests.day(now)&&!s.claimed()&&s.kind()==k&&s.progress()<k.target)
            p.extra=p.extra.withContract(new State(s.day(),k,s.progress()+1,false));
    }
    static void killed(Main.Player p,Main.Mob m,int skill,long now){
        if(p.map!=DeepRegions.map(p.race)||m.map!=p.map||m.boss||m.ecology==null||Dungeon.inside(p))return;
        if(m.ecology.role()==2)credit(p,Kind.HUNT,now);
        if(skill==-1||skill==-2)credit(p,Kind.COMPANION,now);
    }
    static void gathered(Main.Player p,int id,long now){
        if(p.map==DeepRegions.map(p.race)&&DeepMaterials.valid(id)&&DeepMaterials.race(id)==p.race&&!Dungeon.inside(p))credit(p,Kind.GATHER,now);
    }
    static void crafted(Main.Player p,String recipe,long now){if(recipe.equals("STONE")&&FieldServices.near(p))credit(p,Kind.CRAFT,now);}
    static String goal(Main.Player p,Kind k){return switch(k){
        case NONE->"Chọn một hợp đồng tại trạm tiếp tế.";
        case HUNT->"Hạ 2 "+DeepRegions.region(DeepRegions.map(p.race)).species().get(3)+" tại vùng chuyên sâu.";
        case GATHER->"Nhặt 3 nguyên liệu vùng chuyên sâu của chủng tộc.";
        case CRAFT->"Chế tạo 1 công thức đá rèn (STONE) tại trạm tiếp tế.";
        case COMPANION->"Đệ tử kết liễu 2 quái thường hoặc tinh anh vùng chuyên sâu.";
    };}
    static String json(Main.Player p,long now){
        State s=current(p.extra.contract(),now);StringBuilder b=new StringBuilder("{\"day\":").append(s.day()).append(",\"kind\":").append(s.kind().ordinal()).append(",\"progress\":").append(s.progress()).append(",\"target\":").append(s.kind().target).append(",\"claimed\":").append(s.claimed()).append(",\"unlocked\":").append(unlocked(p)).append(",\"near\":").append(FieldServices.near(p)&&!Dungeon.inside(p)).append(",\"available\":").append(s.day()==ExtraQuests.day(now)).append(",\"hasCompanion\":").append(p.petMode!=Companion.NONE).append(",\"gold\":").append(GOLD).append(",\"potential\":").append(POTENTIAL).append(",\"options\":[");
        for(int i=1;i<Kind.values().length;i++){if(i>1)b.append(',');b.append('"').append(goal(p,Kind.values()[i])).append('"');}
        return b.append("]}").toString();
    }
    private FieldContracts(){}
}
