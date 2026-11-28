/** Owner-directed companion attacks; no independent aggro or separate kill rewards. */
final class CompanionCombat {
    static final int MAX_HP=60, MAX_KI=40, COST=4, RANGE=90, MAX_XP=47;
    static final long COOLDOWN=1200;
    static final int ORB_COST=8, ORB_RANGE=160;
    static final long ORB_COOLDOWN=1800;
    static final int MAX_LEVEL=10;
    private static final int[] THRESHOLDS={0,3,6,9,12,17,23,30,38,47};
    record State(int hp,int ki,int xp,long readyAt){
        State {if(hp<0||hp>maxHp(xp)||ki<0||ki>maxKi(xp)||xp<0||xp>MAX_XP||readyAt<0)throw new IllegalArgumentException("Invalid companion stats");}
    }
    static State initial(){return new State(MAX_HP,MAX_KI,0,0);}
    static int levelForXp(int xp){int level=1;while(level<MAX_LEVEL&&xp>=THRESHOLDS[level])level++;return level;}
    static int level(State s){return levelForXp(s.xp());}
    static int maxHp(int xp){return MAX_HP+5*Math.max(0,levelForXp(xp)-5);}
    static int maxKi(int xp){return MAX_KI+4*Math.max(0,levelForXp(xp)-5);}
    static int nextXp(State s){return THRESHOLDS[Math.min(level(s),MAX_LEVEL-1)];}
    static int killXp(Main.Mob m){return m.boss?3:m.elite?2:1;}
    static int damage(State s){return 8+2*(level(s)-1);}
    static String allowed(Main.Player p,Main.Mob m,long now){return allowed(p,m,now,0);}
    static String allowed(Main.Player p,Main.Mob m,long now,int skill){
        if(skill<0||skill>CompanionSignature.SKILL)return "BAD_SKILL";
        if(Fusion.active(p,now))return "PET_FUSED";
        if(p.hp<=0||p.petMode!=Companion.FOLLOW||p.pet.hp()==0||PrivateHome.inside(p)||p.combo!=null)return "PET_UNAVAILABLE";
        if(skill==1&&p.petTraining.orb()==0)return "PET_ORB_LOCKED";
        if(skill==CompanionSignature.SKILL&&!CompanionSignature.unlocked(p))return "PET_SIGNATURE_LOCKED";
        if(p.assist.enabled&&Math.abs(p.assist.x-p.x)>CompanionAssist.LEASH)return "PET_RANGE";
        if(m==null||m.hp<=0||!Main.mobs(p).contains(m)||(Dungeon.inside(p)&&!Dungeon.canHit(p,m,now)))return "PET_TARGET";
        if(Math.hypot(m.x-Companion.x(p),m.y-Companion.y(p))>(skill==CompanionSignature.SKILL?CompanionSignature.profile(p).range():skill==1?ORB_RANGE:RANGE))return "PET_RANGE";
        if(!WorldTerrain.clearAttackPath(p.map,Companion.x(p),Companion.y(p),m.x,m.y))return "ATTACK_BLOCKED";
        if(now<p.pet.readyAt())return "PET_COOLDOWN";
        if(p.pet.ki()<(skill==CompanionSignature.SKILL?CompanionSignature.profile(p).ki():skill==1?ORB_COST:COST))return "PET_LOW_KI";
        return null;
    }
    static State spend(State s,long now,boolean killed){return spend(s,now,killed,0);}
    static State spend(State s,long now,boolean killed,int skill){return spendXp(s,now,killed?1:0,skill);}
    static State spendXp(State s,long now,int earned,int skill){return new State(s.hp(),s.ki()-(skill==1?ORB_COST:COST),Math.min(MAX_XP,s.xp()+earned),now+(skill==1?ORB_COOLDOWN:COOLDOWN));}
    static void splash(Main.Player p,Main.Mob m){
        if(Fusion.active(p)||p.petMode!=Companion.FOLLOW||p.pet.hp()==0||Math.hypot(m.x-Companion.x(p),m.y-Companion.y(p))>=m.brain.strikeRange()||!WorldTerrain.clearAttackPath(p.map,m.x,m.y,Companion.x(p),Companion.y(p)))return;
        p.pet=new State(Math.max(0,p.pet.hp()-Math.max(1,m.brain.strikeDamage(m)-CompanionTraining.defense(p))),p.pet.ki(),p.pet.xp(),p.pet.readyAt());
    }
    static String recover(Main.Player p){
        if(p.hp<=0||p.petMode!=Companion.REST||!PrivateHome.inside(p))return "PET_RECOVER_HOME";
        if(p.pet.hp()==maxHp(p.pet.xp())&&p.pet.ki()==maxKi(p.pet.xp()))return "PET_UNCHANGED";
        p.pet=new State(maxHp(p.pet.xp()),maxKi(p.pet.xp()),p.pet.xp(),p.pet.readyAt());return "PET_RECOVERED";
    }
    static String json(State s,long now){return "{\"hp\":"+s.hp()+",\"ki\":"+s.ki()+",\"xp\":"+s.xp()+",\"maxHp\":"+maxHp(s.xp())+",\"maxKi\":"+maxKi(s.xp())+",\"maxXp\":"+MAX_XP+",\"nextXp\":"+nextXp(s)+",\"maxLevel\":"+MAX_LEVEL+",\"level\":"+level(s)+",\"damage\":"+damage(s)+",\"readyMs\":"+Math.max(0,s.readyAt()-now)+"}";}
}
