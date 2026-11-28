/** Explicitly learned PvE control skills. Trial balance; no player targeting. */
final class ControlSkills {
    static final int STUN=8, BLINK=9, LEARN_COST=30, POWER=60, RANGE=120, DISTANCE=96;
    static final long STUN_MS=1200, IMMUNITY_MS=4000;
    record Spec(int id,String name,int ki,long cooldown){}
    static final Spec[] SPECS={new Spec(STUN,"Chói quang",18,18000),new Spec(BLINK,"Bước ảnh",12,10000)};
    record Ledger(int learned,long stunReady,long blinkReady){
        Ledger {if(learned<0||learned>3||stunReady<0||blinkReady<0)throw new IllegalArgumentException("Invalid control ledger");}
        static Ledger initial(){return new Ledger(0,0,0);}
        boolean has(int id){return (learned & bit(id))!=0;}
        long ready(int id){return id==STUN?stunReady:blinkReady;}
        Ledger learn(int id){return new Ledger(learned|bit(id),stunReady,blinkReady);}
        Ledger spend(int id,long at){return id==STUN?new Ledger(learned,at,blinkReady):new Ledger(learned,stunReady,at);}
    }
    static int bit(int id){return switch(id){case STUN->1;case BLINK->2;default->throw new IllegalArgumentException("Unknown control id");};}
    static Spec spec(int id){for(var s:SPECS)if(s.id()==id)return s;return null;}
    static boolean eligible(Main.Player p){return p.race==0&&p.quest>=2&&p.signatureRank>=1;}
    static String learn(Main.Player p,int id){
        if(spec(id)==null||p.race!=0)return "CONTROL_INVALID";
        if(!SpecialistNpc.skillNear(p))return "NEAR_NPC";
        if(!eligible(p))return "CONTROL_LOCKED";
        var l=p.skillLedger.control();if(l.has(id))return "CONTROL_ALREADY";
        if(p.power<POWER)return "SKILL_POWER_LOW";
        if(p.potential<LEARN_COST)return "TRAIN_LOW";
        p.potential-=LEARN_COST;p.skillLedger=p.skillLedger.withControl(l.learn(id));return "CONTROL_LEARNED";
    }
    static String cast(Main.Player p,int id,int arg,long now){
        var s=spec(id);if(s==null||p.race!=0)return "CONTROL_INVALID";
        if(p.hp<=0||!Transformation.combatMap(p))return "SUPPORT_AREA";
        var l=p.skillLedger.control();if(!eligible(p)||!l.has(id))return "CONTROL_LOCKED";
        if(p.combo!=null)return "COMBO_BUSY";
        if(now-p.lastAttack<Main.ATTACK_MS||now<l.ready(id))return "SUPPORT_COOLDOWN";
        if(p.ki<s.ki())return "SUPPORT_LOW_KI";
        if(id==STUN){
            Main.Mob m=Main.mobs(p).stream().filter(a->a.id==arg&&a.hp>0).findFirst().orElse(null);
            if(m==null)return "CONTROL_TARGET";
            if(m.boss||!m.brain.canStun(m,now))return "CONTROL_IMMUNE";
            if(Math.hypot(m.x-p.x,m.y-p.y)>RANGE)return "OUT_OF_RANGE";
            if(!WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y))return "ATTACK_BLOCKED";
            m.brain.stun(now,DeepMobEffects.stunDuration(m));m.brain.provoke(p);
        }else{
            if(arg!=1&&arg!=-1)return "CONTROL_INVALID";
            if(!WorldTerrain.grounded(p.map,p.x,p.y))return "CONTROL_GROUND";
            double destination=Math.max(18,Math.min(Main.WIDTH-18,p.x+arg*DISTANCE));
            if(Math.abs(destination-p.x)<1||WorldTerrain.horizontal(p.map,p.x,p.y,destination)!=destination||!WorldTerrain.grounded(p.map,destination,p.y))return "CONTROL_BLOCKED";
            p.x=destination;p.dx=p.dy=0;p.jumping=false;p.vy=0;
        }
        p.ki-=s.ki();p.lastAttack=now;p.skillLedger=p.skillLedger.withControl(l.spend(id,now+s.cooldown()));return "CONTROL_OK";
    }
    static String json(Main.Player p,long now){return appendJson(new StringBuilder(),p,now).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p,long now){
        b.append("{\"skills\":[");var l=p.skillLedger.control();boolean comma=false;
        if(p.race==0)for(var s:SPECS){if(comma)b.append(',');comma=true;b.append("{\"id\":").append(s.id()).append(",\"name\":\"").append(s.name()).append("\",\"ki\":").append(s.ki()).append(",\"learned\":").append(l.has(s.id())).append(",\"canLearn\":").append(eligible(p)&&SpecialistNpc.skillNear(p)&&p.power>=POWER&&p.potential>=LEARN_COST&&!l.has(s.id())).append(",\"availableArea\":").append(Transformation.combatMap(p)).append(",\"readyMs\":").append(Math.max(0,l.ready(s.id())-now)).append('}');}
        b.append("],\"stunned\":{");comma=false;for(var m:Main.mobs(p))if(m.hp>0&&m.brain.stunMs(now)>0){if(comma)b.append(',');comma=true;b.append('"').append(m.id).append("\":").append(m.brain.stunMs(now));}return b.append("}}");
    }
    private ControlSkills(){}
}
