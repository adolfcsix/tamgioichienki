/** Server-authoritative self support; trial values, not imported NRO balance. */
final class SupportSkills {
    static final int HEAL=5, SHIELD=6, REGEN=7;
    record Spec(int id,int race,String name,int ki,long cooldown,int hp,int restoreKi) {}
    private static final Spec[] SPECS={new Spec(HEAL,0,"Hồi sinh lực",20,15000,35,0),new Spec(SHIELD,0,"Hộ quang",20,30000,0,0),new Spec(REGEN,1,"Tái tạo năng lượng",10,20000,24,25)};
    static final int SHIELD_CAP=25;
    static final long SHIELD_DURATION=6000;
    record Cooldowns(long heal,long shield,long regen) {
        Cooldowns {if(heal<0||shield<0||regen<0)throw new IllegalArgumentException("Negative support cooldown");}
        long ready(int id){return switch(id){case HEAL->heal;case SHIELD->shield;case REGEN->regen;default->throw new IllegalArgumentException("Invalid support id");};}
        Cooldowns update(int id,long at){return switch(id){case HEAL->new Cooldowns(at,shield,regen);case SHIELD->new Cooldowns(heal,at,regen);case REGEN->new Cooldowns(heal,shield,at);default->throw new IllegalArgumentException("Invalid support id");};}
    }
    static Cooldowns initial(){return new Cooldowns(0,0,0);}
    static Spec spec(int id){for(var s:SPECS)if(s.id()==id)return s;return null;}
    static boolean unlocked(Main.Player p,Spec s){return p.race==s.race()&&p.quest>=2&&p.signatureRank>=1;}
    static int rank(Main.Player p,int id){return p.skillLedger.rank(id);}
    static int trainCost(int rank){return 20*rank;}
    static int trainPower(int rank){return 40*rank;}
    static String train(Main.Player p,int id,int expected){
        Spec s=spec(id);if(s==null||s.race()!=p.race)return "SUPPORT_INVALID";
        if(!SpecialistNpc.skillNear(p))return "NEAR_NPC";
        if(!unlocked(p,s))return "SUPPORT_LOCKED";
        int rank=rank(p,id);if(rank!=expected)return "SUPPORT_STALE";
        if(rank>=SkillLedger.MAX_RANK)return "SKILL_MAX";
        if(p.power<trainPower(rank))return "SKILL_POWER_LOW";
        if(p.potential<trainCost(rank))return "TRAIN_LOW";
        p.potential-=trainCost(rank);p.skillLedger=p.skillLedger.upgrade(id);return "SUPPORT_UPGRADED";
    }
    static Spec effective(Main.Player p,Spec s){int extra=rank(p,s.id())-1;return new Spec(s.id(),s.race(),s.name(),s.ki(),s.cooldown(),s.hp()==0?0:s.hp()+5*extra,s.restoreKi()==0?0:s.restoreKi()+3*extra);}
    static boolean shieldActive(Main.Player p,long now){return p.hp>0&&Transformation.combatMap(p)&&p.shieldUntil>now&&p.shieldRemaining>0;}
    static void cancel(Main.Player p){p.shieldUntil=0;p.shieldRemaining=0;}
    static String cast(Main.Player p,int id,long now){
        Spec s=spec(id);
        if(s==null||s.race()!=p.race)return "SUPPORT_INVALID";
        if(p.hp<=0||!Transformation.combatMap(p))return "SUPPORT_AREA";
        if(!unlocked(p,s))return "SUPPORT_LOCKED";
        s=effective(p,s);
        if(p.combo!=null)return "COMBO_BUSY";
        if(now-p.lastAttack<Main.ATTACK_MS||now<p.supportReady.ready(id))return "SUPPORT_COOLDOWN";
        if(p.ki<s.ki())return "SUPPORT_LOW_KI";
        if(id==HEAL&&p.hp==StatTraining.maxHp(p)||id==REGEN&&p.hp==StatTraining.maxHp(p)&&p.ki==StatTraining.maxKi(p))return "SUPPORT_UNCHANGED";
        p.ki-=s.ki();p.hp=Math.min(StatTraining.maxHp(p),p.hp+s.hp());p.ki=Math.min(StatTraining.maxKi(p),p.ki+s.restoreKi());
        if(id==SHIELD){p.shieldUntil=now+SHIELD_DURATION;p.shieldRemaining=SHIELD_CAP+5*(rank(p,id)-1);}
        p.supportReady=p.supportReady.update(id,now+s.cooldown());p.lastAttack=now;
        return "SUPPORT_OK";
    }
    static int mitigate(Main.Player p,int damage,long now){
        if(!shieldActive(p,now)){cancel(p);return damage;}
        int absorbed=Math.min(p.shieldRemaining,damage/2);p.shieldRemaining-=absorbed;
        if(p.shieldRemaining==0)cancel(p);
        return damage-absorbed;
    }
    static String json(Main.Player p,long now){return appendJson(new StringBuilder(),p,now).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p,long now){
        b.append("{\"shieldMs\":").append(shieldActive(p,now)?p.shieldUntil-now:0).append(",\"shieldRemaining\":").append(shieldActive(p,now)?p.shieldRemaining:0).append(",\"skills\":[");boolean comma=false;
        for(var base:SPECS)if(base.race()==p.race){var s=effective(p,base);if(comma)b.append(',');comma=true;b.append("{\"id\":").append(s.id()).append(",\"name\":\"").append(s.name()).append("\",\"ki\":").append(s.ki()).append(",\"heal\":").append(s.hp()).append(",\"restoreKi\":").append(s.restoreKi()).append(",\"rank\":").append(unlocked(p,s)?rank(p,s.id()):0).append(",\"maxRank\":").append(SkillLedger.MAX_RANK).append(",\"trainCost\":").append(trainCost(rank(p,s.id()))).append(",\"trainPower\":").append(trainPower(rank(p,s.id()))).append(",\"trainNear\":").append(SpecialistNpc.skillNear(p)).append(",\"unlocked\":").append(unlocked(p,s)).append(",\"availableArea\":").append(Transformation.combatMap(p)).append(",\"readyMs\":").append(Math.max(0,p.supportReady.ready(s.id())-now)).append('}');}
        return b.append("]}");
    }
    private SupportSkills(){}
}
