import java.util.List;

/** Server-only mob AI; one update per mob per world tick. Trial balance. */
final class MobBrain {
    // Wire codes are explicit and stable, not Java enum ordinals.
    static final int PATROL=0, CHASE=1, WINDUP=2, RETURN=3, DEAD=4;
    static final int AGGRO_RANGE=38, STRIKE_RANGE=38, CHASE_RANGE=130, LEASH=96;
    static final int PATROL_RADIUS=12, DAMAGE=7;
    static final long WINDUP_MS=350, HIT_INTERVAL_MS=1200;
    final double home;
    int state=PATROL, face=1, target=0;
    private int patrolDirection=1;
    private double vy=0;
    private boolean jumping=false;
    private long strikeAt=0, nextHit=0, lastStrike=0;
    private long stunnedUntil=0, stunImmuneUntil=0;
    boolean canStun(Main.Mob m,long now){return !m.boss&&m.hp>0&&now>=stunImmuneUntil;}
    void stun(long now){stun(now,ControlSkills.STUN_MS);}
    void stun(long now,long duration){stunnedUntil=now+duration;stunImmuneUntil=now+ControlSkills.IMMUNITY_MS;strikeAt=0;lastStrike=0;if(state==WINDUP)state=CHASE; }
    long stunMs(long now){return Math.max(0,stunnedUntil-now);}
    private int lockedRange=STRIKE_RANGE, lockedDamage=DAMAGE;
    private long lockedInterval=HIT_INTERVAL_MS, lockedWindup=WINDUP_MS;
    private boolean lockedArea=false;
    // Boss visual contract: monotonically increasing cast ID and authoritative coordinates.
    // Retained throughout the impact window, including when the target or boss moves.
    private long castId=0;
    private double castX,castY,impactX,impactY;
    private int castFace=1;
    int castStage(long now){return state==DEAD?0:state==WINDUP?1:lastStrike>0&&now-lastStrike<250?2:0;}
    long castTime(long now){return castStage(now)==1?Math.max(0,strikeAt-now):castStage(now)==2?Math.max(0,250-(now-lastStrike)):0;}
    void appendBossCast(StringBuilder b,long now){
        b.append(',').append(castId).append(',').append(castX).append(',').append(castY)
         .append(',').append(castStage(now)).append(',').append(castTime(now)).append(',').append(lockedArea?2:1)
         .append(',').append(impactX).append(',').append(impactY).append(',').append(castFace);
    }
    private void beginBossCast(Main.Mob m){castId++;castX=impactX=m.x;castY=impactY=m.y;castFace=face;}

    // 0 = ordinary strike; 1 = committed radial sweep; 2 = radial impact/recovery.
    int areaStage(long now){return !lockedArea?0:state==WINDUP?1:lastStrike>0&&now-lastStrike<250&&state!=DEAD?2:0;}
    long areaTime(long now){return areaStage(now)==1?Math.max(0,strikeAt-now):areaStage(now)==2?Math.max(0,250-(now-lastStrike)):0;}
    int strikeRange(){return lockedRange;}
    long windupDuration(){return lockedWindup;}
    int telegraphRange(Main.Mob m,long now){return m.boss&&castStage(now)>0?lockedRange:telegraphRange(m);}
    int strikeDamage(Main.Mob m){return m.boss||DeepMobTactics.profile(m)!=null?lockedDamage:m.damage;}
    int telegraphRange(Main.Mob m){return state==WINDUP?lockedRange:m.boss?BossEncounter.range(m):DeepMobTactics.range(m);}
    MobBrain(double home){this.home=home;}
    void reset(Main.Mob mob){mob.x=home;mob.y=Main.GROUND;vy=0;jumping=false;state=PATROL;face=1;target=0;patrolDirection=1;strikeAt=nextHit=lastStrike=stunnedUntil=stunImmuneUntil=0;lockedArea=false;}
    /** Presentation only: 0 walk, 1 windup, 2 strike, 3 hurt, 4 defeat, 5 hidden. */
    int pose(Main.Mob m,long now){
        if(m.hp<=0)return now-m.lastHurt<500?4:5;
        if(state==WINDUP&&DeepMobTactics.profile(m)!=null)return 1;
        if(m.lastHurt>0&&now-m.lastHurt<180)return 3;
        if(state==WINDUP)return 1;
        if(lastStrike>0&&now-lastStrike<250)return 2;
        return 0;
    }
    void dead(){stunnedUntil=stunImmuneUntil=0;state=DEAD;target=0;strikeAt=0;lockedArea=false;}
    void provoke(Main.Player p){if(target==0 && state!=DEAD)target=p.id;}
    private double distance(Main.Mob m,Main.Player p){return Math.hypot(m.x-p.x,m.y-p.y);}
    private boolean visible(Main.Mob m,Main.Player p){return WorldTerrain.clearAttackPath(p.map,m.x,m.y,p.x,p.y);}
    private boolean eligible(Main.Mob m,Main.Player p){int range=m.boss?BossEncounter.maxRange(m):STRIKE_RANGE;return p.hp>0 && Math.abs(p.x-home)<=DeepMobTactics.leash(m)+(m.boss?range:DeepMobTactics.range(m)) && (Main.GROUND-p.y<=range || (ElevatedMob.enabled(m)&&!Double.isNaN(ElevatedMob.goal(m,p,home))));}
    private void move(Main.Mob m,double goal,double speed){
        double dx=goal-m.x;
        if(Math.abs(dx)<.01)return;
        face=dx>0?1:-1;
        m.x=WorldTerrain.horizontal(m.map,m.x,m.y,m.x+Math.copySign(Math.min(Math.abs(dx),speed),dx));
    }
    private void descend(Main.Mob m){m.y=WorldTerrain.land(m.map,m.x,m.y,m.y+9,true);}
    // Match the committed warning geometry, even if later movement displaces the boss.
    static boolean sweepContains(int map,double x,double y,int range,Main.Player q){
        return q.hp>0&&q.map==map&&q.zone==BossEncounter.ZONE
                &&Math.hypot(x-q.x,y-q.y)<range&&WorldTerrain.clearAttackPath(map,x,y,q.x,q.y);
    }
    /** All victims of a single authoritative tick; ordinary attacks still target one player. */
    List<Main.Player> stepAll(Main.Mob m,List<Main.Player> room,long now){
        if(m.hp<=0){dead();return List.of();}
        if(stunMs(now)>0)return List.of();
        if(m.boss&&state==WINDUP&&lockedArea){
            // The sweep is committed at windup: no retarget, cancellation or movement if the target dodges.
            if(now<strikeAt)return List.of();
            state=CHASE;strikeAt=0;lastStrike=now;nextHit=now+lockedInterval;
            var victims=new java.util.ArrayList<Main.Player>();
            for(Main.Player q:room)if(sweepContains(m.map,castX,castY,lockedRange,q))victims.add(q);
            return victims;
        }
        Main.Player victim=stepSingle(m,room,now);
        return victim==null?List.of():List.of(victim);
    }
    /** Legacy single-victim probe used by existing deterministic AI tests. */
    Main.Player step(Main.Mob m,List<Main.Player> room,long now){var victims=stepAll(m,room,now);return victims.isEmpty()?null:victims.getFirst();}
    private Main.Player stepSingle(Main.Mob m,List<Main.Player> room,long now){
        if(m.hp<=0){dead();return null;}
        if(jumping){
            double desired=m.y+vy;
            m.y=WorldTerrain.land(m.map,m.x,m.y,desired,false);
            if(vy<0&&m.y>desired)vy=0;
            vy+=2;
            if(vy>=0&&WorldTerrain.grounded(m.map,m.x,m.y)){jumping=false;vy=0;}
            return null; // no windup or strike during a jump
        }
        if(m.y<Main.GROUND&&!WorldTerrain.grounded(m.map,m.x,m.y)){descend(m);return null;}
        Main.Player p=null;
        if(target!=0)for(Main.Player q:room)if(q.id==target&&eligible(m,q)&&distance(m,q)<=DeepMobTactics.chase(m)){p=q;break;}
        if(p==null && target!=0){target=0;strikeAt=0;state=RETURN;}
        if(p==null && state!=RETURN && !DeepMobTactics.passive(m)){
            double best=m.boss?BossEncounter.profile(m).aggro():m.ecology!=null?(DeepMobTactics.profile(m)!=null?Math.max(m.ecology.aggro(),DeepMobTactics.range(m)):m.ecology.aggro()):AGGRO_RANGE;
            for(Main.Player q:room){double d=distance(m,q);if(eligible(m,q)&&d<best&&visible(m,q)){p=q;best=d;}}
            // Elevated targets within chase range may be acquired if a safe direct route exists.
            if(p==null&&ElevatedMob.enabled(m)){
                best=DeepMobTactics.chase(m);
                for(Main.Player q:room){double d=distance(m,q);if(q.hp>0&&d<best&&!Double.isNaN(ElevatedMob.goal(m,q,home))){p=q;best=d;}}
            }
            if(p!=null)target=p.id;
        }
        if(p==null){
            if(state==RETURN||m.y<Main.GROUND){state=RETURN;if(m.y<Main.GROUND){descend(m);return null;}move(m,home,3);if(m.x==home)state=PATROL;return null;}
            state=PATROL;
            if(room.isEmpty())return null;
            // Small patrol radius preserves existing spawn layout; no endless wandering.
            double end=home+patrolDirection*DeepMobTactics.patrol(m);
            move(m,end,0.6);
            if(m.x==end)patrolDirection=-patrolDirection;
            return null;
        }
        face=p.x>=m.x?1:-1;
        double dist=distance(m,p);
        if(state==WINDUP){
            if(m.boss)castFace=face; // single-target attack tracks its target until contact
            if(dist>=lockedRange||!visible(m,p)){state=CHASE;strikeAt=0;return null;}
            if(now<strikeAt)return null;
            state=CHASE;strikeAt=0;lastStrike=now;nextHit=now+lockedInterval;
            if(m.boss){impactX=p.x;impactY=p.y;}
            return p;
        }
        state=CHASE;
        double chaseSpeed=m.ecology!=null?m.ecology.speed():1.7;
        if(ElevatedMob.enabled(m)){
            double goal=ElevatedMob.goal(m,p,home);
            if(p.y<Main.GROUND-STRIKE_RANGE&&!Double.isNaN(goal)){
                if(m.y==Main.GROUND){
                    if(Math.abs(goal-m.x)>.01){move(m,goal,chaseSpeed);return null;}
                    jumping=true;vy=-20;return null;
                }
                if(Math.abs(m.y-p.y)>.01){descend(m);return null;}
                if(dist>=STRIKE_RANGE||!visible(m,p)){move(m,goal,chaseSpeed);return null;}
            }else if(m.y<Main.GROUND){descend(m);return null;}
        }
        if(dist<(m.boss?BossEncounter.range(m):DeepMobTactics.range(m))){
            if(now>=nextHit&&visible(m,p)){state=WINDUP;lockedArea=m.boss&&BossEncounter.area(m);lockedRange=m.boss?BossEncounter.range(m):DeepMobTactics.range(m);lockedDamage=m.boss?BossEncounter.damage(m):DeepMobTactics.damage(m);lockedInterval=m.boss?BossEncounter.interval(m):m.ecology!=null?m.ecology.interval():HIT_INTERVAL_MS;lockedWindup=m.boss?BossEncounter.windup(m):DeepMobTactics.windup(m);strikeAt=now+lockedWindup;if(m.boss)beginBossCast(m);}
        }else{
            double goal=Math.max(home-DeepMobTactics.leash(m),Math.min(home+DeepMobTactics.leash(m),p.x));
            move(m,goal,chaseSpeed);
        }
        return null;
    }
}
