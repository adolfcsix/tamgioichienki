/** Opt-in, session-local ground assistance. The authoritative attack path is shared with manual orders. */
final class CompanionAssist {
    static final int OWNER_RANGE=120, LEASH=160, STEP=9, APPROACH=55;
    boolean enabled,guard; double x; int dx;
    static boolean available(Main.Player p){return p.hp>0&&!Fusion.active(p)&&p.petMode==Companion.FOLLOW&&p.pet.hp()>0&&!NeutralHub.inside(p)&&!PrivateHome.inside(p)&&(WorldRegions.advanced(p.map)||p.map%2==1);}
    static void stop(Main.Player p){p.assist.enabled=false;p.assist.guard=false;p.assist.dx=0;}
    static String change(Main.Player p,boolean on){return change(p,on?1:0);}
    static String change(Main.Player p,int mode){
        if(mode<0||mode>2)return "BAD_COMMAND";
        if(mode==0){stop(p);return "PET_ASSIST_OFF";}
        if(!available(p)||p.y!=Main.GROUND)return "PET_ASSIST_UNAVAILABLE";
        if(!p.assist.enabled){p.assist.x=Companion.x(p);p.assist.dx=0;p.assist.enabled=true;}
        p.assist.guard=mode==2;return p.assist.guard?"PET_GUARD_ON":"PET_ASSIST_ON";
    }
    static Main.Mob target(Main.Player p){
        if(p.y!=Main.GROUND||p.combo!=null||p.pet.ki()<CompanionCombat.COST||Math.abs(p.assist.x-p.x)>LEASH)return null;
        Main.Mob best=null;double distance=OWNER_RANGE;
        for(var m:Main.mobs(p))if(m.hp>0&&m.y==Main.GROUND){double d=Math.abs(m.x-p.x);
            if((!p.assist.guard||m.brain.target==p.id)&&d<=distance&&WorldTerrain.clearAttackPath(p.map,p.x,p.y,m.x,m.y)&&(best==null||d<distance||(d==distance&&m.id<best.id))){best=m;distance=d;}}
        return best;
    }
    static int skill(Main.Player p,Main.Mob m,long now){
        return p.assist.guard&&CompanionCombat.allowed(p,m,now,CompanionSignature.SKILL)==null?CompanionSignature.SKILL:0;
    }
    /** Called once per tick, after owner motion. Move independently, never teleport within a scene. */
    static Main.Mob step(Main.Player p){
        if(!p.assist.enabled)return null;
        if(!available(p)){stop(p);return null;}
        var a=p.assist;var m=target(p);
        double goal=m==null?Math.max(18,Math.min(Main.WIDTH-18,p.x+(p.dx<0?38:-38))):m.x;
        double delta=goal-a.x;
        double move=m!=null&&Math.abs(delta)<=APPROACH?0:Math.max(-STEP,Math.min(STEP,delta));
        double next=WorldTerrain.horizontal(p.map,a.x,Main.GROUND,Math.max(18,Math.min(Main.WIDTH-18,a.x+move)));
        a.dx=Double.compare(next,a.x);a.x=next;
        return m;
    }
}
