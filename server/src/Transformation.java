/** Timed owner-only combat forms. Only cooldown and spent KI are durable. */
final class Transformation {
    static final int COST=30, BONUS=6, AWAKEN_POWER=240, AWAKEN_RANK=2;
    static final long DURATION=12000, COOLDOWN=45000;
    record Form(int tier,String name,int ki,int attack,int defense,long duration,long cooldown){}
    static final Form BASIC=new Form(1,"Biến thân",COST,BONUS,0,DURATION,COOLDOWN);
    static final Form[] AWAKENED={new Form(2,"Võ Tâm Thức Tỉnh",45,12,0,18000,60000),new Form(2,"Mộc Linh Thức Tỉnh",40,9,3,20000,60000),new Form(2,"Tinh Hạch Thức Tỉnh",50,14,0,14000,65000)};
    static boolean combatMap(Main.Player p){return Dungeon.inside(p)||p.map==WorldRegions.combatMap(p.race)||p.map==WorldRegions.advancedMap(p.race)||p.map==WorldRegions.frontierMap(p.race)||p.map==DeepRegions.map(p.race)&&DeepRegions.unlocked(p);}
    static boolean active(Main.Player p,long now){return p.hp>0 && p.transformUntil>now && combatMap(p);}
    static Form spec(int race,int tier){return switch(tier){case 1->BASIC;case 2->AWAKENED[race];default->throw new IllegalArgumentException("Invalid form tier");};}
    static int tier(Main.Player p,long now){return active(p,now)?p.transformTier:0;}
    static int bonus(Main.Player p,long now){return active(p,now)?spec(p.race,p.transformTier).attack():0;}
    static int defense(Main.Player p,long now){return active(p,now)?spec(p.race,p.transformTier).defense():0;}
    static void cancel(Main.Player p){p.transformUntil=0;p.transformTier=1;}
    static boolean unlocked(Main.Player p,int tier){return p.quest>=5&&p.signatureRank>=1&&(tier==1||p.power>=AWAKEN_POWER&&p.signatureRank>=AWAKEN_RANK);}
    static boolean available(Main.Player p,long now){return p.hp>0&&combatMap(p)&&!Fusion.active(p,now)&&!active(p,now)&&!AuxiliarySkills.active(p,now)&&p.combo==null&&p.offensiveCast==null&&now>=p.transformReadyAt;}
    static String start(Main.Player p,long now){return start(p,1,now);}
    static String start(Main.Player p,int tier,long now){
        if(tier!=1&&tier!=2)return "TRANSFORM_INVALID";
        if(p.hp<=0 || !combatMap(p) || !unlocked(p,tier))return tier==2?"AWAKEN_LOCKED":"TRANSFORM_LOCKED";
        if(Fusion.active(p,now))return "FORM_ACTIVE";
        if(active(p,now))return "TRANSFORM_ACTIVE";
        if(AuxiliarySkills.active(p,now))return "FORM_ACTIVE";
        if(p.combo!=null||p.offensiveCast!=null)return "COMBO_BUSY";
        if(now<p.transformReadyAt)return "TRANSFORM_COOLDOWN";
        Form form=spec(p.race,tier);
        if(p.ki<form.ki())return tier==2?"AWAKEN_LOW_KI":"TRANSFORM_LOW_KI";
        p.ki-=form.ki();p.transformTier=tier;p.transformUntil=now+form.duration();p.transformReadyAt=now+form.cooldown();
        return tier==2?"AWAKEN_OK":"TRANSFORM_OK";
    }
    static String json(Main.Player p,long now){Form f=spec(p.race,2);return "{\"tier\":"+tier(p,now)+",\"defense\":"+defense(p,now)+",\"available\":"+available(p,now)+",\"basicUnlocked\":"+unlocked(p,1)+",\"awakenUnlocked\":"+unlocked(p,2)+",\"awakenName\":\""+f.name()+"\",\"awakenKi\":"+f.ki()+",\"awakenAttack\":"+f.attack()+",\"awakenDefense\":"+f.defense()+",\"awakenDurationMs\":"+f.duration()+",\"awakenCooldownMs\":"+f.cooldown()+",\"powerRequired\":"+AWAKEN_POWER+",\"rankRequired\":"+AWAKEN_RANK+"}";}
    private Transformation(){}
}
