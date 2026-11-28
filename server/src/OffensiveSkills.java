/** Server-owned charged and multi-hit PvE casts. Trial balance, no new rendering protocol. */
final class OffensiveSkills {
    static final int PIERCE=10, VOLLEY=11, POWER=80, COST=40;
    record Spec(int id,int race,String name,int ki,int range,int damage,int hits,long windup,long interval,long cooldown){}
    static final Spec[] SPECS={new Spec(PIERCE,1,"Xuyên linh",28,230,48,1,700,0,9000),new Spec(VOLLEY,2,"Tinh liên kích",32,190,54,3,300,250,10000)};
    record Ledger(int learned,long pierceReady,long volleyReady){
        Ledger {if(learned<0||learned>3||pierceReady<0||volleyReady<0)throw new IllegalArgumentException("Invalid offensive ledger");}
        static Ledger initial(){return new Ledger(0,0,0);}
        boolean has(int id){return (learned&bit(id))!=0;}
        long ready(int id){return id==PIERCE?pierceReady:volleyReady;}
        Ledger learn(int id){return new Ledger(learned|bit(id),pierceReady,volleyReady);}
        Ledger spend(int id,long at){return id==PIERCE?new Ledger(learned,at,volleyReady):new Ledger(learned,pierceReady,at);}
    }
    static int bit(int id){return switch(id){case PIERCE->1;case VOLLEY->2;default->throw new IllegalArgumentException("Unknown offensive skill");};}
    static Spec spec(int id){for(var s:SPECS)if(s.id()==id)return s;return null;}
    record Pending(Spec spec,Main.Mob target,long life,int map,int zone,double x,double y,int total,int index,long due){
        boolean valid(Main.Player p){return p.hp>0&&p.map==map&&p.zone==zone&&p.dx==0&&p.dy==0&&!p.jumping&&Math.hypot(p.x-x,p.y-y)<.01&&target.hp>0&&target.respawn==life&&Main.mobs(p).contains(target)&&Math.hypot(target.x-p.x,target.y-p.y)<=spec.range()&&WorldTerrain.clearAttackPath(map,p.x,p.y,target.x,target.y);}
        Pending next(long now){return new Pending(spec,target,life,map,zone,x,y,total,index+1,now+spec.interval());}
        int damage(){return total/spec.hits()+(index<=total%spec.hits()?1:0);}
    }
    static boolean eligible(Main.Player p,Spec s){return p.race==s.race()&&p.quest>=2&&p.signatureRank>=1&&p.power>=POWER;}
    static String learn(Main.Player p,int id){var s=spec(id);if(s==null||p.race!=s.race())return "OFFENSE_INVALID";if(!SpecialistNpc.skillNear(p))return "NEAR_NPC";if(!eligible(p,s))return "OFFENSE_LOCKED";var l=p.skillLedger.offense();if(l.has(id))return "OFFENSE_ALREADY";if(p.potential<COST)return "TRAIN_LOW";p.potential-=COST;p.skillLedger=p.skillLedger.withOffense(l.learn(id));return "OFFENSE_LEARNED";}
    static String begin(Main.Player p,int id,int target,long now){
        var s=spec(id);if(s==null||p.race!=s.race())return "OFFENSE_INVALID";
        if(p.hp<=0||!Transformation.combatMap(p))return "SUPPORT_AREA";
        var l=p.skillLedger.offense();if(!eligible(p,s)||!l.has(id))return "OFFENSE_LOCKED";
        if(p.combo!=null||p.offensiveCast!=null)return "COMBO_BUSY";
        if(now-p.lastAttack<Main.ATTACK_MS||now<l.ready(id))return "SKILL_COOLDOWN";
        if(p.ki<s.ki())return "SKILL_LOW_KI";
        if(p.dx!=0||p.dy!=0||p.jumping||!WorldTerrain.grounded(p.map,p.x,p.y))return "OFFENSE_STILL";
        var m=Main.mobs(p).stream().filter(a->a.id==target&&a.hp>0).findFirst().orElse(null);if(m==null)return "CONTROL_TARGET";
        if(Math.hypot(m.x-p.x,m.y-p.y)>s.range())return "OUT_OF_RANGE";
        if(!WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y))return "ATTACK_BLOCKED";
        int damage=s.damage()+p.attackLevel*2+Forge.attack(p)+Transformation.bonus(p,now)+Fusion.bonus(p,now);
        p.ki-=s.ki();p.lastAttack=now;p.skillLedger=p.skillLedger.withOffense(l.spend(id,now+s.cooldown()));
        p.offensiveCast=new Pending(s,m,m.respawn,p.map,p.zone,p.x,p.y,damage,1,now+s.windup());return "OFFENSE_STARTED";
    }
    static void cancel(Main.Player p){if(p.offensiveCast==null)return;p.offensiveCast=null;if(p.peer!=null&&!p.peer.closed)p.peer.event("OFFENSE_INTERRUPTED");}
    static void advance(Main.Player p,long now){var c=p.offensiveCast;if(c==null)return;if(!c.valid(p)){cancel(p);return;}if(now<c.due())return;p.offensiveCast=null;
        // Reuse the ordinary energy FX envelope, with distinct server cast state. Rewards use the single authoritative hit path.
        if(Main.hit(p,c.target(),1,c.damage(),0,now,0)&&!p.peer.closed){if(c.target().hp>0&&c.index()<c.spec().hits())p.offensiveCast=c.next(now);else p.peer.event("OFFENSE_FINISHED");}
    }
    static String json(Main.Player p,long now){return appendJson(new StringBuilder(),p,now).toString();}
    static StringBuilder appendJson(StringBuilder b,Main.Player p,long now){b.append("{\"skills\":[");var l=p.skillLedger.offense();boolean comma=false;for(var s:SPECS)if(s.race()==p.race){if(comma)b.append(',');comma=true;b.append("{\"id\":").append(s.id()).append(",\"name\":\"").append(s.name()).append("\",\"ki\":").append(s.ki()).append(",\"learned\":").append(l.has(s.id())).append(",\"canLearn\":").append(eligible(p,s)&&SpecialistNpc.skillNear(p)&&p.potential>=COST&&!l.has(s.id())).append(",\"availableArea\":").append(Transformation.combatMap(p)).append(",\"readyMs\":").append(Math.max(0,l.ready(s.id())-now)).append('}');}var c=p.offensiveCast;return b.append("],\"pending\":").append(c==null?0:c.spec().id()).append(",\"remaining\":").append(c==null?0:c.spec().hits()-c.index()+1).append(",\"nextMs\":").append(c==null?0:Math.max(0,c.due()-now)).append('}');}
    private OffensiveSkills(){}
}
