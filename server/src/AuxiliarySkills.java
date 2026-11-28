/** Owner-scoped transient battle effects; only learning and absolute cooldowns persist. */
final class AuxiliarySkills {
    static final int BURST=12, SEED=13, POWER=100, COST=50, HP_COST=20, BONUS=8;
    static final long BURST_DURATION=8000, SEED_DURATION=7000, INTERVAL=1500;
    record Spec(int id,int race,String name,int ki,long cooldown){}
    static final Spec[] SPECS={new Spec(BURST,0,"Bộc lực",15,30000),new Spec(SEED,1,"Linh mầm",25,25000)};
    record Ledger(int learned,long burstReady,long seedReady){
        Ledger {if(learned<0||learned>3||burstReady<0||seedReady<0)throw new IllegalArgumentException("Invalid auxiliary ledger");}
        static Ledger initial(){return new Ledger(0,0,0);}
        boolean has(int id){return (learned&bit(id))!=0;}
        long ready(int id){return id==BURST?burstReady:seedReady;}
        Ledger learn(int id){return new Ledger(learned|bit(id),burstReady,seedReady);}
        Ledger spend(int id,long at){return id==BURST?new Ledger(learned,at,seedReady):new Ledger(learned,burstReady,at);}
    }
    static int bit(int id){return switch(id){case BURST->1;case SEED->2;default->throw new IllegalArgumentException("Invalid auxiliary id");};}
    static Spec spec(int id){for(var s:SPECS)if(s.id()==id)return s;return null;}
    record Seed(Main.Mob target,long life,int map,int zone,long until,long next,int remaining){
        boolean valid(Main.Player p,long now){return p.hp>0&&now<=until&&p.map==map&&p.zone==zone&&Transformation.combatMap(p)&&!target.boss&&target.hp>0&&target.respawn==life&&Main.mobs(p).contains(target)&&Math.hypot(p.x-target.x,p.y-target.y)<=160&&WorldTerrain.clearAttackPath(map,p.x,p.y,target.x,target.y);}
        Seed advance(long now){return new Seed(target,life,map,zone,until,now+INTERVAL,remaining-1);}
    }
    static boolean eligible(Main.Player p,Spec s){return p.race==s.race()&&p.quest>=2&&p.signatureRank>=1&&p.power>=POWER;}
    static boolean active(Main.Player p,long now){return p.hp>0&&p.burstUntil>now&&Transformation.combatMap(p);}
    static int bonus(Main.Player p,long now){return active(p,now)?BONUS:0;}
    static void cancel(Main.Player p){p.burstUntil=0;p.seed=null;}
    static String learn(Main.Player p,int id){var s=spec(id);if(s==null||p.race!=s.race())return "AUX_INVALID";if(!SpecialistNpc.skillNear(p))return "NEAR_NPC";if(!eligible(p,s))return "AUX_LOCKED";var l=p.skillLedger.aux();if(l.has(id))return "AUX_ALREADY";if(p.potential<COST)return "TRAIN_LOW";p.potential-=COST;p.skillLedger=p.skillLedger.withAux(l.learn(id));return "AUX_LEARNED";}
    static String cast(Main.Player p,int id,int target,long now){
        var s=spec(id);if(s==null||p.race!=s.race())return "AUX_INVALID";
        if(p.hp<=0||!Transformation.combatMap(p))return "SUPPORT_AREA";
        var l=p.skillLedger.aux();if(!eligible(p,s)||!l.has(id))return "AUX_LOCKED";
        if(p.combo!=null||p.offensiveCast!=null)return "COMBO_BUSY";
        if(now-p.lastAttack<Main.ATTACK_MS||now<l.ready(id))return "SKILL_COOLDOWN";
        if(p.ki<s.ki())return "SKILL_LOW_KI";
        if(id==BURST){if(target!=0)return "AUX_INVALID";if(active(p,now)||Transformation.active(p,now)||Fusion.active(p,now))return "FORM_ACTIVE";if(p.hp<=HP_COST)return "AUX_LOW_HP";p.hp-=HP_COST;p.burstUntil=now+BURST_DURATION;}
        else {if(p.seed!=null&&p.seed.valid(p,now))return "AUX_ACTIVE";var m=Main.mobs(p).stream().filter(a->a.id==target&&a.hp>0&&!a.boss).findFirst().orElse(null);if(m==null)return "CONTROL_TARGET";if(Math.hypot(m.x-p.x,m.y-p.y)>160)return "OUT_OF_RANGE";if(!WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y))return "ATTACK_BLOCKED";p.seed=new Seed(m,m.respawn,p.map,p.zone,now+SEED_DURATION,now+INTERVAL,4);}
        p.ki-=s.ki();p.lastAttack=now;p.skillLedger=p.skillLedger.withAux(l.spend(id,now+s.cooldown()));return "AUX_OK";
    }
    static void advance(Main.Player p,long now){if(!active(p,now))p.burstUntil=0;var s=p.seed;if(s==null)return;if(!s.valid(p,now)){p.seed=null;return;}if(now<s.next())return;p.seed=null;if(p.peer==null||p.peer.closed)return;
        // Temporary summon uses fixed damage and the ordinary authoritative PvE reward path.
        if(Main.hit(p,s.target(),1,9,0,now,0)&&!p.peer.closed&&s.remaining()>1&&s.target().hp>0&&now+INTERVAL<=s.until())p.seed=s.advance(now);
    }
    static String json(Main.Player p,long now){return appendJson(new StringBuilder(),p,now).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p,long now){b.append("{\"skills\":[");var l=p.skillLedger.aux();boolean comma=false;for(var s:SPECS)if(s.race()==p.race){if(comma)b.append(',');comma=true;b.append("{\"id\":").append(s.id()).append(",\"name\":\"").append(s.name()).append("\",\"ki\":").append(s.ki()).append(",\"learned\":").append(l.has(s.id())).append(",\"canLearn\":").append(eligible(p,s)&&SpecialistNpc.skillNear(p)&&p.potential>=COST&&!l.has(s.id())).append(",\"availableArea\":").append(Transformation.combatMap(p)).append(",\"readyMs\":").append(Math.max(0,l.ready(s.id())-now)).append('}');}var s=p.seed;boolean seed=s!=null&&s.valid(p,now);return b.append("],\"burstMs\":").append(active(p,now)?p.burstUntil-now:0).append(",\"burstBonus\":").append(bonus(p,now)).append(",\"seedMs\":").append(seed?Math.max(0,s.until()-now):0).append(",\"seedRemaining\":").append(seed?s.remaining():0).append('}');}
    private AuxiliarySkills(){}
}
